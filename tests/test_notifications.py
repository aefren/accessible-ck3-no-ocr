"""0.3.10: anuncio de los avisos del juego (toasts y feed, AACNT1) y Registro de mensajes (tecla M, AACMS1)."""
from pathlib import Path
import re
import sys
import threading
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'companion'), str(ROOT / 'tests')]
from build_mod import GAME  # noqa: E402
import campaign_sheets  # noqa: E402
import event_accessibility  # noqa: E402
from gui_source import parse  # noqa: E402
import messages_sheet as ms  # noqa: E402
import notifications as nt  # noqa: E402
from protocol import Decoder, NotificationMessage  # noqa: E402
from sheet_harness import Obj, base_environment  # noqa: E402
import speech  # noqa: E402
import station_model  # noqa: E402
from test_speech import fake_prism  # noqa: E402
from test_gui_diagnostics import GuiEvaluator  # noqa: E402
from test_main_tab_sheets import BINDINGS, GUI, SESSION, environment, harness, with_toggle  # noqa: E402

LINK = '\x15ONCLICK:CHARACTER,123 '


def message(title: str, desc: str, date: str = '11 de octubre de 1066', count: int = 0) -> Obj:
    return Obj(GetTitle=title, GetDescription=desc, GetArrivalDate=Obj(GetString=date), GetConsolidationCount=count)


class Gui:
    """Productores de avisos generados, ejecutados con el evaluador de expresiones."""

    def __init__(self) -> None:
        self.e = GuiEvaluator()
        self.e.environment.update(base_environment())
        self.toast = parse(nt.toast_widgets(SESSION)).children[0]
        self.feed = parse(nt.feed_widgets(SESSION)).children[0]
        self.warm = parse(nt.warm_widget()).children[0]
        self.item = next(b for b in self.feed.descendants() if b.get('name') == 'aac_nt_feed_item')

    def state(self, block, suffix: str):
        return next(b for b in block.children if (b.get('name') or '').endswith(suffix))

    def run(self, block, **context) -> None:
        saved = dict(self.e.environment)
        self.e.environment.update(context)
        try:
            self.e.run(block)
        finally:
            self.e.environment.clear()
            self.e.environment.update(saved)

    def show_toast(self, item: Obj) -> None:
        self.run(self.state(self.toast, '_step'), PlayerMessageItem=item)

    def tick_feed(self, items: list[Obj]) -> None:
        for item in items:
            self.run(self.state(self.item, '_step'), PlayerMessageItem=item)

    def reset(self) -> None:
        self.run(self.state(self.warm, '_reset'))

    def warmed(self) -> None:
        self.run(self.state(self.warm, '_wait'))

    def take(self) -> NotificationMessage | None:
        """Lo que el emisor envía del buzón (y lo vacía), decodificado por la compañera."""
        wire = self.e.values.get(nt.OUTBOX, '')
        if not wire:
            return None
        self.e.values[nt.OUTBOX] = ''
        decoder = Decoder(SESSION, {}, notifications=True)
        items = decoder.feed(('Running console command: ' + wire).encode())
        assert decoder.errors == [], decoder.errors
        return items[0]


class ToastTests(unittest.TestCase):
    def test_a_toast_is_announced_once_with_title_and_description(self):
        g = Gui()
        toast = message('Grandeza de la corte aumentada', '• Tu corte real ahora tiene el nivel de grandeza de la corte 3')
        g.show_toast(toast)
        item = g.take()
        self.assertEqual(item.kind, 'toast')
        self.assertEqual(item.speech, 'Grandeza de la corte aumentada. • Tu corte real ahora tiene el nivel de grandeza de la corte 3.')
        # Sigue en pantalla 11 s: no se repite.
        g.show_toast(toast)
        self.assertIsNone(g.take())

    def test_a_toast_waits_for_a_free_outbox(self):
        g = Gui()
        g.e.values[nt.OUTBOX] = 'otro aviso'
        g.show_toast(message('Nuevo rasgo', 'Eres Valiente'))
        self.assertEqual(g.e.values[nt.OUTBOX], 'otro aviso')
        g.e.values[nt.OUTBOX] = ''
        g.show_toast(message('Nuevo rasgo', 'Eres Valiente'))
        self.assertEqual(g.take().title, 'Nuevo rasgo')

    def test_a_toast_leaving_the_screen_is_not_published(self):
        """Run 70cfe571: en la animación de salida el toast no tenía texto y se publicaba vacío."""
        g = Gui()
        g.show_toast(message('Grandeza de la corte aumentada', 'Nivel 3'))
        g.take()
        g.show_toast(message('', ''))
        self.assertIsNone(g.take())
        self.assertIn('ToastMessageHandler.HasMessage', g.toast.get('visible'))

    def test_consecutive_toasts_advance_the_sequence(self):
        g = Gui()
        g.show_toast(message('Primero', 'uno'))
        first = g.take()
        g.show_toast(message('Segundo', 'dos'))
        second = g.take()
        self.assertEqual((first.sequence, second.sequence), (1, 2))


