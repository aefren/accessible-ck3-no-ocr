"""Diagnóstico de teclado y protección opcional contra Intro sostenido en eventos."""
from __future__ import annotations
from collections.abc import Callable
import ctypes
from ctypes import wintypes
from queue import Empty, Full, Queue
from event_model import EventEnterGuard, EventKeyGuard
import voice_text
import threading
import time
import unicodedata

KEYS = {0x25: 'left', 0x26: 'up', 0x27: 'right', 0x28: 'down', 0x0D: 'enter', 0x1B: 'escape',
        0x24: 'home', 0x23: 'end', 0x21: 'page_up', 0x22: 'page_down', 0x20: 'space',
        # 0.3.8: Q (Ctrl+Mayús+Q enfoca la barra lateral), para cruzar la pulsación con lo que recibió el juego.
        0x51: 'q',
        # 0.4.1: W (Alt+W abre Ver guerra; Ctrl+Mayús+W, la lista de guerras). El run 81c11cf2 no las registró.
        0x57: 'w',
        # 0.4.1: F1 (run 1db2f766: tras declarar guerra no se sabía si el juego seguía respondiendo).
        0x70: 'f1',
        # 0.9.1: F9 (Mayús+F9 abre Actividades; F9 sola, Decisiones): para comprobar que Mayús+F9 no abre las dos.
        0x78: 'f9',
        # 0.4.3: L (Ctrl+Mayús+L abre el estilo de vida; el run fbd78cb3 no la registró).
        0x4C: 'l',
        # 0.4.4: E y S (Ctrl+Mayús+E y Ctrl+Mayús+S de la sonda de acantonamiento).
        0x45: 'e', 0x53: 's'}
# 0.6.2: eco de lo que se escribe en un campo de texto del juego (nombre de la partida al guardar).
# Nombres de signos y teclas de edición: CHARACTERS de voice_text_<idioma>.py (0.9.2), en el idioma del juego.
NAMES = voice_text.Localized('CHARACTERS')
EDITING_KEYS = {0x08: 'backspace', 0x2E: 'delete', 0x25: 'left', 0x27: 'right', 0x24: 'home', 0x23: 'end'}


def spoken(character: str) -> str:
    """Una letra se dice tal cual (las mayúsculas, avisadas), un signo por su nombre."""
    if len(character) == 1 and character in NAMES:
        return NAMES[character]
    if character.isalpha() and character.isupper():
        return voice_text.t('capital_letter', character)
    return character


def key_text(vk: int, character: str) -> str:
    """Lo que se dice de una pulsación: su nombre si edita, si no el carácter que produce (vacío si ninguno)."""
    if vk in EDITING_KEYS:
        return NAMES[EDITING_KEYS[vk]]
    character = ''.join(c for c in character if c.isprintable())
    return spoken(character) if character else ''


ACCENTS = {'´': '\u0301', "'": '\u0301', '`': '\u0300', '^': '\u0302', '¨': '\u0308', '~': '\u0303'}


