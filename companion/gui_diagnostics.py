"""AACD1: diagnóstico propio del motor, separado del foco y de la voz."""
from __future__ import annotations

from collections import deque
from collections.abc import Callable
import ctypes
from ctypes import wintypes
from dataclasses import asdict, dataclass
import re
import threading
import time

import voice_text

PREFIX = b'Running console command: help help AACD1|'
END = b'|AAC_DEND|'
MAX_MESSAGE = 32768


class TransportTrace:
    """AACTX1 viaja después de AAC_END. Nunca retiene la publicación de voz."""
    command = b'Running console command: help help AAC'
    end = b'|AAC_END|'
    trailer = re.compile(rb' AACTX1=(c{0,127}):(c{0,30}):(c{0,127}):(c{0,30}):([a-z0-9_]+):([a-z0-9_,]*)(?: AACRESCUE=)?')
    rejection = b'console.cpp:1245'

    def __init__(self, session: str) -> None:
        self.session = session.encode()
        self.pending = b''
        self.end_perf: float | None = None
        self.tail = b''

    def feed(self, chunk: bytes, read_perf: float) -> list[dict[str, object]]:
        result: list[dict[str, object]] = []
        data = self.tail + chunk
        self.tail = data[1-len(self.rejection):]
        count = data.count(self.rejection)
        if count:
            result.append({'event': 'console_rejected', 'read_perf': read_perf, 'count': count})
        data = self.pending + chunk
        while True:
            start = data.find(self.command)
            if start < 0:
                self.pending = data[1-len(self.command):]
                return result
            data = data[start:]
            end = data.find(self.end)
            following = data.find(self.command, 1)
            if following >= 0 and (end < 0 or following < end):
                data = data[following:]
                self.end_perf = None
                continue
            if end >= 0:
                if self.end_perf is None:
                    self.end_perf = read_perf
                pos = end + len(self.end)
                lang = data.find(b' AACLANG=', pos, pos + 8192)
                if lang >= 0 and (following < 0 or lang < following):
                    fields = data[len(self.command)-3:end].split(b'|', 4)
                    if len(fields) >= 2 and fields[1] == self.session and data.startswith(b' AACTX1=', pos):
                        match = self.trailer.fullmatch(data, pos, lang)
                        if match:
                            made, age, sent, cooldown, kind, boxes = match.groups()
                            result.append({
                                'event': 'transport', 'read_perf': self.end_perf,
                                'protocol': fields[0].decode('ascii', 'replace'),
                                'generation': len(fields[2]) if len(fields) > 2 and re.fullmatch(b'g+', fields[2]) else None,
                                'revision': len(fields[3]) if len(fields) > 3 and re.fullmatch(b'r+', fields[3]) else None,
                                'made_tick': len(made), 'sent_tick': len(sent),
                                'wait_ticks': (len(sent) - len(made)) % 128,
                                'age_at_creation': len(age), 'age_at_send': len(cooldown),
                                'kind': kind.decode(), 'pending': boxes.decode().rstrip(',').split(',') if boxes else [],
                            })
                        else:
                            result.append({'event': 'transport_invalid', 'read_perf': self.end_perf})
                    data = data[lang + 9:]
                    self.end_perf = None
                    continue
                if following >= 0 or len(data) - pos > 8192:
                    self.end_perf = None
                    data = data[pos:]
                    continue
            if len(data) > 150000:
                self.end_perf = None
                data = data[len(self.command):]
                continue
            self.pending = data
            return result

