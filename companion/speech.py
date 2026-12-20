"""Tolk se carga, utiliza y descarga exclusivamente en este hilo."""
from __future__ import annotations
import ctypes
from dataclasses import dataclass
from pathlib import Path
import os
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


class Speech:
    def __init__(self, directory: Path, report: Callable[[dict[str, object]], None]) -> None:
        self.directory = directory
        self.report = report
        self.requests: Queue[Request] = Queue()
        self.worker = Thread(target=self.run, name='AAC-Tolk', daemon=False)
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
            with os.add_dll_directory(str(self.directory)):
                # Tolk carga este enlace mediante LoadLibrary. AddDllDirectory no
                # garantiza esa búsqueda interna: mantener una referencia explícita
                # por ruta absoluta hasta después de Tolk_Unload. No emitir por él.
                controller = ctypes.WinDLL(str(self.directory/'nvdaControllerClient64.dll'))
                self.report({'event': 'controller_loaded', 'path': str(self.directory/'nvdaControllerClient64.dll')})
                dll = ctypes.CDLL(str(self.directory/'Tolk.dll'))
                dll.Tolk_TrySAPI.argtypes = [ctypes.c_bool]
                dll.Tolk_TrySAPI.restype = None
                for name in ('Tolk_Load', 'Tolk_Unload'):
                    getattr(dll, name).argtypes = []
                    getattr(dll, name).restype = None
                dll.Tolk_DetectScreenReader.argtypes = []
                dll.Tolk_DetectScreenReader.restype = ctypes.c_wchar_p
                dll.Tolk_Output.argtypes = [ctypes.c_wchar_p, ctypes.c_bool]
                dll.Tolk_Output.restype = ctypes.c_bool
                dll.Tolk_Silence.argtypes = []
                dll.Tolk_Silence.restype = ctypes.c_bool
                dll.Tolk_TrySAPI(False)
                dll.Tolk_Load()
                try:
                    reader = dll.Tolk_DetectScreenReader()
                    self.report({'event': 'reader', 'name': reader})
                    if reader is None:
                        self.report({'event': 'reader_unavailable', 'message': 'Tolk no detecta un lector; no se usa SAPI como sustituto.'})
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
                            accepted = dll.Tolk_Output(text, not queued) if text else dll.Tolk_Silence()
                            finished = time.perf_counter()
                            record = {'read_perf': item.read_perf, 'queued_perf': item.queued_perf,
                                      'tolk_start': started, 'tolk_end': finished,
                                      'event': 'tolk_output' if text else 'tolk_silence', 'accepted': bool(accepted), 'text': text}
                            self.report({**record, 'interrupt': False} if queued else record)
                            if closing:
                                return
                            if text and not accepted:
                                self.report({'event': 'speech_rejected', 'reader': dll.Tolk_DetectScreenReader(), 'message': 'Tolk rechazó el anuncio del control.'})
                finally:
                    dll.Tolk_Unload()
        except Exception as error:
            self.report({'event': 'speech_error', 'error': str(error)})