class TypedSearch:
    """0.17.2: texto escrito en el buscador de personajes. El juego dice si hay texto, pero no cuál.

    Se reconstruye con las pulsaciones. La fila «Escribe el nombre…» llega un momento después de Intro: las letras de
    ese intervalo también cuentan. Con el cursor movido, un atajo de Ctrl o una apertura no vista, el texto es
    desconocido (None) y la hoja solo dice que hay algo escrito.

    0.20.0: el campo de Buscar título (V) no se vacía al volver a escribir (KEEPS): lo nuevo sigue a lo que había. Al
    reabrir la ventana el juego selecciona el texto anterior y la primera letra podría sustituirlo: pasa a desconocido.
    La fila que aún no menciona texto («Intro: escribir») dice que el campo está vacío, también en otra partida."""

    SURFACES = ('character_finder_sheet', 'find_title_sheet')
    KEEPS = ('find_title_sheet',)

    def __init__(self, surface: str = 'character_finder_sheet') -> None:
        self.keeps = surface in self.KEEPS
        self.text: str | None = None    # lo que quedó escrito
        self.draft: str | None = None   # lo que se está escribiendo
        self.state = ''                 # '', 'armed' (Intro, sin confirmar), 'writing', 'done' (Intro o Escape al escribir)
        self.accent = ''

    def key(self, vk: int, character: str = '', dead: bool = False, ctrl: bool = False) -> None:
        if vk == 0x0D and not self.state:
            self.draft, self.state, self.accent = self.text if self.keeps else '', 'armed', ''
        elif self.state not in ('armed', 'writing'):
            return
        elif vk in (0x0D, 0x1B):
            # Sin confirmar puede ser otro Intro en otra fila: decide la fila que llegue.
            self.state = 'done' if self.state == 'writing' else ''
        elif self.draft is None:
            return
        elif vk in (0x25, 0x27, 0x24, 0x23, 0x2E) or ctrl:
            self.draft = None
        elif vk == 0x08:
            self.draft = self.draft[:-1]
        elif dead:
            self.accent = character
        else:
            character = ''.join(c for c in character if c.isprintable())
            if self.accent and character:
                if len(unicodedata.normalize('NFD', character)) == 1:
                    character = unicodedata.normalize('NFC', character + ACCENTS.get(self.accent, ''))
                self.accent = ''
            self.draft += character

    def opened(self) -> None:
        """La ventana se ha abierto de nuevo (aviso «open» de su hoja)."""
        if self.keeps and (self.text or self.state):
            self.text, self.state = None, ''

    def observe(self, text: str) -> str:
        """Texto de una fila del buscador, con lo escrito en lugar de «Hay texto escrito»."""
        if voice_text.rule('typing_row').match(text):
            if not self.state:
                self.draft = None
            if self.state != 'done':
                self.state = 'writing'
            return self.known(text) if self.keeps else text
        if self.state in ('writing', 'done'):
            self.text = self.draft
        self.state = ''
        if self.keeps and voice_text.rule('empty_search').match(text):
            self.text = ''
        return self.known(text)

    def known(self, text: str) -> str:
        if self.keeps and self.text == '':
            return voice_text.rule('typed_row').sub(lambda _: voice_text.t('typed_nothing'), text, count=1)
        if not self.text:
            return text
        return voice_text.rule('typed_row').sub(lambda _: voice_text.t('typed_text', self.text), text, count=1)


DOWN = (0x100, 0x104)
UP = (0x101, 0x105)


