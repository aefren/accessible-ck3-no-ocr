"""Prism se carga, utiliza y descarga exclusivamente en este hilo."""
from __future__ import annotations
import ctypes
from dataclasses import dataclass
from pathlib import Path
import time
from queue import Empty, Queue
from threading import Thread
from typing import TypeVar
from collections.abc import Callable

@dataclass(frozen=True)
class Stop:
    announcement: str = ""


@dataclass(frozen=True)
class Queued:
    """Aviso que no interrumpe lo que se está diciendo (0.3.10: toasts y feed del juego)."""
    text: str


@dataclass(frozen=True)
class Request:
    value: str | Queued | Stop
    queued_perf: float
    read_perf: float | None


Output = TypeVar('Output', bound=str | Queued | Request)


def pending_outputs(requests: list[Output]) -> list[Output]:
    """Lo que se dice de una tanda pendiente, en orden.

    La navegación (texto que interrumpe, o silencio) reemplaza todo lo anterior, porque
    lo cortaría; los avisos que llegan después de ella se encolan detrás.
    """
    for i in reversed(range(len(requests))):
        request = requests[i]
        value = request.value if isinstance(request, Request) else request
        if not isinstance(value, Queued):
            return requests[i:]
    return requests


# API C de Prism 0.18.4. Solo los lectores de Windows, en el orden del registro
# de Prism. Excluye motores de voz, portapapeles y anuncios genéricos por UIA.
READERS = {b'NVDA', b'JAWS', b'ZDSR', b'BoyPCReader', b'PCTalker', b'SenseReader',
           b'SystemAccess', b'WindowEyes', b'ZoomText'}
AVAILABLE = 1
SPEAK = 1 << 2
BRAILLE = 1 << 4
STOP = 1 << 7
SCREEN_READER = 1 << 56
REQUIRED = AVAILABLE | SCREEN_READER | SPEAK | STOP
NOT_AVAILABLE = 16


def load_prism(path: str) -> ctypes.CDLL:
    dll = ctypes.CDLL(path)
    pointer, uid, size = ctypes.c_void_p, ctypes.c_uint64, ctypes.c_size_t
    error, string = ctypes.c_int, ctypes.c_char_p
    for name, result, args in (
        ('init', pointer, [pointer]),
        ('shutdown', None, [pointer]),
        ('registry_count', size, [pointer]),
        ('registry_id_at', uid, [pointer, size]),
        ('registry_name', string, [pointer, uid]),
        ('registry_create', pointer, [pointer, uid]),
        ('backend_initialize', error, [pointer]),
        ('backend_get_features', uid, [pointer]),
        ('backend_speak', error, [pointer, string, ctypes.c_bool]),
        ('backend_braille', error, [pointer, string]),
        ('backend_stop', error, [pointer]),
        ('backend_free', None, [pointer]),
    ):
        function = getattr(dll, 'prism_' + name)
        function.argtypes = args
        function.restype = result
    return dll