class FeedTests(unittest.TestCase):
    def setUp(self):
        self.g = Gui()
        self.g.reset()
        self.old = message('Orden militar católica fundada', f'{LINK}Los Orden del Temple ha sido fundada en Soana', '10 de octubre de 1066')

    def test_dynamic_names_are_checked_at_the_start(self):
        self.assertEqual(self.g.e.values['aac_nt_dyn_ok'], 'yes')
        self.assertEqual(self.g.e.values['aac_nt_epoch'], 'e')

    def test_entries_present_while_warming_are_not_announced(self):
        g = self.g
        g.tick_feed([self.old])
        self.assertIsNone(g.take())
        g.warmed()
        g.tick_feed([self.old])
        self.assertIsNone(g.take())

    def test_a_new_entry_is_announced_once(self):
        g = self.g
        g.warmed()
        g.tick_feed([self.old])
        item = g.take()
        self.assertEqual(item.kind, 'feed')
        self.assertEqual(item.speech, 'Orden militar católica fundada. Los Orden del Temple ha sido fundada en Soana.')
        g.tick_feed([self.old])
        self.assertIsNone(g.take())

    def test_two_new_entries_take_turns_in_the_outbox(self):
        g = self.g
        g.warmed()
        other = message('Nuevo cortesano', 'Ha llegado a tu corte')
        g.tick_feed([self.old, other])
        self.assertEqual(g.take().title, 'Orden militar católica fundada')
        g.tick_feed([self.old, other])
        self.assertEqual(g.take().title, 'Nuevo cortesano')
        g.tick_feed([self.old, other])
        self.assertIsNone(g.take())

    def test_a_grouped_message_that_grows_is_announced_again(self):
        g = self.g
        g.warmed()
        g.tick_feed([message('Cortesanos', 'Se unen a tu corte', count=2)])
        g.take()
        g.tick_feed([message('Cortesanos', 'Se unen a tu corte', count=3)])
        self.assertEqual(g.take().title, 'Cortesanos')

    def test_after_reloading_the_same_message_is_announced_again(self):
        g = self.g
        g.warmed()
        g.tick_feed([self.old])
        g.take()
        # Recarga (o cierre del menú de pausa): nueva época y calentamiento con el feed vacío.
        g.reset()
        g.warmed()
        g.tick_feed([self.old])
        self.assertEqual(g.take().title, 'Orden militar católica fundada')

    def test_feed_is_silent_without_dynamic_names(self):
        visible = self.g.feed.get('visible')
        self.assertIn("HasValue('aac_nt_dyn_ok', 'yes')", visible)


class GenerationTests(unittest.TestCase):
    def test_producers_live_inside_their_native_roots(self):
        hud = nt.build(GAME, (GUI / 'hud.gui').read_text(encoding='utf-8-sig'), SESSION)
        tree = parse(hud)
        roots = {b.kind: b for b in tree.children if b.kind in ('notifications_toasts', 'notifications_message_feed')}
        names = lambda block: {b.get('name') for b in block.descendants()}
        self.assertIn('aac_nt_toast', names(roots['notifications_toasts']))
        self.assertIn('aac_nt_feed', names(roots['notifications_message_feed']))
        meta = next(b for b in tree.children if b.get('name') == 'meta_info')
        self.assertIn('aac_nt_warm', names(meta))

    def test_notifications_go_after_events_and_are_cleared_at_the_menu(self):
        kinds = [name for name, _ in event_accessibility.OUTBOXES]
        self.assertEqual(kinds[-3:], ['event', 'notification', 'window_probe'])
        frontend = event_accessibility.frontend((GUI / 'frontend_main.gui').read_text(encoding='utf-8-sig'))
        for name in nt.VARIABLES:
            self.assertIn(f"Clear('{name}')", frontend)
        # Las claves de las partidas anteriores siguen existiendo: la época no se reinicia.
        self.assertNotIn(f"Clear('{nt.EPOCH}')", frontend)


class CompanionTests(unittest.TestCase):
    def test_protocol_requires_the_contract_and_rejects_bad_kinds(self):
        wire = f'Running console command: help help AACNT1|{SESSION}|toast|n|AAC_TITLE|Título|AAC_TEXT|Texto|AAC_END| x'.encode()
        decoder = Decoder(SESSION, {})
        self.assertEqual(decoder.feed(wire), [])
        self.assertTrue(decoder.errors[0].startswith('AACNT1:'))
        decoder = Decoder(SESSION, {}, notifications=True)
        self.assertEqual(decoder.feed(wire.replace(b'|toast|', b'|popup|')), [])
        self.assertTrue(decoder.errors[0].startswith('AACNT1:'))

    def test_a_notification_without_description_says_the_title(self):
        wire = f'Running console command: help help AACNT1|{SESSION}|feed|nn|AAC_TITLE|Heredero cambiado|AAC_TEXT||AAC_END| x'.encode()
        item = Decoder(SESSION, {}, notifications=True).feed(wire)[0]
        self.assertEqual((item.speech, item.sequence), ('Heredero cambiado.', 2))

    def test_queued_announcements_follow_the_last_navigation(self):
        queued = speech.Queued
        self.assertEqual(speech.pending_outputs(['a', queued('aviso'), 'b', queued('otro')]), ['b', queued('otro')])
        self.assertEqual(speech.pending_outputs([queued('uno'), queued('dos')]), [queued('uno'), queued('dos')])

    def test_queued_announcement_does_not_interrupt(self):
        records, spoken, ready = [], threading.Event(), threading.Event()
        dll = fake_prism(b'NVDA')

        def report(record):
            records.append(record)
            if record['event'] == 'reader':
                ready.set()
            if record['event'] == 'prism_output':
                spoken.set()
        with patch('speech.ctypes.CDLL', return_value=dll):
            voice = speech.Speech(Path('C:/fake'), report)
            try:
                self.assertTrue(ready.wait(2))
                voice.say('Grandeza de la corte aumentada.', interrupt=False)
                self.assertTrue(spoken.wait(2))
            finally:
                voice.close()
        dll.prism_backend_speak.assert_called_once_with(1, b'Grandeza de la corte aumentada.', False)
        self.assertFalse(next(r for r in records if r['event'] == 'prism_output')['interrupt'])