class ViewProbe:
    """AACVP1 (tools/view_probe.py): longitudes y recuentos, nunca los textos. No se anuncia ni mueve el foco."""
    command = b'Running console command: help help '
    end = b'|AAC_END|'
    item = b'|D|'

    def __init__(self, session: str, contract: dict[str, object]) -> None:
        self.prefix = self.command + f"{contract['protocol']}|{session}|".encode()
        self.sizes: list[int] = list(contract['sizes'])
        self.kinds: list[str] = list(contract['kinds'])
        self.phases = int(contract['phases'])
        self.pending = b''
        self.notice: str | None = None

    def feed(self, chunk: bytes, read_perf: float) -> list[dict[str, object]]:
        result: list[dict[str, object]] = []
        data = self.pending + chunk
        while True:
            start = data.find(self.prefix)
            if start < 0:
                self.pending = data[1-len(self.prefix):]
                return result
            data = data[start:]
            end = data.find(self.end)
            following = data.find(self.command, 1)
            if end < 0 and following < 0:
                # Un comando cortado no trae cierre: se da por cortado cuando llega el siguiente.
                self.pending = data
                return result
            whole = end >= 0 and (following < 0 or end < following)
            stop = end if whole else following
            result.append(self.record(data[len(self.prefix):stop], whole, read_perf))
            if result[-1].get('last'):
                self.notice = 'view_probe_ready' if result[-1]['stage'] == 'size' else 'view_probe_done'
            data = data[stop:]

    def take_notice(self, audible: bool) -> str | None:
        """Texto del aviso de final, una vez, cuando se pueda oír.

        Sesión c76aaca9: CK3 perdió el primer plano 6 s antes del final y el aviso se perdió.
        """
        if not audible:
            return None
        notice, self.notice = self.notice, None
        return notice

    def record(self, body: bytes, whole: bool, read_perf: float) -> dict[str, object]:
        base = {'event': 'view_probe', 'read_perf': read_perf, 'complete': whole}
        fields = body.split(b'|', 3 if body.startswith(b'view|') else 2)
        if fields[0] == b'size' and len(fields) == 3 and re.fullmatch(b'n+', fields[1]) and len(fields[1]) <= len(self.sizes):
            expected = self.sizes[len(fields[1]) - 1]
            received = len(re.match(b'x*', fields[2])[0])
            return {**base, 'stage': 'size', 'expected': expected, 'received': received,
                    'intact': whole and fields[2] == b'x' * expected, 'last': len(fields[1]) == len(self.sizes)}
        if fields[0] == b'view' and len(fields) == 4 and re.fullmatch(b'n+', fields[1]) and fields[2].decode('ascii', 'replace') in self.kinds:
            return {**base, 'stage': 'view', 'phase': len(fields[1]), 'kind': fields[2].decode(), 'bytes': len(fields[3]),
                    'items': fields[3].count(self.item), 'last': len(fields[1]) >= self.phases}
        return {**base, 'stage': 'invalid', 'bytes': len(body)}


# --- Congelamientos reales de CK3, medidos desde fuera (0.18.3) ---
# WM_NULL no hace nada en la ventana que lo recibe; solo vuelve cuando el hilo de la interfaz atiende sus mensajes. No
# es una pulsación ni una entrada. Va en su propio hilo: ni el gancho del teclado (Windows lo retira si tarda) ni el
# bucle que da la voz pueden esperar a un juego congelado. Solo se usa con la sonda de la vista (-ViewProbe).
STALL = 0.1             # segundos sin atender mensajes que cuentan como congelamiento
PAUSE = 0.002
TIMEOUT_MS = 5000
WM_NULL = 0