class Prism:
    def __init__(self, directory: Path, report: Callable[[dict[str, object]], None]) -> None:
        self.report = report
        self.dll = load_prism(str((directory / 'prism.dll').resolve()))
        self.context = self.dll.prism_init(None)
        if not self.context:
            raise RuntimeError('Prism no pudo crear el contexto.')
        self.backend: int | None = None
        self.name: str | None = None
        self.braille = False
        self.retry_at = 0.0

    def disconnect(self) -> None:
        if self.backend:
            self.dll.prism_backend_free(self.backend)
            self.backend = None
            self.name = None

    def close(self) -> None:
        self.disconnect()
        self.dll.prism_shutdown(self.context)

    def detect(self) -> None:
        dll, ctx = self.dll, self.context
        for index in range(dll.prism_registry_count(ctx)):
            uid = dll.prism_registry_id_at(ctx, index)
            name = dll.prism_registry_name(ctx, uid)
            if name not in READERS:
                continue
            backend = dll.prism_registry_create(ctx, uid)
            if not backend:
                continue
            try:
                if dll.prism_backend_get_features(backend) & REQUIRED != REQUIRED:
                    continue
                status = dll.prism_backend_initialize(backend)
                if status:
                    self.report({'event': 'reader_init_failed', 'name': name.decode(), 'code': status})
                    continue
                self.backend = backend
                self.name = name.decode()
                # ZDSR conoce la capacidad braille solo después de inicializar.
                self.braille = bool(dll.prism_backend_get_features(backend) & BRAILLE)
                self.report({'event': 'reader', 'name': self.name, 'braille': self.braille})
                return
            finally:
                if self.backend != backend:
                    dll.prism_backend_free(backend)
        self.retry_at = time.perf_counter() + 1
        self.report({'event': 'reader_unavailable', 'message': 'Prism no detecta un lector activo.'})

    def send(self, text: str, interrupt: bool) -> tuple[int, int | None]:
        if not self.backend and text and time.perf_counter() >= self.retry_at:
            self.detect()
        if not self.backend:
            return NOT_AVAILABLE, None
        if not text:
            return self.dll.prism_backend_stop(self.backend), None
        data = text.encode('utf-8')
        status = self.dll.prism_backend_speak(self.backend, data, interrupt)
        # Una línea braille ausente puede dar error aunque ZDSR ya haya hablado.
        braille = self.dll.prism_backend_braille(self.backend, data) if self.braille else None
        return status, braille


class Speech:
    def __init__(self, directory: Path, report: Callable[[dict[str, object]], None]) -> None:
        self.directory = directory
        self.report = report
        self.requests: Queue[Request] = Queue()
        self.worker = Thread(target=self.run, name='AAC-Prism', daemon=False)
        self.worker.start()

    def enqueue(self, value: str | Queued | Stop, read_perf: float | None = None) -> None:
        if not self.worker.is_alive():
            return
        self.requests.put_nowait(Request(value, time.perf_counter(), read_perf))

    def say(self, text: str, interrupt: bool = True, *, read_perf: float | None = None) -> None:
        self.enqueue(text if interrupt else Queued(text), read_perf)

    def silence(self) -> None:
        self.enqueue('')

    def close(self, announcement: str = '') -> None:
        self.enqueue(Stop(announcement))
        self.worker.join(timeout=5)
        if self.worker.is_alive():
            self.report({'event': 'speech_shutdown_timeout'})

    def run(self) -> None:
        try:
            prism = Prism(self.directory, self.report)
            try:
                prism.detect()
                while True:
                    batch = [self.requests.get()]
                    # Navegación reemplaza los anuncios aún no enviados, sin borrar el historial.
                    while not isinstance(batch[-1].value, Stop):
                        try:
                            batch.append(self.requests.get_nowait())
                        except Empty:
                            break
                    for item in pending_outputs(batch):
                        request = item.value
                        closing = isinstance(request, Stop)
                        if closing:
                            if not request.announcement:
                                return
                            request = request.announcement
                        queued = isinstance(request, Queued)
                        text = request.text if queued else request
                        started = time.perf_counter()
                        code, braille = prism.send(text, not queued)
                        record = {'read_perf': item.read_perf, 'queued_perf': item.queued_perf,
                                  'prism_start': started, 'prism_end': time.perf_counter(),
                                  'event': 'prism_output' if text else 'prism_silence',
                                  'reader': prism.name, 'code': code, 'braille_code': braille,
                                  'accepted': code == 0, 'text': text}
                        self.report({**record, 'interrupt': False} if queued else record)
                        if closing:
                            return
                        if text and code:
                            self.report({'event': 'speech_rejected', 'reader': prism.name, 'code': code})
                        if code == NOT_AVAILABLE or (text and code):
                            prism.disconnect()
            finally:
                prism.close()
        except Exception as error:
            self.report({'event': 'speech_error', 'error': str(error)})