class LogEntry(Obj):
    pass


class MessageFilter(Obj):
    """Fila de Configuración: nombre con su icono, aspecto (GetHoveredIndex es (0, posición)) y casilla de pausa."""

    def __init__(self, name, appearance, tooltip='', pause=False, options=('FEED', 'TOAST', 'POPUP', 'HIDDEN')):
        super().__init__(GetName=name, GetHoveredIndex=(0, appearance), GetTooltip=tooltip, HasAutoPause=pause,
                         GetValidOptions=[Obj(GetName=MessagesSheetTests.LOC['MESSAGE_SETTINGS_WINDOW_APPEARANCE_' + o]) for o in options])

    @property
    def ToggleAutoPause(self):
        self.HasAutoPause = not self.HasAutoPause


class ClickOnList:
    """El juego y la compañera durante un cambio de aspecto: puntero, lista invisible y clics, con el reloj de la compañera.

    La lista se coloca como en ck3.exe 1.21.2 (144133900, sesión aca15dcf) con las medidas de la GUI generada: dentro de la
    pantalla y, si pisa al control, encima de él. Pulsar en el control la abre o la cierra; solo elige quien suelta sobre ella.
    """
    CLIENT = 1920, 1080

    def __init__(self, h, *, foreground=True, scale=1.0, cover=None):
        self.h, self.foreground, self.scale = h, foreground, scale
        self.source = cover or ms.pick_cover()
        self.cover = parse(self.source).children[0]
        self.watch = parse(ms.pick_watcher(SESSION)).children[0]
        self.probe = station_model.StationProbe(SESSION, self, lambda: self.top)
        self.top, self.time, self.list_open, self.records, self.clicks, self.pointer = 'messages_sheet', 0.0, False, [], 0, (5, 7)
        self.on_list = True                                             # el juego encuentra el control bajo el puntero
        self.under = self.pressed = None

    # ratón de la compañera
    def window(self):
        return 99 if self.foreground else None

    def center(self, hwnd):
        return self.CLIENT[0] // 2, self.CLIENT[1] // 2

    def above(self, hwnd):
        return self.CLIENT[0] // 2, self.CLIENT[1] // 10

    def cursor(self):
        return self.pointer

    def move_cursor(self, x, y):
        self.pointer = (x, y)
        self.hover()
        return True

    def button(self, down):
        under = self.target()
        if down:
            self.pressed = under
            if under == 'control' or under != 'list' and self.list_open:    # pulsar en otra parte la cierra
                self.list_open = not self.list_open
        else:
            self.clicks += 1
            if under == 'list':
                self.choose()
            elif under == self.pressed == 'shield':
                self.h.execute(next(b for b in self.cover.children if b.get('name') == 'aac_ms_pick_shield'), 'onclick')
        self.hover()
        return True

    # geometría, en píxeles: (izquierda, arriba, ancho, alto)
    def measure(self, block, key):
        pair = [self.source[b.opening:b.closing] for b in block.children if b.kind == key] or ['0 0']
        return [float(n) * self.scale for n in re.findall(r'-?[\d.]+', pair[0])]

    def control(self):
        (width, height), block = self.measure(self.cover, 'size'), self.dropdown()
        dx, dy = self.measure(block, 'position')
        return (self.CLIENT[0] / 2 - width / 2 + dx, self.CLIENT[1] / 2 - height / 2 + dy, *self.measure(block, 'size'))

    def list(self):
        x, y, width, height = self.control()
        area = self.part('list')
        dx, dy = self.measure(area, 'position')
        wide, high = self.measure(self.part('item'), 'size')
        high = min(high * len(self.shown()), self.measure(area, 'maximumsize')[1])
        left = max(0, min(x + dx, self.CLIENT[0] - wide))
        top = max(0, min(y + dy, self.CLIENT[1] - high))
        apart = x + width < left or y + height - 1 < top or left + wide < x or top + high < y + 1
        return left, top if apart else max(0, y - high), wide, high

    def target(self):
        inside = lambda rect: 0 <= self.pointer[0] - rect[0] < rect[2] and 0 <= self.pointer[1] - rect[1] < rect[3]
        if not self.entry():
            return None
        if self.list_open and inside(self.list()):
            return 'list'
        if self.on_list and inside(self.control()):
            return 'control'
        width, height = self.measure(self.cover, 'size')
        return 'shield' if inside((self.CLIENT[0] / 2 - width / 2, self.CLIENT[1] / 2 - height / 2, width, height)) else None

    def hover(self):
        """El juego avisa al entrar y al salir, no al moverse dentro; la lista cuelga del control."""
        old, self.under = self.under, self.target()
        if old == self.under:
            return
        inside = [name in ('control', 'list') for name in (old, self.under)]
        for block, context in self.entry():
            if inside == [False, True]:
                self.h.execute(block, 'onmousehierarchyenter', **context)
            if inside == [True, False]:
                self.h.execute(block, 'onmousehierarchyleave', **context)
            part = {'control': 'active_item', 'list': 'item'}.get(self.under)
            if part and self.part(part).get('onmousehierarchyenter'):
                self.h.execute(self.part(part), 'onmousehierarchyenter', **context)

    # juego
    def entry(self):
        """La fila que la tapa enseña: una y solo una."""
        rows = [(b, c) for b, c in self.h.walk(self.cover, {}) if b.get('name') == 'aac_ms_pick_entry']
        self.h.test.assertLessEqual(len(rows), 1)
        return rows

    def dropdown(self):
        return next(b for b in self.entry()[0][0].children if b.kind == 'dropDown')

    def part(self, kind):
        return next(b for b in self.dropdown().children if b.kind == kind).children[0]

    def shown(self):
        """Posiciones de las opciones visibles: solo cabe la pedida."""
        context, option = self.entry()[0][1], self.part('item')
        shown = [n for n, o in enumerate(context['MessageFilterItem'].GetValidOptions)
                 if self.h.evaluate(option.get('visible'), **{**context, 'NotificationOption': o, 'PdxGuiWidget': Obj(GetIndexInDataModel=n)})]
        self.h.test.assertEqual(len(shown), 1)
        return shown

    def choose(self):
        self.entry()[0][1]['MessageFilterItem'].GetHoveredIndex = (0, self.shown()[0])
        self.list_open = False

    def pulse(self):
        """0,06 s de juego: la fila enfocada, la pedida y el vigilante; el emisor vacía el buzón y la compañera lo lee."""
        h = self.h
        self.time += 0.06
        for block, context in [(b, c) for b, c in h.live() if (b.get('name') or '').endswith('_appearance_start')]:
            h.step(block, context)
        for block, context in self.entry():
            h.step(block, context)
        if h.evaluate(self.watch.get('visible')):
            h.step(self.watch)
        wire = h.e.values.get('aac_sp_outbox')
        if wire:
            h.e.values['aac_sp_outbox'] = ''
            line = f'Running console command: {wire} xxx\n'.encode()
            self.records += self.probe.feed(line, self.time) + self.probe.feed(line, self.time)      # el emisor repite el último
        self.records += self.probe.poll(self.time)

    def run(self, pulses=80):
        """Hasta que no quede nada pendiente; devuelve lo que se oye."""
        heard = []
        for _ in range(pulses):
            self.pulse()
            if self.h.e.values.get('aac_ms_said'):
                heard.append(self.h.announce())
            if not self.h.e.values.get(ms.PICK) and not self.h.e.values.get(ms.ASK):
                break
        self.h.test.assertFalse(self.h.e.values.get(ms.PICK))
        self.h.test.assertEqual({text for _, text in self.records}, {''} if self.records else set())   # la compañera no habla
        return heard


