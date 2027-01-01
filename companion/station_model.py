"""Sonda de acantonamiento (0.4.4, AACSP1): voz del estado y clic de mapa comprobado.

Excepción a la regla del ratón autorizada por el jugador el 15 de octubre de 2026: un clic
sintético solo sustituye al clic de mapa que el juego exige para acantonar, en la posición
que fija el juego y con el resultado comprobado, nunca por imagen (AGENTS.md).

- Run f6cb41d3: el cursor del jugador estaba en la esquina (0,0) y CK3 desplaza el mapa por el
  borde de la pantalla; en el modo (que oculta el HUD) la cámara se iba al noroeste. El
  puntero se aparca en el centro de la ventana al entrar en el modo («mode») y vuelve a su
  sitio al salir («end»).
- Run 08f148ef: Province.PanCameraTo deja la baronía en el centro y el clic allí acantona.
- Runs 08f148ef y c7324dfe: el juego no expone qué provincia hay bajo el puntero (el icono de
  acantonamiento aparece en todas las posesiones válidas; Holding.IsHovered no se enciende).
  Decisión del jugador: comprobar después del clic. Un solo clic en el centro, solo en
  baronías válidas (la interfaz rechaza las demás), y el resultado se lee del acantonamiento
  del regimiento (mensaje «maa» de su vista).

Ampliación autorizada por el jugador el 2 de enero de 2027 (0.27.2): el clic izquierdo que cambia el aspecto
de un mensaje en la configuración de mensajes (ListClick; tools/messages_sheet.py). Comparte el protocolo,
el ratón y el descarte de repeticiones.
"""
from __future__ import annotations

from dataclasses import dataclass
import ctypes
from ctypes import wintypes

from voice_text import t


PREFIX = b'Running console command: help help AACSP1|'
END = b'|AAC_END|'
SETTLE = 0.3             # el puntero vuelve al centro antes del clic
UP_DELAY = 0.08
RESULT_WAIT = 4.0
STATS = ('stat_damage', 'stat_toughness', 'stat_pursuit', 'stat_screen', 'stat_siege')   # claves de voice_text
REFUSALS = {'current': 'refuse_current', 'leased': 'refuse_leased', 'other': 'refuse_other'}

INPUT_MOUSE, MOUSEEVENTF_LEFTDOWN, MOUSEEVENTF_LEFTUP = 0, 0x0002, 0x0004


@dataclass(frozen=True)
class StationMessage:
    session: str
    kind: str
    token: str
    fields: tuple[str, ...]


def parse(chunk: bytes, session: str) -> tuple[list[StationMessage], bytes]:
    """Mensajes completos y el resto sin terminar (se antepone al bloque siguiente).

    Run 08f148ef: el motivo del botón de acantonar trae un salto de línea («…\\nHaz clic
    secundario para quitar…») y el mensaje ocupaba dos líneas de debug.log; se perdía.
    """
    messages = []
    position = 0
    while True:
        start = chunk.find(PREFIX, position)
        if start < 0:
            return messages, b''
        end = chunk.find(END, start + len(PREFIX))
        if end < 0:
            return messages, chunk[start:]
        body = chunk[start + len(PREFIX):end].decode('utf-8', 'replace').replace('\r', '').replace('\n', ' ').split('|')
        position = end + len(END)
        if len(body) >= 3 and body[0] == session:
            messages.append(StationMessage(body[0], body[1], body[2], tuple(body[3:])))


def place(value: str) -> tuple[str, str]:
    """«1234~Baronía de X» → (id, nombre); vacío → ('', '')."""
    ident, _, name = value.partition('~')
    return ident, name


def number(value: str) -> str:
    return value if value.startswith('-') else f'+{value}'