class GameWindow:
    """Ventana principal del proceso. Se busca por pid: la de primer plano puede ser la fantasma de Windows."""

    def __init__(self, pid: int) -> None:
        self.pid = pid
        self.handle = 0
        user = self.user = ctypes.WinDLL('user32', use_last_error=True)
        self.callback = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
        user.EnumWindows.argtypes = [self.callback, wintypes.LPARAM]
        user.EnumWindows.restype = wintypes.BOOL
        for name in ('IsWindow', 'IsWindowVisible'):
            getattr(user, name).argtypes = [wintypes.HWND]
            getattr(user, name).restype = wintypes.BOOL
        user.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
        user.GetWindowThreadProcessId.restype = wintypes.DWORD
        user.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
        user.GetWindowRect.restype = wintypes.BOOL
        user.SendMessageTimeoutW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM,
                                             wintypes.UINT, wintypes.UINT, ctypes.POINTER(ctypes.c_size_t)]
        user.SendMessageTimeoutW.restype = ctypes.c_ssize_t

    def find(self) -> int:
        """La ventana visible más grande del proceso: la pantalla de carga se cierra y da paso a la del juego."""
        found: list[tuple[int, int]] = []

        def visit(handle: int, _: int) -> bool:
            pid, rect = wintypes.DWORD(), wintypes.RECT()
            self.user.GetWindowThreadProcessId(handle, ctypes.byref(pid))
            if pid.value == self.pid and self.user.IsWindowVisible(handle) and self.user.GetWindowRect(handle, ctypes.byref(rect)):
                found.append(((rect.right - rect.left) * (rect.bottom - rect.top), handle))
            return True

        self.user.EnumWindows(self.callback(visit), 0)
        return max(found)[1] if found else 0

    def __call__(self) -> bool | None:
        """True si atendió el mensaje, False si se agotó la espera y None si no hay ventana."""
        if not self.handle or not self.user.IsWindow(self.handle):
            self.handle = 0
        if not self.handle or not self.user.IsWindowVisible(self.handle):
            # Una pantalla de carga puede ocultarse sin destruirse. Si no hay otra ventana se conserva la conocida:
            # Windows también oculta la de un juego colgado al poner la suya.
            self.handle = self.find() or self.handle
            if not self.handle:
                return None
        answer = ctypes.c_size_t()
        # Sin SMTO_ABORTIFHUNG: con él, un cuelgue de más de 5 s volvería al instante y parecería atendido tarde.
        return bool(self.user.SendMessageTimeoutW(self.handle, WM_NULL, 0, 0, 0, TIMEOUT_MS, ctypes.byref(answer)))


class StallWatch:
    def __init__(self, ping: Callable[[], bool | None], write: Callable[[dict[str, object]], None],
                 clock: Callable[[], float] = time.perf_counter) -> None:
        self.ping, self.write, self.clock = ping, write, clock
        self.lock = threading.Lock()
        self.pings: deque[tuple[float, float]] = deque(maxlen=4096)
        self.since: float | None = None
        self.stop = threading.Event()
        self.thread = threading.Thread(target=self.run, name='AAC-stall-watch', daemon=True)

    def step(self) -> bool:
        """Una consulta. False si todavía no hay ventana que consultar."""
        start = self.clock()
        answered = self.ping()
        end = self.clock()
        if answered is None:
            self.since = None
            return False
        if not answered:
            if self.since is None:
                self.since = start
                self.write({'event': 'game_stall_open', 'start': round(start, 6)})
            return True
        start, self.since = self.since if self.since is not None else start, None
        with self.lock:
            self.pings.append((start, end - start))
        if end - start >= STALL:
            self.write({'event': 'game_stall', 'start': round(start, 6), 'end': round(end, 6),
                        'ms': round((end - start) * 1000, 1)})
        return True

    def take(self, since: float) -> list[list[float]]:
        """Consultas terminadas desde la última llamada, sin las anteriores a «since»: [inicio, milisegundos]."""
        with self.lock:
            taken = [[round(start, 4), round(length * 1000, 1)] for start, length in self.pings if start >= since]
            self.pings.clear()
        return taken

    def run(self) -> None:
        try:
            while not self.stop.is_set():
                if self.step():
                    time.sleep(PAUSE)       # Event.wait redondea a 15 ms en Windows y se saltaría bloqueos cortos
                else:
                    self.stop.wait(0.5)
        except Exception as error:  # la voz no depende de esta medida
            self.write({'event': 'stall_watch_error', 'error': f'{type(error).__name__}: {error}'})

    def start(self) -> None:
        self.thread.start()

    def close(self) -> None:
        self.stop.set()
        if self.thread.is_alive():
            self.thread.join(0.5)


WINDOW_IDS = frozenset(('', 'main', 'tutorial', 'bookmarks', 'rules', 'rules_preset', 'dlc', 'dlc_info', 'character', 'lobby', 'geography', 'lobby_character', 'campaign', 'event'))


@dataclass(frozen=True)
class EngineContext:
    generation: int
    revision: int
    window: str
    main_focus: str
    tutorial_focus: str
    bookmarks_focus: str
    main_active: bool
    bookmarks_active: bool
    tutorial_prompt: bool | None