class KeyEdges:
    """Estado de repetición; no conserva teclas ajenas al diagnóstico."""
    def __init__(self, *, character_probe: bool = False, character_details: bool = False, geography: bool = False,
                 province: bool = False, summary: bool = False) -> None:
        self.held: set[int] = set()
        self.province_held: set[int] = set()
        self.tab_held: set[int] = set()
        self.summary_held: set[int] = set()
        self.province = province
        self.summary = summary
        self.detail_labels: dict[int, str] = {}
        self.sequence = 0
        self.character_probe = character_probe
        self.character_details = character_details
        self.geography = geography

    def observe(self, code: int, message: int, foreground: bool, *, alt: bool = False, shift: bool = False,
                ctrl: bool = False) -> dict[str, object] | None:
        if not foreground:
            self.held.clear()
            self.province_held.clear()
            self.tab_held.clear()
            self.summary_held.clear()
            self.detail_labels.clear()
            return None
        # Ctrl+Mayús+1…0 y Alt+X de provincias; la suelta se reconoce sin modificadores.
        # 0.4: Ctrl+Mayús+G (sonda de vecinos del señorío en F1).
        province_key = self.province and (((0x30 <= code <= 0x39 or code == 0x47) and ((ctrl and shift and not alt) or code in self.province_held))
                                          or (code == 0x58 and (alt or code in self.province_held)))
        if province_key:
            return self._province(code, message)
        # 0.5.5: Ctrl+1…4 (pestañas nativas de F1, F4 y la corte): sin esta traza no se sabía si se pulsaban.
        if self.province and 0x31 <= code <= 0x34 and ((ctrl and not shift and not alt) or code in self.tab_held):
            return self._tab(code, message)
        # Alt+Z del resumen de campaña; antes que la Z de las opciones del lobby.
        if self.summary and code == 0x5A and (alt or code in self.summary_held):
            return self._summary(code, message)
        probe_key = self.character_probe and code == 0x44 and (alt or code in self.held)
        detail_key = self.character_details and code == 0x56 and (alt or shift or code in self.held)
        geographic_key = self.geography and code in (0x47, 0x08)
        option_key = self.geography and (code in (0x58, 0x5A) or (code == 0x52 and (alt or code in self.held)))
        if (code not in KEYS and not probe_key and not detail_key and not geographic_key and not option_key) or message not in (*DOWN, *UP):
            return None
        detail_label = self.detail_labels.get(code, 'alt_v' if alt else 'shift_v')
        down = message in DOWN
        repeated = down and code in self.held
        if down:
            self.held.add(code)
            if detail_key:
                self.detail_labels[code] = detail_label
        else:
            self.held.discard(code)
            self.detail_labels.pop(code, None)
        self.sequence += 1
        label = ({0x52: 'alt_r', 0x58: 'x', 0x5A: 'z'}[code] if option_key else
                 ('g' if code == 0x47 else 'backspace') if geographic_key else detail_label if detail_key else 'alt_d' if probe_key else KEYS[code])
        return {'event': 'key_input', 'key': label, 'phase': 'down' if down else 'up',
                'repeat': repeated, 'input_sequence': self.sequence}

    def _province(self, code: int, message: int) -> dict[str, object] | None:
        if message not in (*DOWN, *UP):
            return None
        down = message in DOWN
        repeated = down and code in self.province_held
        (self.province_held.add if down else self.province_held.discard)(code)
        self.sequence += 1
        key = 'alt_x' if code == 0x58 else 'ctrl_shift_g' if code == 0x47 else f'ctrl_shift_{code - 0x30}'
        return {'event': 'key_input', 'key': key, 'phase': 'down' if down else 'up',
                'repeat': repeated, 'input_sequence': self.sequence}


    def _tab(self, code: int, message: int) -> dict[str, object] | None:
        if message not in (*DOWN, *UP):
            return None
        down = message in DOWN
        repeated = down and code in self.tab_held
        (self.tab_held.add if down else self.tab_held.discard)(code)
        self.sequence += 1
        return {'event': 'key_input', 'key': f'ctrl_{code - 0x30}', 'phase': 'down' if down else 'up',
                'repeat': repeated, 'input_sequence': self.sequence}

    def _summary(self, code: int, message: int) -> dict[str, object] | None:
        if message not in (*DOWN, *UP):
            return None
        down = message in DOWN
        repeated = down and code in self.summary_held
        (self.summary_held.add if down else self.summary_held.discard)(code)
        self.sequence += 1
        return {'event': 'key_input', 'key': 'alt_z', 'phase': 'down' if down else 'up',
                'repeat': repeated, 'input_sequence': self.sequence}


class Activity:
    """Espera interrumpible sin cambiar la resolución global de Windows."""
    def __init__(self) -> None:
        self.fallback = threading.Event()
        self.handles = None
        if not hasattr(ctypes, 'WinDLL'):
            return
        k = self.kernel = ctypes.WinDLL('kernel32', use_last_error=True)
        handle = wintypes.HANDLE
        k.CreateEventW.argtypes = [ctypes.c_void_p, wintypes.BOOL, wintypes.BOOL, wintypes.LPCWSTR]
        k.CreateEventW.restype = handle
        k.CreateWaitableTimerExW.argtypes = [ctypes.c_void_p, wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD]
        k.CreateWaitableTimerExW.restype = handle
        k.SetWaitableTimer.argtypes = [handle, ctypes.POINTER(ctypes.c_longlong), wintypes.LONG,
                                       ctypes.c_void_p, ctypes.c_void_p, wintypes.BOOL]
        k.WaitForMultipleObjects.argtypes = [wintypes.DWORD, ctypes.POINTER(handle), wintypes.BOOL, wintypes.DWORD]
        k.WaitForMultipleObjects.restype = wintypes.DWORD
        for function in (k.SetEvent, k.ResetEvent, k.CloseHandle):
            function.argtypes = [handle]
        # CREATE_WAITABLE_TIMER_HIGH_RESOLUTION, TIMER_MODIFY_STATE | SYNCHRONIZE.
        timer = k.CreateWaitableTimerExW(None, None, 2, 0x100002)
        if timer:
            event = k.CreateEventW(None, True, False, None)
            if event:
                self.handles = (handle * 2)(event, timer)
            else:
                k.CloseHandle(timer)

    def set(self) -> None:
        if self.handles is None:
            self.fallback.set()
        else:
            self.kernel.SetEvent(self.handles[0])

    def clear(self) -> None:
        if self.handles is None:
            self.fallback.clear()
        else:
            self.kernel.ResetEvent(self.handles[0])

    def wait(self, seconds: float) -> bool:
        if self.handles is None:
            return self.fallback.wait(seconds)
        due = ctypes.c_longlong(-int(seconds * 10_000_000))
        if not self.kernel.SetWaitableTimer(self.handles[1], ctypes.byref(due), 0, None, None, False):
            raise ctypes.WinError(ctypes.get_last_error())
        result = self.kernel.WaitForMultipleObjects(2, self.handles, False, 0xffffffff)
        if result not in (0, 1):
            raise ctypes.WinError(ctypes.get_last_error())
        return result == 0

    def close(self) -> None:
        if self.handles is not None:
            for handle in self.handles:
                self.kernel.CloseHandle(handle)
            self.handles = None


