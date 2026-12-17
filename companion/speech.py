"""Prism se carga, utiliza y descarga exclusivamente en este hilo.

Prism (prism.dll, MPL 2.0) sustituye a Tolk y al cliente de NVDA: elige el primer lector de pantalla
disponible (NVDA, JAWS, ZDSR y otros que Tolk no conocía). Como antes con Tolk_TrySAPI(False), un
motor de voz (SAPI, OneCore) no sustituye en silencio al lector. Si no hay lector, o el lector deja de
responder, se vuelve a buscar en el anuncio siguiente: el jugador puede abrirlo o cambiarlo con el
juego en marcha.

Los registros conservan los nombres tolk_output y tolk_silence, que leen las herramientas de
análisis (latency_report, check_character_probe); el campo backend dice qué lector habló.
"""
from __future__ import annotations
import ctypes
from dataclasses import dataclass
from pathlib import Path
import os
from queue import Empty, Queue
from threading import Thread
from collections.abc import Callable

LIBRARY = 'prism.dll'
PRISM_OK = 0
PRISM_ERROR_ALREADY_INITIALIZED = 15
SUPPORTS_BRAILLE = 1 << 4
SUPPORTS_STOP = 1 << 7
IS_SCREEN_READER = 1 << 56
NO_READER = 'Prism no detecta un lector de pantalla; no se usa SAPI como sustituto.'


class PrismConfig(ctypes.Structure):
    """PrismConfig de prism.h (PRISM_CONFIG_VERSION 4); se rellena con prism_config_init."""
    _fields_ = [('version', ctypes.c_uint8), ('registry', ctypes.c_void_p),
                ('availability_callback', ctypes.c_void_p), ('availability_userdata', ctypes.c_void_p),
                ('availability_poll_interval_ms', ctypes.c_uint32), ('availability_debounce_samples', ctypes.c_uint32),
                ('availability_backoff_max_ms', ctypes.c_uint32), ('availability_auto_power_manage', ctypes.c_bool),
                ('availability_baseline_callback', ctypes.c_void_p)]


def declare(dll) -> None:
    """Firmas de las funciones de prism.h que usa la compañera."""
    handle, text, error = ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int
    signatures = {
        'prism_version_string': ([], text),
        'prism_config_init': ([], PrismConfig),
        'prism_init': ([ctypes.POINTER(PrismConfig)], handle),
        'prism_shutdown': ([handle], None),
        'prism_registry_create_best': ([handle], handle),
        'prism_backend_free': ([handle], None),
        'prism_backend_name': ([handle], text),
        'prism_backend_get_features': ([handle], ctypes.c_uint64),
        'prism_backend_initialize': ([handle], error),
        'prism_backend_speak': ([handle, text, ctypes.c_bool], error),
        'prism_backend_braille': ([handle, text], error),
        'prism_backend_stop': ([handle], error),
        'prism_error_string': ([error], text),
    }
    for name, (arguments, result) in signatures.items():
        function = getattr(dll, name)
        function.argtypes = arguments
        function.restype = result


def decode(value: bytes | None) -> str | None:
    return value.decode('utf-8', 'replace') if value else None


class Prism:
    """Contexto de Prism y el lector elegido. Solo se usa desde el hilo de voz."""

    def __init__(self, dll, report: Callable[[dict[str, object]], None]) -> None:
        self.dll = dll
        self.report = report
        config = dll.prism_config_init()
        self.context = dll.prism_init(ctypes.byref(config))
        if not self.context:
            raise OSError('prism_init no devolvió un contexto.')
        self.backend = None
        self.name: str | None = None
        self.features = 0

    def error(self, code: int) -> str:
        return decode(self.dll.prism_error_string(code)) or str(code)

    def acquire(self) -> str | None:
        """El primer lector de pantalla disponible, o None. Un motor de voz no sustituye al lector."""
        if self.backend:
            return self.name
        backend = self.dll.prism_registry_create_best(self.context)
        if not backend:
            return None
        features = int(self.dll.prism_backend_get_features(backend))
        name = decode(self.dll.prism_backend_name(backend))
        if not features & IS_SCREEN_READER:
            self.dll.prism_backend_free(backend)
            return None
        # create_best ya lo inicializa; ALREADY_INITIALIZED no es un fallo.
        code = self.dll.prism_backend_initialize(backend)
        if code not in (PRISM_OK, PRISM_ERROR_ALREADY_INITIALIZED):
            self.report({'event': 'speech_rejected', 'reader': name, 'error': self.error(code), 'stage': 'initialize'})
            self.dll.prism_backend_free(backend)
            return None
        self.backend, self.name, self.features = backend, name, features
        return name

    def release(self) -> None:
        if self.backend:
            self.dll.prism_backend_free(self.backend)
        self.backend, self.name, self.features = None, None, 0

    def speak(self, text: str, interrupt: bool) -> int:
        """Voz y, si el lector la admite, braille. Solo la voz decide si el anuncio se aceptó.

        prism_backend_output devuelve el error del braille aunque la voz haya salido: con ZDSR sin línea
        braille, Braille() falla siempre. Por eso voz y braille van por separado y el braille es opcional.
        """
        encoded = text.encode('utf-8')
        code = self.dll.prism_backend_speak(self.backend, encoded, interrupt)
        if code == PRISM_OK and self.features & SUPPORTS_BRAILLE:
            self.dll.prism_backend_braille(self.backend, encoded)
        return code

    def silence(self) -> int:
        return self.dll.prism_backend_stop(self.backend) if self.features & SUPPORTS_STOP else PRISM_OK

    def close(self) -> None:
        self.release()
        self.dll.prism_shutdown(self.context)