def parse_context(fields: list[str]) -> EngineContext:
    if len(fields) != 9:
        raise ValueError('Contexto AACD1 incompleto.')
    generation, revision, window, main, tutorial, bookmarks, main_active, bm_active, modal = fields
    if not re.fullmatch('g{0,4096}', generation) or not re.fullmatch('r{0,4096}', revision):
        raise ValueError('Generación o revisión AACD1 inválida.')
    if window not in WINDOW_IDS:
        raise ValueError('Ventana AACD1 inválida.')
    for focus in (main, tutorial, bookmarks):
        if not re.fullmatch('[a-z_]{0,64}', focus):
            raise ValueError('Foco AACD1 inválido.')
    if main_active not in ('0', '1') or bm_active not in ('0', '1') or modal not in ('0', '1', 'unknown'):
        raise ValueError('Estado del motor AACD1 inválido.')
    return EngineContext(len(generation), len(revision), window, main, tutorial, bookmarks,
                         main_active == '1', bm_active == '1', None if modal == 'unknown' else modal == '1')


@dataclass(frozen=True)
class GuiDiagnostic:
    session: str
    target: str
    callback_count: int
    counter_overflow: bool
    context: EngineContext
    widget_name: str
    raw_shortcut: str
    shortcut: str
    shortcut_context: EngineContext | None
    last_callback: EngineContext | None

    def record(self, delta: int) -> dict[str, object]:
        return {'event': 'gui_diagnostic', **asdict(self), 'callback_delta': delta,
                'callbacks_coalesced': delta > 1,
                # Las consultas todavía requieren contraste vivo con un atajo conocido.
                'shortcut_query_status': 'unvalidated' if self.shortcut_context else 'not_observed',
                'shortcut_contains_expression': any(c in self.raw_shortcut + self.shortcut for c in '[]$'),
                'timing': 'received; context sampled in engine; callback context captured before action'}


# Avisos de carga: claves de voice_text (0.9.2), en el idioma del juego.
CONTINUE_NOTICE = 'continuing_game'
LOADING_NOTICE = 'loading_game'
LOAD_MARKER = b"Setting idler 'Load Save'"
ENTER_WINDOW = 60.0
# 0.9.0 (run f3092a33): un Intro un segundo después de traer CK3 al frente se anunció y el juego no lo recibió; el
# jugador esperó 27 s en el menú. La marca llega 4-9 s después de un Intro que carga (run 061f3ec8): sin ella a los
# 15 s se avisa, y si la carga llega después se dice «Cargando partida».
LOAD_TIMEOUT = 15.0
NOT_LOADED_NOTICE = 'game_not_loading'
# Ctrl+Intro sobre un personaje del tutorial en la bienvenida (tools/tutorial.py, PLAY). El juego genera la partida en
# el mismo fotograma y la GUI no vuelve a emitir hasta la pantalla de carga, unos 20 s después (prueba del 17 de
# diciembre de 2026): como con Continuar, el aviso lo da la compañera al ver la tecla.
TUTORIAL_NOTICE = 'starting_tutorial'
TUTORIAL_PLAYS = frozenset(('play_first', 'play_second'))

LOADED_WINDOW = 120.0   # tras confirmar una carga, otro Intro sobre el mismo foco no abre un plazo nuevo