class KeyboardTrace:
    """Hook de diagnóstico con cola; nunca escribe archivos desde el callback."""
    def __init__(self, pid: int, context: Callable[[], dict[str, object] | None], *,
                 character_probe: bool = False, character_details: bool = False, geography: bool = False,
                 event_navigation: bool = False, province: bool = False, summary: bool = False) -> None:
        self.pid = pid
        self.context = context
        self.event_navigation = event_navigation
        self.character_probe = character_probe
        self.character_details = character_details
        self.geography = geography
        self.province = province
        self.summary = summary
        self.events: Queue[dict[str, object]] = Queue(maxsize=2048)
        self.dropped = 0
        self.reported_dropped = 0
        self.activity = Activity()
        self.stopping = threading.Event()
        self.ready = threading.Event()
        self.thread_id = 0
        self.worker = threading.Thread(target=self.run, name='AAC-keyboard-diagnostic', daemon=True)
        self.worker.start()

    def enqueue(self, event: dict[str, object]) -> None:
        try:
            self.events.put_nowait(event)
            self.activity.set()
        except Full:
            self.dropped += 1

    def drain(self) -> list[dict[str, object]]:
        # Limpiar antes de vaciar conserva cualquier aviso que llegue durante el ciclo.
        self.activity.clear()
        events = []
        while True:
            try:
                events.append(self.events.get_nowait())
            except Empty:
                break
        dropped = self.dropped
        if dropped != self.reported_dropped:
            events.append({'event': 'keyboard_trace_overflow', 'dropped_total': dropped})
            self.reported_dropped = dropped
        return events

    def close(self) -> None:
        self.stopping.set()
        self.ready.wait(timeout=2)
        if self.thread_id:
            user = ctypes.WinDLL('user32', use_last_error=True)
            user.PostThreadMessageW.argtypes = [wintypes.DWORD, wintypes.UINT, ctypes.c_size_t, ctypes.c_ssize_t]
            user.PostThreadMessageW.restype = wintypes.BOOL
            user.PostThreadMessageW(self.thread_id, 0x12, 0, 0)  # WM_QUIT
        self.worker.join(timeout=3)
        if self.worker.is_alive():
            self.enqueue({'event': 'keyboard_trace_shutdown_timeout'})
        else:
            self.activity.close()

    def run(self) -> None:
        hook = None
        user = None
        try:
            user = ctypes.WinDLL('user32', use_last_error=True)
            kernel = ctypes.WinDLL('kernel32', use_last_error=True)
            callback_type = ctypes.WINFUNCTYPE(ctypes.c_ssize_t, ctypes.c_int, ctypes.c_size_t, ctypes.c_ssize_t)

            class KeyboardData(ctypes.Structure):
                _fields_ = [('vkCode', wintypes.DWORD), ('scanCode', wintypes.DWORD),
                            ('flags', wintypes.DWORD), ('time', wintypes.DWORD),
                            ('dwExtraInfo', ctypes.c_size_t)]

            user.SetWindowsHookExW.argtypes = [ctypes.c_int, callback_type, wintypes.HINSTANCE, wintypes.DWORD]
            user.SetWindowsHookExW.restype = wintypes.HHOOK
            user.CallNextHookEx.argtypes = [wintypes.HHOOK, ctypes.c_int, ctypes.c_size_t, ctypes.c_ssize_t]
            user.CallNextHookEx.restype = ctypes.c_ssize_t
            user.UnhookWindowsHookEx.argtypes = [wintypes.HHOOK]
            user.UnhookWindowsHookEx.restype = wintypes.BOOL
            user.GetForegroundWindow.argtypes = []
            user.GetForegroundWindow.restype = wintypes.HWND
            user.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
            user.GetWindowThreadProcessId.restype = wintypes.DWORD
            user.GetAsyncKeyState.argtypes = [ctypes.c_int]
            user.GetAsyncKeyState.restype = ctypes.c_short
            user.GetKeyboardState.argtypes = [ctypes.c_void_p]
            user.GetKeyboardState.restype = wintypes.BOOL
            user.GetKeyboardLayout.argtypes = [wintypes.DWORD]
            user.GetKeyboardLayout.restype = ctypes.c_void_p
            user.ToUnicodeEx.argtypes = [wintypes.UINT, wintypes.UINT, ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_int,
                                         wintypes.UINT, ctypes.c_void_p]
            user.ToUnicodeEx.restype = ctypes.c_int
            user.GetMessageW.argtypes = [ctypes.POINTER(wintypes.MSG), wintypes.HWND, wintypes.UINT, wintypes.UINT]
            user.GetMessageW.restype = ctypes.c_int
            user.PeekMessageW.argtypes = [ctypes.POINTER(wintypes.MSG), wintypes.HWND, wintypes.UINT, wintypes.UINT, wintypes.UINT]
            user.PeekMessageW.restype = wintypes.BOOL
            kernel.GetCurrentThreadId.argtypes = []
            kernel.GetCurrentThreadId.restype = wintypes.DWORD
            kernel.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
            kernel.GetModuleHandleW.restype = wintypes.HMODULE
            edges = KeyEdges(character_probe=self.character_probe, character_details=self.character_details, geography=self.geography,
                             province=self.province, summary=self.summary)

            enter_guard = EventEnterGuard()
            event_keys = EventKeyGuard()

            @callback_type
            def callback(code: int, message: int, address: int) -> int:
                try:
                    if code >= 0 and not self.stopping.is_set():
                        pid = wintypes.DWORD()
                        user.GetWindowThreadProcessId(user.GetForegroundWindow(), ctypes.byref(pid))
                        data = ctypes.cast(address, ctypes.POINTER(KeyboardData)).contents
                        context = self.context()
                        modified = any(user.GetAsyncKeyState(key) & 0x8000 for key in (0x10, 0x11, 0x12, 0x5B, 0x5C, 0x2D, 0x14))
                        event_focus = context is not None and context.get('window') == 'event'
                        searching = bool(context) and context.get('window') in TypedSearch.SURFACES
                        if context and (context.get('typing') or searching) and message in DOWN and pid.value == self.pid:
                            # 0.6.2: eco de lo que se escribe en un campo del juego (companion/typing_echo.py).
                            state = (ctypes.c_ubyte * 256)()
                            for modifier in (0x10, 0x11, 0x12):
                                state[modifier] = 0x80 if user.GetAsyncKeyState(modifier) & 0x8000 else 0
                            state[0x14] = 1 if user.GetAsyncKeyState(0x14) & 1 else 0
                            buffer = ctypes.create_unicode_buffer(8)
                            produced = user.ToUnicodeEx(data.vkCode, data.scanCode, state, buffer, 8, 4, user.GetKeyboardLayout(0))
                            text = key_text(data.vkCode, buffer.value if produced > 0 else '')
                            if searching and data.vkCode not in (0x10, 0x11, 0x12, 0x14, *range(0xA0, 0xA6)):
                                self.enqueue({'event': 'search_key', 'surface': context.get('window'), 'vk': data.vkCode, 'character': buffer.value if produced else '',
                                              'dead': produced < 0, 'ctrl': bool(state[0x11]) and not state[0x12]})
                            if text and context.get('typing'):
                                self.enqueue({'event': 'typed_key', 'vk': data.vkCode, 'text': text})
                        reader_chord = any(user.GetAsyncKeyState(key) & 0x8000 for key in (0x11, 0x5B, 0x5C, 0x2D, 0x14))
                        blocked = self.event_navigation and enter_guard.observe(data.vkCode,
                            message in DOWN, message in UP, foreground=pid.value == self.pid,
                            event_focus=event_focus,
                            modified=modified)
                        blocked_background = self.event_navigation and event_keys.observe(data.vkCode,
                            message in DOWN, message in UP, foreground=pid.value == self.pid,
                            event_focus=event_focus, reader_chord=reader_chord,
                            can_activate=bool(context and context.get('can_activate')),
                            editing=bool(context and context.get('editing')),
                            name_row=bool(context and context.get('name_row')), now=time.monotonic(),
                            expanded=bool(context and context.get('expanded')), alt=bool(user.GetAsyncKeyState(0x12) & 0x8000),
                            shift=bool(user.GetAsyncKeyState(0x10) & 0x8000))
                        event = edges.observe(data.vkCode, message, pid.value == self.pid,
                                              alt=bool(user.GetAsyncKeyState(0x12) & 0x8000),
                                              shift=bool(user.GetAsyncKeyState(0x10) & 0x8000),
                                              ctrl=bool(user.GetAsyncKeyState(0x11) & 0x8000))
                        if event is not None:
                            event.update({'source': 'windows_keyboard_hook', 'input_monotonic': time.monotonic(),
                                          'input_perf': round(time.perf_counter(), 6),
                                          'windows_time_ms': data.time, 'injected': bool(data.flags & 0x10),
                                          'modifiers': {name: bool(user.GetAsyncKeyState(key) & 0x8000)
                                                        for name, key in (('shift', 0x10), ('ctrl', 0x11), ('alt', 0x12))},
                                          'last_snapshot': context, 'blocked_event_repeat': blocked,
                                          'blocked_event_background': blocked_background})
                            self.enqueue(event)
                        if blocked_background and event is None:
                            self.enqueue({'event': 'event_key_blocked', 'vk': data.vkCode,
                                          'phase': 'down' if message in DOWN else 'up', 'last_snapshot': context})
                        if blocked or blocked_background:
                            return 1
                except Exception as error:
                    self.enqueue({'event': 'keyboard_trace_error', 'error': str(error)})
                # Salvo la repetición de Intro ya iniciada en evento, ceder entrada.
                return user.CallNextHookEx(None, code, message, address)

            msg = wintypes.MSG()
            user.PeekMessageW(ctypes.byref(msg), None, 0, 0, 0)  # Crear la cola antes de publicar el id.
            self.thread_id = kernel.GetCurrentThreadId()
            hook = user.SetWindowsHookExW(13, callback, kernel.GetModuleHandleW(None), 0)
            if not hook:
                raise ctypes.WinError(ctypes.get_last_error())
            self.enqueue({'event': 'keyboard_trace_started', 'pid': self.pid,
                          'keys': list(KEYS.values()) + (['alt_d'] if self.character_probe else [])
                                  + (['alt_v', 'shift_v'] if self.character_details else [])
                                  + (['g', 'backspace', 'alt_r', 'x', 'z'] if self.geography else [])
                                  + ([f'ctrl_shift_{n}' for n in range(10)] + ['alt_x', 'ctrl_shift_g', 'ctrl_1', 'ctrl_2', 'ctrl_3', 'ctrl_4'] if self.province else [])
                                  + (['alt_z'] if self.summary else [])})
            self.ready.set()
            while not self.stopping.is_set():
                status = user.GetMessageW(ctypes.byref(msg), None, 0, 0)
                if status == -1:
                    raise ctypes.WinError(ctypes.get_last_error())
                if status == 0:
                    break
        except Exception as error:
            self.enqueue({'event': 'keyboard_trace_error', 'error': str(error)})
        finally:
            self.ready.set()
            if hook and user is not None:
                if not user.UnhookWindowsHookEx(hook):
                    self.enqueue({'event': 'keyboard_trace_error', 'error': 'No se pudo retirar el hook de diagnóstico.'})
            self.enqueue({'event': 'keyboard_trace_stopped'})