def target_text(fields: tuple[str, ...]) -> str:
    """Casilla de la lista: «2 de 6: Dover (Castillo), condado de Kent. Daño +1,0, …»."""
    index, count, _key, _ident, barony, county, *rest = fields
    stats, occupant, current = rest[:5], rest[5] if len(rest) > 5 else '', rest[6] if len(rest) > 6 else '0'
    kind = rest[7] if len(rest) > 7 else ''
    in_domain = rest[11] if len(rest) > 11 else '1'
    total = count.rstrip('+')
    # Run fc08a29a (decisión del jugador): la posición en la lista va al final.
    text = f'{barony}' + (f' ({kind})' if kind else '') + f', {county}.'
    position = t('position_of', index, total)
    if in_domain == '0':
        # Run c7324dfe: templos cedidos («no está en tu dominio» en el tooltip del juego).
        return text + t('station_leased') + position
    if stats:
        text += ' ' + ', '.join(f'{t(label)} {number(value)}' for label, value in zip(STATS, stats)).capitalize() + '.'
    if current == '1':
        text += t('station_current')
    elif occupant:
        text += t('station_occupied', occupant)
    if count.endswith('+') and index == total:
        text += t('station_more')
    return text + position


class Mouse:
    """Cursor y clic en la ventana de CK3 en primer plano (user32)."""

    def __init__(self, pid: int) -> None:
        self.pid = pid
        self.user = ctypes.WinDLL('user32', use_last_error=True)
        u = self.user
        u.GetForegroundWindow.restype = wintypes.HWND
        u.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
        u.GetClientRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
        u.ClientToScreen.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.POINT)]
        u.GetCursorPos.argtypes = [ctypes.POINTER(wintypes.POINT)]
        u.SetCursorPos.argtypes = [ctypes.c_int, ctypes.c_int]
        # Coordenadas físicas: CK3 declara conocer el DPI; sin esto Windows las escalaría.
        try:
            u.SetThreadDpiAwarenessContext.argtypes = [ctypes.c_void_p]
            u.SetThreadDpiAwarenessContext.restype = ctypes.c_void_p
            u.SetThreadDpiAwarenessContext(ctypes.c_void_p(-4))
        except AttributeError:
            pass

    def window(self) -> int | None:
        hwnd = self.user.GetForegroundWindow()
        pid = wintypes.DWORD()
        self.user.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        return hwnd if hwnd and pid.value == self.pid else None

    def center(self, hwnd: int) -> tuple[int, int]:
        """Centro del área cliente en coordenadas de pantalla."""
        rect = wintypes.RECT()
        self.user.GetClientRect(hwnd, ctypes.byref(rect))
        point = wintypes.POINT(rect.right // 2, rect.bottom // 2)
        self.user.ClientToScreen(hwnd, ctypes.byref(point))
        return point.x, point.y

    def above(self, hwnd: int) -> tuple[int, int]:
        """En la vertical del centro, cerca del borde superior del área cliente."""
        rect = wintypes.RECT()
        self.user.GetClientRect(hwnd, ctypes.byref(rect))
        point = wintypes.POINT(rect.right // 2, rect.bottom // 10)
        self.user.ClientToScreen(hwnd, ctypes.byref(point))
        return point.x, point.y

    def cursor(self) -> tuple[int, int]:
        point = wintypes.POINT()
        self.user.GetCursorPos(ctypes.byref(point))
        return point.x, point.y

    def move_cursor(self, x: int, y: int) -> bool:
        return bool(self.user.SetCursorPos(x, y))

    def button(self, down: bool) -> bool:
        class MOUSEINPUT(ctypes.Structure):
            _fields_ = [('dx', wintypes.LONG), ('dy', wintypes.LONG), ('mouseData', wintypes.DWORD),
                        ('dwFlags', wintypes.DWORD), ('time', wintypes.DWORD), ('dwExtraInfo', ctypes.c_size_t)]

        class INPUT(ctypes.Structure):
            class _U(ctypes.Union):
                _fields_ = [('mi', MOUSEINPUT), ('pad', ctypes.c_byte * 32)]
            _fields_ = [('type', wintypes.DWORD), ('u', _U)]
        event = INPUT(type=INPUT_MOUSE)
        event.u.mi = MOUSEINPUT(0, 0, 0, MOUSEEVENTF_LEFTDOWN if down else MOUSEEVENTF_LEFTUP, 0, 0)
        return self.user.SendInput(1, ctypes.byref(event), ctypes.sizeof(INPUT)) == 1


Out = list[tuple[dict[str, object], str]]


class ListClick:
    """Clic izquierdo sobre la opción de una lista desplegable que la hoja ha puesto bajo el puntero (0.27.2).

    La hoja de mensajes coloca en el centro de la ventana una lista invisible con una sola opción, la pedida, y manda:
    «aim», para llevar allí el puntero; «press», cuando el juego confirma que está sobre la lista; y «done», con el
    resultado leído del juego. La compañera no hace clic sin «press», y los dos puntos en los que lo hace están dentro
    de esa tapa: el control llega hasta el centro de la ventana y la lista se abre desde el centro hacia abajo.

    Son los dos clics de quien usa el ratón: el primero, sobre el centro, abre la lista; el segundo, debajo, elige. En
    0.27.2 los dos caían en el mismo sitio, pero CK3 aparta la lista que pisa a su control, y el segundo la cerraba
    (sesión aca15dcf). «done» cancela lo que quede. Antes de cada pulsación, CK3 tiene que seguir en primer plano y la
    ventana de mensajes, encima. No habla: el resultado lo dice la hoja.
    """

    REACH = 60               # píxeles del centro a cada clic; el control y la opción miden 200 unidades (140 píxeles al 70 %)
    SETTLE = 0.1             # entre mover el puntero y lo siguiente, para que el juego vea qué hay debajo
    HOLD = 0.15              # entre pulsar y soltar
    GAP = 0.55               # para que la lista se coloque; más que un doble clic de Windows, que la cerraría
    LIMIT = 6.0              # sin «done», el cursor vuelve a su sitio

    def __init__(self, mouse, top) -> None:
        self.mouse, self.top = mouse, top
        self.surface = ''                     # hoja que pidió el clic; vacía, sin petición en curso
        self.saved: tuple[int, int] | None = None
        self.steps: list[tuple[str, float]] = []   # (paso, espera desde el anterior)
        self.due = self.expires = 0.0
        self.down = False

    def accept(self, kind: str, fields: tuple[str, ...], now: float) -> Out:
        record: dict[str, object] = {'event': 'list_click', 'kind': kind, 'fields': list(fields)}
        if kind == 'aim':
            out = self.finish('replaced') if self.surface else []
            self.surface = fields[0] if fields else ''
            self.expires = now + self.LIMIT
            hwnd = self.mouse.window()
            reason = self.blocked(hwnd)
            if reason:
                self.surface = ''
                return out + [({**record, 'aborted': reason}, '')]
            self.saved = self.mouse.cursor()
            # El juego solo avisa al entrar en la lista: el puntero llega desde fuera, aunque ya descansara en el centro.
            self.mouse.move_cursor(*self.mouse.above(hwnd))
            self.plan([('open', self.SETTLE)], now)
            return out + [({**record, 'saved': list(self.saved)}, '')]
        if kind == 'press':
            if not self.surface:
                return [({**record, 'aborted': 'no_aim'}, '')]
            self.expires = now + self.LIMIT
            self.plan([('open', 0.0), ('down', self.SETTLE), ('up', self.HOLD),
                       ('choose', self.GAP), ('down', self.SETTLE), ('up', self.HOLD)], now)
            return [(record, '')]
        return [(record, '')] + (self.finish('done') if self.surface else [])

    def plan(self, steps: list[tuple[str, float]], now: float) -> None:
        self.steps, self.due = steps, now + steps[0][1]

    def blocked(self, hwnd: int | None) -> str:
        if hwnd is None:
            return 'background'
        return '' if self.top() == self.surface else 'window'

    def finish(self, reason: str) -> Out:
        """Suelta el botón si está pulsado, olvida los clics pendientes y devuelve el cursor."""
        released = self.mouse.button(False) if self.down else None
        moved = self.mouse.move_cursor(*self.saved) if self.saved is not None else None
        self.surface, self.saved, self.steps, self.down = '', None, [], False
        return [({'event': 'list_click_end', 'reason': reason, 'released': released, 'restored': moved}, '')]

    def poll(self, now: float) -> Out:
        if not self.surface:
            return []
        hwnd = self.mouse.window()
        reason = self.blocked(hwnd)
        if reason:
            return self.finish(reason)
        if now >= self.expires:
            return self.finish('timeout')
        if not self.steps or now < self.due:
            return []
        step = self.steps.pop(0)[0]
        if self.steps:
            self.due = now + self.steps[0][1]
        if step in ('open', 'choose'):
            x, y = self.mouse.center(hwnd)
            moved = self.mouse.move_cursor(x, y + (self.REACH if step == 'choose' else -self.REACH))
            return [({'event': 'list_click_step', 'step': step, 'sent': moved}, '')]
        self.down = step == 'down'
        return [({'event': 'list_click_step', 'step': step, 'sent': self.mouse.button(self.down)}, '')]


class StationProbe:
    """Estado de la sonda: lo que se dice, el puntero aparcado, el clic y su comprobación."""

    def __init__(self, session: str, mouse, top=lambda: '') -> None:
        self.session = session
        self.mouse = mouse
        self.list_click = ListClick(mouse, top)   # «top»: la ventana de encima, según la pila de la compañera
        self.last = ('', '')                      # tipo y testigo del último mensaje atendido
        self.hover = ''               # diagnóstico: «id~HSIC» de la baronía elegida
        self.saved: tuple[int, int] | None = None   # cursor del jugador antes del modo
        self.click: dict[str, object] | None = None
        self.last_maa = ''
        self.pending = b''

    # --- mensajes ---------------------------------------------------------------
    def feed(self, chunk: bytes, now: float) -> Out:
        """(registro, voz) por mensaje nuevo; la voz puede estar vacía."""
        out: Out = []
        messages, rest = parse(self.pending + chunk, self.session)
        self.pending = rest[-65536:]
        for message in messages:
            # El emisor solo repite el último mensaje de la consola. 0.27.2: el testigo vuelve a empezar al pasar por el menú
            # principal, así que se compara con el anterior y no con todos los de la sesión.
            if (message.kind, message.token) == self.last:
                continue
            self.last = (message.kind, message.token)
            out += self.accept(message, now)
        return out

    def accept(self, m: StationMessage, now: float) -> Out:
        if m.kind in ('aim', 'press', 'done'):
            return self.list_click.accept(m.kind, m.fields, now)
        record: dict[str, object] = {'event': 'station_probe', 'kind': m.kind, 'token': len(m.token), 'fields': list(m.fields)}
        f = m.fields
        if m.kind == 'maa' and len(f) >= 4:
            return self.regiment(record, f, now)
        if m.kind == 'mode' and len(f) >= 4:
            regiment, origin, count, flags = f[:4]
            text = t('station_mode', regiment, t('stationed_in', origin) if origin else t('not_stationed'), count.rstrip('+'))
            record['flags'] = flags
            if len(f) > 4:
                text += target_text(f[4:])
            return [(record, text)] + self.park()
        if m.kind == 'end':
            return [(record, '')] + self.restore()
        if m.kind == 'target':
            return [(record, target_text(f))]
        if m.kind == 'hover':
            self.hover = f[0] if f else ''
            return [(record, '')]
        if m.kind == 'refuse' and len(f) >= 2:
            return [(record, t('cannot_station', place(f[0])[1], t(REFUSALS.get(f[1], REFUSALS['other']))))]
        if m.kind == 'click' and f:
            return [(record, '')] + self.start_click(place(f[0]), f[1] if len(f) > 1 else '', now)
        return [(record, '')]

    def regiment(self, record: dict[str, object], f: tuple[str, ...], now: float) -> Out:
        """Estado de la vista del regimiento; tras un clic, es la comprobación del resultado."""
        regiment, _, origin = f[0].partition('~')
        c = self.click
        if c is not None and c['phase'] in ('up', 'result'):
            c['origin'] = origin
            if origin == c['name']:
                self.click, self.last_maa = None, f[0]
                return [(record, ''), ({'event': 'station_click_result', 'target': c['id'], 'stationed': True},
                                       t('regiment_stationed', regiment, origin))]
            return [(record, '')]
        # 0.4.4: la vista del regimiento la lee su hoja (regiment_sheet, AACRG1); este aviso solo
        # sirve para comprobar el resultado de un clic.
        self.last_maa = f[0]
        return [(record, '')]

    # --- puntero aparcado --------------------------------------------------------
    def park(self) -> Out:
        """Centro de la ventana mientras dura el modo: lejos del borde, que desplaza el mapa."""
        hwnd = self.mouse.window()
        if hwnd is None:
            return [({'event': 'station_pointer_not_parked', 'reason': 'background'}, '')]
        if self.saved is None:
            self.saved = self.mouse.cursor()
        x, y = self.mouse.center(hwnd)
        moved = self.mouse.move_cursor(x, y)
        return [({'event': 'station_pointer_parked', 'screen': [x, y], 'saved': list(self.saved), 'moved': moved}, '')]

    def restore(self) -> Out:
        if self.saved is None:
            return []
        saved, self.saved = self.saved, None
        moved = self.mouse.move_cursor(*saved)
        return [({'event': 'station_pointer_restored', 'screen': list(saved), 'moved': moved}, '')]

    # --- clic y comprobación -----------------------------------------------------
    def start_click(self, target: tuple[str, str], hover: str, now: float) -> Out:
        """La interfaz ya centró la cámara en la baronía (PanCameraTo) y esperó a que llegara."""
        ident, name = target
        hwnd = self.mouse.window()
        if hwnd is None:
            return [({'event': 'station_click_aborted', 'reason': 'background'},
                     t('click_background'))]
        if self.saved is None:
            self.saved = self.mouse.cursor()
        cx, cy = self.mouse.center(hwnd)
        moved = self.mouse.move_cursor(cx, cy)
        self.click = dict(id=ident, name=name, phase='settle', deadline=now + SETTLE, started=now, origin=None)
        return [({'event': 'station_pointer', 'screen': [cx, cy], 'moved': moved, 'target': ident, 'hover': hover},
                 t('stationing_in', name))]

    def poll(self, now: float) -> Out:
        return self.list_click.poll(now) + self.poll_station(now)

    def poll_station(self, now: float) -> Out:
        c = self.click
        if not c or now < c['deadline']:
            return []
        if c['phase'] == 'settle':
            sent = self.mouse.button(True)
            c.update(phase='down', deadline=now + UP_DELAY)
            return [({'event': 'station_click', 'phase': 'down', 'sent': sent, 'target': c['id'], 'hover': self.hover}, '')]
        if c['phase'] == 'down':
            sent = self.mouse.button(False)
            c.update(phase='up', deadline=now + RESULT_WAIT)
            return [({'event': 'station_click', 'phase': 'up', 'sent': sent}, '')]
        # Sin el acantonamiento pedido en la vista del regimiento: el clic no acantonó (o el juego
        # pidió confirmar la sustitución y la respuesta está pendiente).
        self.click = None
        origin = c['origin']
        where = t('still_stationed', origin) if origin else (t('still_not_stationed') if origin == '' else '')
        return [({'event': 'station_click_result', 'target': c['id'], 'stationed': False, 'origin': origin},
                 t('station_unconfirmed', c['name'], where))]