class LoadWatch:
    """Aviso de carga: al pulsar Intro sobre Continuar habilitado y confirmación del motor.

    Run 061f3ec8: la marca «Setting idler 'Load Save'» la escribe el motor ~3 s tras Intro,
    pero debug.log no se vuelca hasta que llegan más mensajes: el aviso salía 7-9 s tarde.
    Por eso se anuncia al pulsar Intro (solo con Continuar habilitado, el foco que el
    jugador oyó) y la marca solo lo confirma. Sin Intro reciente, la marca anuncia
    «Cargando partida» (carga desde Cargar).
    """
    def __init__(self) -> None:
        self.tail = b''
        self.enter: float | None = None
        self.warned = False
        self.stamp: tuple | None = None                 # foco del último Intro anunciado
        self.loaded: tuple[tuple | None, float] | None = None   # ese foco y la hora, al confirmarse la carga

    def reset(self) -> None:
        self.tail = b''

    def key(self, event: dict[str, object], now: float, enabled: bool = True) -> str | None:
        snapshot = event.get('last_snapshot') or {}
        modifiers = event.get('modifiers') or {}
        if not (enabled and event.get('event') == 'key_input' and event.get('key') == 'enter'
                and event.get('phase') == 'down' and not event.get('repeat') and isinstance(snapshot, dict)):
            return None
        if not any(modifiers.values()) and snapshot.get('window') == 'main' and snapshot.get('focus') == 'continue':
            stamp = (snapshot.get('generation'), snapshot.get('revision'))
            # Run 5ea67a4b: otro Intro ya cargando (el foco sigue siendo Continuar) abría un plazo nuevo, y 15 s después,
            # dentro de la partida, decía que no había empezado a cargar.
            if self.loaded is None or self.loaded[0] != stamp or now - self.loaded[1] > LOADED_WINDOW:
                self.enter, self.warned, self.loaded = now, False, None
            self.stamp = stamp
            return voice_text.t(CONTINUE_NOTICE)
        # Sin marca «Load Save» ni plazo: el tutorial empieza generando desde un destacado (idler 'Bookmark').
        if (modifiers.get('ctrl') and not modifiers.get('shift') and not modifiers.get('alt')
                and snapshot.get('window') == 'tutorial' and snapshot.get('focus') in TUTORIAL_PLAYS):
            return voice_text.t(TUTORIAL_NOTICE)
        return None

    def expired(self, now: float) -> str | None:
        """Aviso, una sola vez, si tras el Intro anunciado no llega la marca de carga en LOAD_TIMEOUT."""
        if self.enter is None or self.warned or now - self.enter < LOAD_TIMEOUT:
            return None
        self.warned = True
        return voice_text.t(NOT_LOADED_NOTICE)

    def feed(self, chunk: bytes, now: float) -> tuple[str | None, bool]:
        """Devuelve (aviso pendiente, marca de carga confirmada tras un Intro anunciado)."""
        data = self.tail + chunk
        self.tail = data[-(len(LOAD_MARKER) - 1):]
        if LOAD_MARKER not in data:
            return None, False
        recent = self.enter is not None and now - self.enter <= ENTER_WINDOW
        warned, self.enter, self.warned = self.warned, None, False
        self.loaded = (self.stamp, now)
        if recent and warned:
            return voice_text.t(LOADING_NOTICE), True     # se avisó de que no cargaba: la carga llegó tarde y se dice
        return (None, True) if recent else (voice_text.t(LOADING_NOTICE), False)


class CharacterProbeFeedback:
    """Avisos optativos, solo tras recibir la marca emitida por CK3 en AACD1."""
    def __init__(self, session: str, config: dict[str, object]) -> None:
        self.session = session
        self.enabled = config.get('enabled') is True
        self.marker = f'character-callback-probe-1:{session}'
        self.enabled = self.enabled and config.get('marker') == self.marker
        self.last_count: int | None = None
        self.overflow_reported = False

    def accept(self, record: dict[str, object], *, current_generation: int | None = None) -> str | None:
        context = record.get('context')
        if (not self.enabled or record.get('session') != self.session
                or record.get('target') != 'character_probe_key'
                or record.get('widget_name') != self.marker
                or not isinstance(context, dict) or context.get('window') != 'bookmarks'
                or context.get('bookmarks_active') is not True
                or context.get('tutorial_prompt') is not False):
            return None
        if current_generation is not None and context.get('generation') != current_generation:
            return None
        count = record.get('callback_count')
        if type(count) is not int or not 0 <= count <= 256:
            return None
        overflow = record.get('counter_overflow') is True
        if self.last_count is not None and (count < self.last_count or
                (count == self.last_count and (not overflow or self.overflow_reported))):
            return None
        first = self.last_count is None
        self.last_count = count
        if overflow:
            self.overflow_reported = True
            return 'Sonda Alt D: contador saturado; el recuento posterior no es válido.'
        prefix = f'Sonda de carga {self.session[:8]} recibida desde CK3. ' if first else ''
        suffix = ' Pulsa y suelta Alt D una vez; espera el anuncio.' if count == 0 else ''
        return f'{prefix}Contador de Alt D: {count}.{suffix}'