class MessagesSheetTests(unittest.TestCase):
    M = 'MessageSettingsWindow'
    CONTEXTS = {f'{M}.GetMessageLogHistoryItems': 'MessageLogHistoryItem', f'{M}.GetMessageGroupItems': 'MessageGroupItem',
                'MessageGroupItem.GetFilterItems': 'MessageFilterItem', f'{M}.GetFilteredFilterItems': 'MessageFilterItem'}
    DATACONTEXTS = {'MessageLogHistoryItem.GetMessage': 'PlayerMessageItem'}
    # Textos ingleses del juego (1.21.2), con sus iconos.
    LOC = {'message_settings_tab_log': 'Message Log', 'message_settings_tab_settings': 'Settings',
           **{'MESSAGE_SETTINGS_WINDOW_' + key: value for key, value in {
               'NAME': 'Message Settings', 'COLUMN_FILTER_TYPE': 'Filter Group', 'COLUMN_APPEARANCE': 'Appearance',
               'COLUMN_AUTO_PAUSE': 'Pause', 'COLUMN_FILTER_TYPE_TT': 'Name of the message filter group',
               'COLUMN_APPEARANCE_TT': 'How to display messages of this filter group',
               'COLUMN_AUTO_PAUSE_TT': 'If game should pause when messages of this filter appear',
               'APPEARANCE_FEED': '\x16check_icon! Feed', 'APPEARANCE_TOAST': '\x16alert_icon! Toast',
               'APPEARANCE_POPUP': '\x16opinion_icon! Popup', 'APPEARANCE_HIDDEN': '\x16cross_icon! Never',
               'RESET': 'Reset to Default', 'RESET_TT': 'Click to reset current changes to Default Settings',
               'APPLY': 'Apply Changes', 'APPLY_TT': 'Click to close the Message Settings window and save current changes',
               'CUSTOM_MESSAGE_TITLE': 'Custom Message', 'CUSTOM_MESSAGE_TT': 'Click to write a custom message to yourself'}.items()}}

    def setUp(self):
        def entry(title, desc, date, tooltip=''):
            return LogEntry(GetMessage=Obj(GetTitle=title, GetDescription=desc, GetTooltip=tooltip,
                                           GetArrivalDate=Obj(GetStringShort=date)))
        # Run 70cfe571: el modelo va del más reciente al más antiguo; la fecha corta acaba en espacio duro.
        self.entries = [entry('Orden militar católica fundada', 'Los Orden del Temple ha sido fundada', '10 oct 1066 '),
                        entry('Grandeza de la corte aumentada', 'Tu corte real ahora tiene el nivel 3', '7 oct 1066 ',
                              'Tu corte real ahora tiene el nivel 3')]
        self.heir = MessageFilter('\x16heir_icon! New Heir', 1, 'Your heir changes')
        self.fame = MessageFilter('\x16prestige_level_5_icon! Level of Fame /\x16piety_icon_02!Devotion', 1)
        self.stress = MessageFilter('\x16stress_icon! Courtier Stress', 0, 'A Courtier gains or loses \x16stress_icon! Stress',
                                    options=('FEED', 'TOAST', 'POPUP'))     # siete mensajes no admiten «Never»
        self.born = MessageFilter('\x16child_icon! Child Born', 2, pause=True)
        self.grandchild = MessageFilter('\x16child_icon! Grandchild Born', 3)
        groups = [Obj(GetGroupTitle='Character \x15weak (3)\x15!', GetFilterItems=[self.heir, self.fame, self.stress]),
                  Obj(GetGroupTitle='Family \x15weak (2)\x15!', GetFilterItems=[self.born, self.grandchild])]
        self.log, self.written = [], ''
        test = self

        class Window(Obj):
            GetMessageLogHistoryItems = property(lambda _: test.entries)
            GetMessageGroupItems = property(lambda _: groups)
            GetTextFilter = property(lambda _: test.written)
            IsTextFilterEmpty = property(lambda _: not test.written)
            GetFilteredFilterItems = property(lambda _: [f for g in groups for f in g.GetFilterItems
                                                         if test.written and test.written.lower() in f.GetName.lower()])
            SaveAndClose = property(lambda _: test.log.append('aplicar'))
            ResetToDefault = property(lambda _: test.log.append('restablecer'))
        env = environment((), [])
        env['Localize'] = lambda key: self.LOC.get(key, key)
        env['GetY_CVector2i'] = lambda point: point[1]
        self.h = harness(self, ms, self.CONTEXTS, self.DATACONTEXTS, MessageSettingsWindow=Window(), **env)
        with_toggle(self.h)
        self.h.e.values.update(aac_ms_open='yes', log='true')

    def settings(self):
        h = self.h
        del h.e.values['log']
        h.e.values['settings'] = 'true'
        h.claim()
        return h

    def test_the_log_is_read_most_recent_first(self):
        h = self.h
        h.claim()
        self.assertEqual(h.e.values['aac_campaign_focus'], 'messages')
        self.assertEqual(h.speak(), 'Message Settings: Message Log. Orden militar católica fundada, 10 oct 1066. '
                                    'Los Orden del Temple ha sido fundada. 1 de 2.')
        self.assertEqual(h.speak('_down'), 'Grandeza de la corte aumentada, 7 oct 1066. Tu corte real ahora tiene el nivel 3.')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True), 'Tu corte real ahora tiene el nivel 3')
        # En el borde se queda y repite, como las demás hojas.
        self.assertEqual(h.speak('_down'), 'Grandeza de la corte aumentada, 7 oct 1066. Tu corte real ahora tiene el nivel 3.')
        self.assertEqual(h.speak('_up'), 'Orden militar católica fundada, 10 oct 1066. Los Orden del Temple ha sido fundada.')

    def test_empty_log(self):
        self.entries = []
        h = self.h
        h.claim()
        self.assertEqual(h.speak(), 'Message Settings: Message Log. Sin mensajes.')

    def test_the_settings_follow_the_order_of_the_screen(self):
        h = self.settings()
        self.assertEqual(h.speak(), 'Message Settings: Settings. Buscar por nombre. Intro: escribir.')
        self.assertEqual([h.speak('_down') for _ in range(11)], [
            'Filter Group, Appearance, Pause.', 'Character (3).', 'New Heir, Toast, Pause: no.',
            'Level of Fame / Devotion, Toast, Pause: no.', 'Courtier Stress, Feed, Pause: no.', 'Family (2).',
            'Child Born, Popup, Pause: sí.', 'Grandchild Born, Never, Pause: no.',
            'Custom Message. Su ventana todavía no se puede leer.', 'Reset to Default. Intro.', 'Apply Changes. Ctrl+Intro.'])
        # Ctrl+Arriba y Ctrl+Abajo van de grupo en grupo; Inicio y Fin, a los extremos.
        self.assertEqual(h.speak('_home'), 'Buscar por nombre. Intro: escribir.')
        self.assertEqual(h.speak('_ctrl_down', IsCtrlDown=True), 'Character (3).')
        self.assertEqual(h.speak('_ctrl_down', IsCtrlDown=True), 'Family (2).')
        self.assertEqual(h.speak('_ctrl_up', IsCtrlDown=True), 'Character (3).')
        self.assertEqual(h.speak('_end'), 'Apply Changes. Ctrl+Intro.')

    def test_the_columns_explain_themselves(self):
        h = self.settings()
        h.speak('_down')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True),
                         'Filter Group: Name of the message filter group. Appearance: How to display messages of this filter group. '
                         'Pause: If game should pause when messages of this filter appear')

    def test_groups_fold_and_messages_show_their_tooltip(self):
        h = self.settings()
        h.speak('_ctrl_down', IsCtrlDown=True)
        self.assertEqual(h.speak('confirm'), 'Plegado.')
        self.assertEqual(h.speak('_down'), 'Family (2).')
        self.assertEqual(h.speak('_up'), 'Character (3).')
        self.assertEqual(h.speak('confirm'), 'Desplegado.')
        for _ in range(3):
            h.speak('_down')
        # El tooltip de la imagen; los iconos que solo adornan el nombre no se dicen.
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True), 'A Courtier gains or loses Stress')

    def test_enter_toggles_the_pause_and_rereads_the_row(self):
        h = self.settings()
        h.speak('_ctrl_down', IsCtrlDown=True)
        h.speak('_down')
        self.assertEqual(h.speak('confirm'), 'New Heir, Toast, Pause: sí.')
        self.assertTrue(self.heir.HasAutoPause)
        self.assertEqual(h.speak('confirm'), 'New Heir, Toast, Pause: no.')
        self.assertEqual(self.log, [])

    def heir_row(self):
        h = self.settings()
        h.speak('_ctrl_down', IsCtrlDown=True)
        h.speak('_down')
        return h

    def test_left_and_right_change_the_appearance(self):
        h = self.heir_row()
        game = ClickOnList(h)
        h.press('_right')
        self.assertEqual(game.run(), ['Appearance: Popup.'])
        self.assertEqual(self.heir.GetHoveredIndex, (0, 2))
        self.assertEqual(game.clicks, 2)
        self.assertEqual(game.pointer, (5, 7))                              # el cursor vuelve a su sitio
        h.press('_left')
        self.assertEqual(game.run(), ['Appearance: Toast.'])
        self.assertEqual([f.GetHoveredIndex for f in (self.fame, self.stress, self.born)], [(0, 1), (0, 0), (0, 2)])
        self.assertEqual(h.speak('_alt_v', IsAltDown=True), 'New Heir, Toast, Pause: no.')
        self.assertEqual(self.log, [])                                      # cambiar no aplica

    def test_the_option_is_under_the_second_click_at_any_scale(self):
        for scale in (0.7, 1.0, 1.5, 2.0):
            with self.subTest(scale):
                self.setUp()
                h = self.heir_row()
                game = ClickOnList(h, scale=scale)
                for key, heard, at in (('_right', 'Popup', '2'), ('_left', 'Toast', '1')):
                    h.press(key)
                    self.assertEqual(game.run(), [f'Appearance: {heard}.'])
                    self.assertEqual([r['fields'] for r, _ in game.records if r.get('kind') == 'done'][-1][1:], ['ok', at, at, '', 'option'])

    def test_a_list_on_top_of_its_control_is_moved_away(self):
        """Sesión aca15dcf: con la lista de 0.27.2, en el sitio del control, el juego la subía y el segundo clic la cerraba."""
        h = self.heir_row()
        cover = ms.pick_cover().replace('{ 400 200 }', '{ 400 400 }').replace('position = { 0 200 }', 'position = { 0 0 }')
        game = ClickOnList(h, cover=cover)
        h.press('_right')
        self.assertEqual(game.run(), ['Appearance: Toast. No se ha podido cambiar.'])
        self.assertEqual([r['fields'] for r, _ in game.records if r.get('kind') == 'done'], [['groups/0/0', 'late', '1', '2', 'yes', '']])
        self.assertEqual((game.clicks, game.list_open, self.heir.GetHoveredIndex), (2, False, (0, 1)))

    def test_the_index_is_read_outside_the_lists(self):
        """El arnés pone el índice a mano: en el juego, un widget con datamodel propio no da el de su fila (NestedRows)."""
        readers = [b for b in parse(ms.pick_cover()).descendants() if 'GetIndexInDataModel' in (b.get('visible') or '')]
        self.assertEqual([b.get('name') for b in readers], ['aac_ms_pick_group', 'aac_ms_pick_entry', None, 'aac_ms_pick_entry', None])
        self.assertEqual([b.get('datamodel') for b in readers], [None] * 5)

    def test_a_pointer_already_at_the_center_works_every_time(self):
        h = self.heir_row()
        game = ClickOnList(h)
        game.pointer = (950, 530)
        for heard in ('Appearance: Popup.', 'Appearance: Never.'):
            h.press('_right')
            self.assertEqual(game.run(), [heard])
        self.assertEqual(game.pointer, (950, 530))

    def test_the_search_and_reset_wait_for_the_change(self):
        """Otra búsqueda cambiaría la lista con la fila ya elegida, y el clic caería en otro mensaje."""
        h = self.heir_row()
        game = ClickOnList(h)
        h.press('_right')
        game.pulse()
        for row in ('search', 'reset'):
            h.e.values['aac_ms_cursor'] = row
            h.press('confirm')
            self.assertEqual(h.announce(), 'El aspecto todavía está cambiando.')
        self.assertEqual((self.log, h.e.values.get(ms.EDIT, '')), ([], ''))
        game.run()

    def test_no_click_at_the_ends_of_the_list(self):
        h = self.heir_row()
        game = ClickOnList(h)
        for _ in range(2):
            h.speak('_down')
        h.press('_left')
        self.assertEqual(game.run(), ['Sin más opciones.'])
        for heard in ('Appearance: Toast.', 'Appearance: Popup.', 'Sin más opciones.'):     # este mensaje no tiene «Never»
            h.press('_right')
            self.assertEqual(game.run(), [heard])
        self.assertEqual((self.stress.GetHoveredIndex, game.clicks), ((0, 2), 4))

    def test_a_second_press_waits_for_the_first(self):
        h = self.heir_row()
        game = ClickOnList(h)
        h.press('_right')
        for _ in range(4):
            game.pulse()
        h.press('_right')
        self.assertEqual(game.run(160), ['Appearance: Popup.', 'Appearance: Never.'])
        self.assertEqual(self.heir.GetHoveredIndex, (0, 3))

    def test_moving_away_reads_the_whole_row_and_forgets_the_request(self):
        h = self.heir_row()
        game = ClickOnList(h)
        h.press('_right')
        for _ in range(4):
            game.pulse()
        h.press('_right')
        self.assertEqual(h.speak('_down'), 'Level of Fame / Devotion, Toast, Pause: no.')
        h.step(self.widget('aac_ms_edit_watch'))
        self.assertEqual(game.run(), ['New Heir, Popup, Pause: no.'])
        self.assertEqual((self.heir.GetHoveredIndex, self.fame.GetHoveredIndex), ((0, 2), (0, 1)))

    def test_without_the_list_under_the_pointer_there_is_no_click(self):
        for setup in ({'on_list': False}, {'foreground': False}, {'top': 'event'}):
            with self.subTest(setup):
                self.setUp()
                h = self.heir_row()
                game = ClickOnList(h)
                vars(game).update(setup)
                h.press('_right')
                self.assertEqual(game.run(), ['Appearance: Toast. No se ha podido cambiar.'])
                self.assertEqual((game.clicks, self.heir.GetHoveredIndex, game.pointer), (0, (0, 1), (5, 7)))

    def test_a_window_that_opens_on_top_stops_the_second_click(self):
        h = self.heir_row()
        game = ClickOnList(h)
        h.press('_right')
        while not game.clicks:
            game.pulse()
        game.top = 'event'
        self.assertEqual(game.run(), ['Appearance: Toast. No se ha podido cambiar.'])
        self.assertEqual((game.clicks, game.pointer), (1, (5, 7)))
        # La lista se quedó abierta: el primer intento siguiente la cierra y lo dice; el segundo ya cambia.
        game.top = 'messages_sheet'
        for heard in ('Appearance: Toast. No se ha podido cambiar.', 'Appearance: Popup.'):
            h.press('_right')
            self.assertEqual(game.run(), [heard])

    def test_nothing_closes_the_window_while_it_changes(self):
        h = self.heir_row()
        game = ClickOnList(h)
        h.press('_right')
        game.pulse()
        h.press('_ctrl_return', IsCtrlDown=True)
        self.assertEqual(self.log, [])
        self.assertEqual(h.announce(), 'El aspecto todavía está cambiando.')
        for key in ('zoom_in', 'new_custom_message'):
            with self.assertRaises(AssertionError):
                h.press(key)
        gate = campaign_sheets.messages_key_gate()
        self.assertTrue(h.evaluate(gate))                                    # la M espera
        self.assertTrue(h.evaluate(self.widget('aac_ms_end').get('enabled')))    # y Escape no llega al menú de pausa
        game.run()
        self.assertFalse(h.evaluate(gate))
        h.e.values.update({ms.PICK: 'aimed', 'aac_ms_open': ''})
        self.assertFalse(h.evaluate(gate))                                   # con la ventana cerrada, la M siempre abre

    def test_control_enter_applies_from_any_row_and_reset_waits_for_it(self):
        h = self.settings()
        h.speak('_ctrl_down', IsCtrlDown=True)
        h.press('_ctrl_return', IsCtrlDown=True)
        self.assertEqual(self.log, ['aplicar'])
        self.assertEqual(h.announce(), 'Configuración guardada.')
        h.speak('_end')
        h.speak('_up')
        h.press('confirm')
        self.assertEqual(self.log, ['aplicar', 'restablecer'])
        self.assertEqual(h.announce(), 'Valores predeterminados. Falta aplicar los cambios.')

    def test_control_enter_in_the_log_says_where_changes_are_applied(self):
        h = self.h
        h.claim()
        h.press('_ctrl_return', IsCtrlDown=True)
        self.assertEqual(self.log, [])
        self.assertEqual(h.announce(), 'Los cambios se aplican en la primera pestaña: Ctrl+1.')

    def test_the_unread_custom_message_window_is_not_opened(self):
        h = self.settings()
        h.press('new_custom_message')
        self.assertEqual(h.announce(), 'Custom Message. Su ventana todavía no se puede leer.')
        h.speak('_end')
        h.speak('_up')
        h.speak('_up')
        h.press('confirm')
        self.assertEqual(h.announce(), 'Su ventana todavía no se puede leer.')

    def widget(self, name):
        return next(b for b in parse(ms.watcher()).children if b.get('name') == name)

    def finish(self, h):
        """Intro del campo, el fin de la escritura y los dos pulsos que esperan a la búsqueda."""
        h.e.values[ms.FIN] = 'end'
        h.step(self.widget('aac_ms_edit_watch'))
        self.assertEqual((h.e.values[ms.EDIT], h.e.values[ms.FIN], h.e.values[ms.WAIT]), ('', '', 'wait'))
        h.step(self.widget('aac_ms_tell'))
        h.step(self.widget('aac_ms_tell'))
        return h.announce()

    def test_the_search_replaces_the_groups_with_a_flat_list(self):
        h = self.settings()
        h.speak()
        self.assertEqual(h.speak('confirm'), 'Escribe el nombre del mensaje. Intro o Escape terminan.')
        for key in ('_down', '_end', 'zoom_in', 'new_custom_message'):       # mientras se escribe, las teclas son del campo
            with self.assertRaises(AssertionError):
                h.press(key)
        self.written = 'born'
        self.assertEqual(self.finish(h), '2 mensajes. Abajo: recorrerlos.')
        self.assertEqual(h.speak('_alt_v', IsAltDown=True), 'Buscar por nombre: born. Intro: cambiarlo.')
        self.assertEqual([h.speak('_down') for _ in range(4)], [
            'Filter Group, Appearance, Pause.', 'Child Born, Popup, Pause: sí.', 'Grandchild Born, Never, Pause: no.',
            'Custom Message. Su ventana todavía no se puede leer.'])
        h.speak('_up')
        self.assertEqual(h.speak('confirm'), 'Grandchild Born, Never, Pause: sí.')
        h.press('_left')
        self.assertEqual(ClickOnList(h).run(), ['Appearance: Popup.'])
        self.assertEqual((self.grandchild.GetHoveredIndex, self.born.GetHoveredIndex), ((0, 2), (0, 2)))

    def test_changing_or_emptying_the_search(self):
        h = self.settings()
        self.written = 'zzz'
        h.speak()
        self.assertEqual(h.speak('confirm'), 'Escribe el nombre del mensaje. Ahora pone: zzz. Mantén Retroceso para borrarlo. '
                                             'Intro o Escape terminan.')
        self.assertEqual(self.finish(h), 'Ningún mensaje coincide.')
        self.assertEqual([h.speak('_down') for _ in range(2)], ['Filter Group, Appearance, Pause.', 'Ningún mensaje coincide.'])
        h.speak('_home')
        h.speak('confirm')
        self.written = ''
        self.assertEqual(self.finish(h), 'Búsqueda vacía: se ven todos los grupos.')
        h.speak('_down')
        self.assertEqual(h.speak('_down'), 'Character (3).')

    def test_changing_tab_while_typing_ends_it_without_a_count(self):
        h = self.settings()
        h.speak('confirm')
        del h.e.values['settings']
        h.e.values['log'] = 'true'
        h.step(self.widget('aac_ms_edit_watch'))
        self.assertEqual(h.e.values[ms.EDIT], '')
        for _ in range(2):
            h.step(self.widget('aac_ms_tell'))
        self.assertFalse(h.e.values.get('aac_ms_said'))
        h.settle()
        self.assertEqual(h.speak(), 'Pestaña Message Log. Orden militar católica fundada, 10 oct 1066. '
                                    'Los Orden del Temple ha sido fundada. 1 de 2.')

    def test_the_typing_row_is_recognised_in_both_languages(self):
        from gui_text import PHRASES
        import main
        import voice_text
        self.assertIn('messages_sheet', main.TYPING_WINDOWS)
        prompt = 'Escribe el nombre del mensaje. '
        for language, text in (('spanish', prompt), ('english', PHRASES[prompt])):
            self.assertRegex(text, '^' + voice_text.MODULES[language].RULES['typing_row'])

    def test_the_native_window_gives_way(self):
        """El campo, el cierre, Aplicar cambios y el mensaje personalizado, en la ventana generada."""
        _, windows = ms.build(GAME, (GUI / 'hud.gui').read_text(encoding='utf-8-sig'), SESSION, BINDINGS)
        root = next(b for b in parse(windows['gui/window_message_settings.gui']).children if b.get('name') == ms.ROOT)
        native = [b for b in root.descendants() if not (b.get('name') or '').startswith('aac_')]

        def control(click):
            return next(b for b in native if any(p.key == 'onclick' and p.value == click for p in b.properties))
        self.assertEqual(control('[MessageSettingsWindow.CloseWithConfirmation]').get('enabled'), f'[Not(Or({ms.BUSY}, {campaign_sheets.LINK_VIEWING}))]')
        for click in ms.CEDED:
            self.assertIn("'messages'", control(click).get('enabled'))
        self.assertIsNone(control('[MessageSettingsWindow.ResetToDefault]').get('enabled'))
        field = next(b for b in native if b.kind == 'editbox_search_field')
        self.assertEqual(field.get('visible'), f'[{ms.EDITING}]')
        created = next(b for b in root.children if b.kind == 'state' and b.get('name') == 'on_create')
        cleared = [p.value for p in created.properties if 'aac_ms_fold_' in p.value]
        self.assertEqual(len(cleared), ms.FOLDS)
        self.assertGreater(ms.FOLDS, len([b for path in (GAME / 'game/common/message_group_types').glob('*.txt')
                                          for b in parse(path.read_text(encoding='utf-8-sig')).children]))

    def test_generated_window_beats_and_marks_its_lifecycle(self):
        new_hud, windows = ms.build(GAME, (GUI / 'hud.gui').read_text(encoding='utf-8-sig'), SESSION, BINDINGS)
        self.assertIn('name = aac_ms_watch', new_hud)
        root = next(b for b in parse(windows['gui/window_message_settings.gui']).children if b.get('name') == ms.ROOT)
        self.assertTrue(any(b.get('name') == 'aac_ms_beat' for b in root.descendants()))
        shows = [b for b in root.children if b.kind == 'state' and b.get('name') in ('_show', '_hide')]
        self.assertTrue(all(any("'aac_ms_open'" in p.value for p in s.properties) for s in shows))

    def test_registered_as_the_last_dialog(self):
        spec = ms.SPEC
        # 0.4: el menú de vecinos (sin ventana del juego) va detrás: los mensajes ganan si se abren encima.
        # 0.4.1: declarar guerra y Ver guerra, después (los mensajes también ganan sobre ellas).
        # 0.4.2: llamar a la guerra e intervenir, entre las dos. 0.4.3: el estilo de vida y el enfoque de
        # educación, tras los mensajes.
        # 0.6.9: la lección del tutorial es la última (las demás ganan si se abren encima).
        # 0.7.13: el resumen de batalla vuelve al registro tras Ver guerra.
        # 0.21.0: el detalle de un artefacto, el inventario y el linaje, entre los dos.
        self.assertEqual(campaign_sheets.layer('dialog')[-12:-1], (spec, *(campaign_sheets.spec(f) for f in
                                                                       ('lifestyle', 'education_focus', 'neighbors',
                                                                        'declare_war', 'war_choice', 'war_overview', 'artifact_details',
                                                                        'inventory', 'lineage', 'battle_summary'))))
        entry = campaign_sheets.manifest_entry(spec, ms.contract())
        self.assertEqual(entry['protocol'], 'AACMS1')
        for name in ms.VARIABLES:
            self.assertIn(name, campaign_sheets.variables())


if __name__ == '__main__':
    unittest.main()