@dataclass(frozen=True)
class Stop:
    announcement: str = ""


@dataclass(frozen=True)
class Queued:
    """Aviso que no interrumpe lo que se está diciendo (0.3.10: toasts y feed del juego)."""
    text: str


def pending_outputs(requests: list[str | Queued]) -> list[str | Queued]:
    """Lo que se dice de una tanda pendiente, en orden.

    La navegación (texto que interrumpe, o silencio) reemplaza todo lo anterior, porque
    lo cortaría; los avisos que llegan después de ella se encolan detrás.
    """
    last = max((i for i, r in enumerate(requests) if not isinstance(r, Queued)), default=-1)
    return requests[max(last, 0):]


class Speech:
    def __init__(self, directory: Path, report: Callable[[dict[str, object]], None]) -> None:
        self.directory = directory
        self.report = report
        self.requests: Queue[str | Queued | Stop] = Queue()
        self.worker = Thread(target=self.run, name='AAC-Speech', daemon=False)
        self.worker.start()

    def enqueue(self, value: str | Queued | Stop) -> None:
        if not self.worker.is_alive():
            return
        self.requests.put_nowait(value)

    def say(self, text: str, interrupt: bool = True) -> None:
        self.enqueue(text if interrupt else Queued(text))

    def silence(self) -> None:
        self.enqueue('')

    def close(self, announcement: str = '') -> None:
        self.enqueue(Stop(announcement))
        self.worker.join(timeout=5)
        if self.worker.is_alive():
            self.report({'event': 'speech_shutdown_timeout'})

    def output(self, prism: Prism, text: str, interrupt: bool) -> None:
        """Un anuncio (o silencio, con texto vacío). Si el lector falla, se busca otro una vez."""
        previous = prism.name
        for attempt in range(2):
            reader = prism.acquire()
            if reader != previous:
                self.report({'event': 'reader', 'name': reader})
                if reader is None:
                    self.report({'event': 'reader_unavailable', 'message': NO_READER})
                previous = reader
            if reader is None:
                code = None
            else:
                code = prism.speak(text, interrupt) if text else prism.silence()
            if code == PRISM_OK or reader is None or attempt:
                break
            # El lector dejó de responder (cerrado o cambiado): se suelta y se busca otro.
            self.report({'event': 'speech_rejected', 'reader': reader, 'error': prism.error(code),
                         'message': 'Prism rechazó el anuncio; se busca de nuevo el lector.'})
            prism.release()
        accepted = code == PRISM_OK
        record = {'event': 'tolk_output' if text else 'tolk_silence', 'accepted': accepted, 'text': text,
                  'backend': prism.name}
        self.report(record if interrupt else {**record, 'interrupt': False})

    def run(self) -> None:
        try:
            path = self.directory/LIBRARY
            with os.add_dll_directory(str(self.directory)):
                dll = ctypes.CDLL(str(path))
            declare(dll)
            self.report({'event': 'speech_library_loaded', 'path': str(path),
                         'version': decode(dll.prism_version_string())})
            prism = Prism(dll, self.report)
            try:
                reader = prism.acquire()
                self.report({'event': 'reader', 'name': reader})
                if reader is None:
                    self.report({'event': 'reader_unavailable', 'message': NO_READER})
                while True:
                    batch = [self.requests.get()]
                    # Navegación reemplaza los anuncios aún no enviados, sin borrar el historial.
                    while not isinstance(batch[-1], Stop):
                        try:
                            batch.append(self.requests.get_nowait())
                        except Empty:
                            break
                    if isinstance(batch[-1], Stop):
                        if batch[-1].announcement:
                            self.output(prism, batch[-1].announcement, True)
                        return
                    for request in pending_outputs(batch):
                        queued = isinstance(request, Queued)
                        self.output(prism, request.text if queued else request, not queued)
            finally:
                prism.close()
        except Exception as error:
            self.report({'event': 'speech_error', 'error': str(error)})