class DiagnosticDecoder:
    def __init__(self, session: str, targets: list[str]) -> None:
        self.session = session
        self.targets = frozenset(targets)
        self.pending = b''
        self.errors: list[str] = []
        self.latest: dict[str, GuiDiagnostic] = {}

    def reset(self) -> None:
        self.pending = b''
        self.latest.clear()
        self.errors.clear()

    def feed(self, chunk: bytes) -> list[dict[str, object]]:
        self.pending += chunk
        result: list[dict[str, object]] = []
        while True:
            start = self.pending.find(PREFIX)
            if start < 0:
                self.pending = self.pending[-len(PREFIX):]
                return result
            self.pending = self.pending[start:]
            end = self.pending.find(END, len(PREFIX))
            nested = self.pending.find(PREFIX, len(PREFIX))
            if nested >= 0 and (end < 0 or nested < end):
                self.errors.append('AACD1 incompleto; resincronización.')
                self.pending = self.pending[nested:]
                continue
            if end < 0:
                if len(self.pending) > MAX_MESSAGE:
                    self.errors.append('AACD1 excede el límite de tamaño.')
                    self.pending = self.pending[-len(PREFIX):]
                return result
            payload = self.pending[len(PREFIX):end]
            self.pending = self.pending[end+len(END):]
            try:
                item = self.parse(payload)
                if item is None:
                    continue
                previous = self.latest.get(item.target)
                if item == previous:
                    continue
                delta = item.callback_count - (previous.callback_count if previous else 0)
                if delta < 0:
                    raise ValueError('Contador AACD1 retrocedió dentro de la sesión.')
                self.latest[item.target] = item
                result.append(item.record(delta))
                if item.counter_overflow and (previous is None or not previous.counter_overflow):
                    self.errors.append(f'Contador saturado: {item.target}; recuento posterior incompleto.')
            except (ValueError, UnicodeDecodeError) as error:
                self.errors.append(str(error))

    def parse(self, payload: bytes) -> GuiDiagnostic | None:
        if len(payload) > MAX_MESSAGE:
            raise ValueError('AACD1 excede el límite de tamaño.')
        text = payload.decode('utf-8', errors='strict')
        sections: list[str] = []
        for marker in ('|AAC_NAME|', '|AAC_RAW|', '|AAC_SHORTCUT|', '|AAC_QUERY_CONTEXT|', '|AAC_CALLBACK|'):
            if text.count(marker) != 1:
                raise ValueError('Encuadre AACD1 inválido.')
            part, text = text.split(marker, 1)
            sections.append(part)
        header, name, raw, shortcut, query_context = sections
        fields = header.split('|')
        if len(fields) != 13:
            raise ValueError('Campos AACD1 inválidos.')
        session, target, counter, overflow, *context_fields = fields
        if session != self.session:
            return None
        if target not in self.targets:
            raise ValueError('Receptor AACD1 ajeno al manifiesto.')
        if not re.fullmatch('c{0,256}', counter) or overflow not in ('', '1'):
            raise ValueError('Contador AACD1 inválido.')
        if overflow and len(counter) != 256:
            raise ValueError('Saturación AACD1 incoherente.')
        context = parse_context(context_fields)
        sampled = parse_context(query_context.split(';')) if query_context else None
        callback = parse_context(text.split(';')) if text else None
        if bool(counter) != (callback is not None):
            raise ValueError('Callback AACD1 sin contexto o sin contador.')
        return GuiDiagnostic(session, target, len(counter), overflow == '1', context,
                             name, raw, shortcut, sampled, callback)

    def coverage(self) -> dict[str, object]:
        return {'event': 'gui_diagnostic_coverage', 'observed': sorted(self.latest),
                'not_observed': sorted(self.targets - self.latest.keys()),
                'note': 'Ausencia de observación no prueba ausencia del control ni de callbacks.'}
