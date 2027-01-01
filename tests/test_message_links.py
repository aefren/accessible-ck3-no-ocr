"""Enlaces de un mensaje del registro (0.30.0): recorrerlos con Izquierda y Derecha, abrirlos con Intro y volver al mensaje."""
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'companion'), str(ROOT / 'tests')]
import campaign_sheets  # noqa: E402
import character_sheet  # noqa: E402
import character_sheet_model as model  # noqa: E402
import county_sheet  # noqa: E402
from gui_source import parse  # noqa: E402
import message_links as links  # noqa: E402
import messages_sheet as ms  # noqa: E402
from sheet_harness import Obj, number  # noqa: E402
from test_main_tab_sheets import BINDINGS, GUI, GAME, SESSION, environment, harness  # noqa: E402
import voice_text  # noqa: E402

OFF = '\x15!'


def link(kind: str, ident, label: str, opened: int = 2) -> str:
    """Un enlace como los del registro real: ONCLICK, TOOLTIP, formato y nombre; cada código se cierra."""
    return f'\x15ONCLICK:{kind},{ident} \x15TOOLTIP:{kind},{ident} ' + '\x15L \x15high '[:3 if opened == 1 else None] + label + OFF * (2 + opened)


def trim_front(text: str, chars: str) -> str:
    """ck3.exe 1.21.2, 0x1443AE2E0: quita del principio los bytes que estén en el conjunto."""
    raw, members = text.encode('utf-8', 'surrogateescape'), set(chars.encode('utf-8', 'surrogateescape'))
    at = next((n for n, byte in enumerate(raw) if byte not in members), len(raw))
    return raw[at:].decode('utf-8', 'surrogateescape')


def wrap(value: int) -> int:
    return (value + 2**31) % 2**32 - 2**31


LOC = {links.MARK_KEY: '\x15L \x15!',
       links.PLAIN_KEY: links.TEXTS[links.PLAIN_KEY].replace('\\n', '\n').replace('\\t', '\t').replace('\\"', '"').replace('@', '\x16'),
       'message_settings_tab_log': 'Message Log', 'MESSAGE_SETTINGS_WINDOW_NAME': 'Message Settings'}
NOBODY = Obj(IsValid=False)


def entry(title: str, description: str, **icons) -> Obj:
    slots = {f'Get{side}{what}': NOBODY for side in ('Left', 'Right') for what in ('Character', 'Dynasty', 'House', 'Title')}
    message = Obj(GetTitle=title, GetDescription=description, GetTooltip='', GetArrivalDate=Obj(GetStringShort='1 Jan 1067'),
                  **{**slots, **{f'Get{slot}': value for slot, value in icons.items()}})
    return Obj(GetMessage=message)


def person(ident: int, name: str) -> Obj:
    return Obj(IsValid=True, GetID=ident, GetUINameNoTooltip=name, GetNameNoTooltip=name)


class MessageLinksTests(unittest.TestCase):
    CONTEXTS = {'MessageSettingsWindow.GetMessageLogHistoryItems': 'MessageLogHistoryItem'}
    DATACONTEXTS = {'MessageLogHistoryItem.GetMessage': 'PlayerMessageItem',
                    **{f'PlayerMessageItem.Get{side}{what}': context for side in ('Left', 'Right') for what, context in (
                        ('Character', 'Character'), ('Dynasty', 'Dynasty'), ('House', 'DynastyHouse'), ('Title', 'Title'))}}

    def start(self, *entries):
        self.opened = []
        called = lambda kind: lambda *args: self.opened.append((kind, *args))
        window = Obj(GetMessageLogHistoryItems=list(entries), IsTextFilterEmpty=True, GetTextFilter='', GetMessageGroupItems=[],
                     GetFilteredFilterItems=[])
        self.h = harness(self, ms, self.CONTEXTS, self.DATACONTEXTS, MessageSettingsWindow=window, **{
            **environment((), []), 'Localize': lambda key: LOC.get(key, key), 'TrimFrontChars': trim_front,
            'IntToUnsigned': lambda value: ('uint32', number(value) % 2**32), 'UIntToString': lambda v: str(v[1] if isinstance(v, tuple) else v),
            'Select_int32': lambda c, a, b: number(a if c else b), 'Add_int32': lambda a, b: wrap(number(a) + number(b)),
            'Multiply_int32': lambda a, b: wrap(number(a) * number(b)), 'DefaultOnCharacterClick': called('character'),
            'DefaultOnCoatOfArmsClick': called('title'), 'DefaultOnHouseCoatOfArmsClick': called('house'),
            'DefaultOnDynastyCoatOfArmsClick': called('dynasty'), 'OpenGameViewData': called('view')})
        self.h.e.values.update(aac_ms_open='yes', log='true')
        self.engine = parse(links.engine(ms.SHEET)).children
        self.h.claim()
        self.h.speak()
        return self.h

    def pulse(self):
        """Un pulso de los ciclos de la fila y del análisis, en el orden de la ventana."""
        h = self.h
        for block, context in [pair for pair in h.live() if (pair[0].get('name') or '').startswith(links.P) and pair[0].kind == 'widget'
                               and any(c.kind == 'state' for c in pair[0].children)]:
            if h.evaluate(block.get('visible'), **context):
                h.step(block, context)
        for block in self.engine:
            if block.kind == 'widget' and h.evaluate(block.get('visible')):
                h.step(block)

    def say(self, limit: int = 60) -> str:
        for self.pulses in range(1, limit):
            self.pulse()
            if self.h.e.values.get('aac_ms_said'):
                return self.h.announce()
            if not self.h.e.values.get(links.PH) and not self.h.e.values.get(links.ASK):
                self.h.settle()
                return self.h.speak()
        self.fail('La búsqueda no termina.')

    def key(self, shortcut: str) -> str:
        self.h.press(shortcut)
        return self.say()

    def enter(self):
        """Intro: el único botón habilitado del análisis."""
        enabled = [b for b in self.engine if b.kind == 'button' and self.h.evaluate(b.get('enabled'))]
        self.assertEqual(len(enabled), 1, [b.get('name') for b in enabled])
        before = len(self.opened)
        self.h.execute(enabled[0], 'onclick')
        return self.opened[-1] if len(self.opened) > before else self.h.announce()

    def test_right_and_left_go_through_the_links_of_the_text(self):
        h = self.start(entry('Raid', f'{link("CHARACTER", 62135, "Earl Fiachnae")} has raided {link("TITLE", 606, "Dubhlinn", 1)} in '
                                     f'\x15TOOLTIP:GAME_CONCEPT,county \x15L County{OFF}{OFF} near {link("PROVINCE", 8745, "Mayo")}.'),
                       entry('Nothing', 'to open'))
        self.assertEqual(self.key('_right'), 'Earl Fiachnae.')
        self.assertEqual(self.enter(), ('character', ('uint32', 62135)))
        self.assertEqual(self.key('_right'), 'Dubhlinn, título.')
        self.assertEqual(self.enter(), ('title', ('uint32', 606)))
        self.assertEqual(self.key('_right'), 'Mayo, posesión en el mapa.')      # «County» solo tiene explicación: no es un enlace
        self.assertEqual(self.enter(), ('view', 'holding_view', 8745))
        self.assertEqual(self.key('_right'), 'Sin más enlaces.')
        self.assertEqual(self.key('_left'), 'Dubhlinn, título.')
        self.assertEqual(self.enter(), ('title', ('uint32', 606)))
        self.assertEqual(self.key('_left'), 'Earl Fiachnae.')
        self.assertEqual(self.key('_left'), 'Raid, 1 Jan 1067. Earl Fiachnae has raided Dubhlinn in County near Mayo.')
        self.assertEqual(h.e.values['aac_ms_cursor'], 'messages/0')

    def test_the_first_link_is_quick(self):
        self.start(entry('Raid', f'{link("CHARACTER", 62135, "Earl Fiachnae")} has raided {link("TITLE", 606, "Dubhlinn")}'))
        self.key('_right')
        self.assertLessEqual(self.pulses, 6)                                    # unos 0,4 s
        self.key('_right')
        self.assertLessEqual(self.pulses, 3)

    def test_up_and_down_change_message_and_forget_the_link(self):
        h = self.start(entry('One', link('CHARACTER', 11, 'Ana')), entry('Two', link('CHARACTER', 22, 'Bea')), entry('Three', 'plain'))
        self.assertEqual(self.key('_right'), 'Ana.')
        self.assertEqual(h.speak('_down'), 'Two, 1 Jan 1067. Bea.')
        self.assertEqual(self.key('_right'), 'Bea.')
        self.assertEqual(self.enter(), ('character', ('uint32', 22)))
        self.assertEqual(h.speak('_up'), 'One, 1 Jan 1067. Ana.')
        h.speak('_down')
        h.press('_right')                                                       # cambiar de mensaje a media búsqueda la olvida
        self.pulse()
        self.assertEqual(h.speak('_down'), 'Three, 1 Jan 1067. plain.')
        for _ in range(10):
            self.pulse()
        self.assertEqual((h.e.values['aac_ms_cursor'], h.e.values[links.PH], h.speak()), ('messages/2', '', None))

    def test_numbers_with_repeated_digits_and_the_largest_ones(self):
        for ident in (0, 7, 10, 100, 1000000, 1112233, 16823117, 2147483647, 2147483648, 4294967295, 3333333333):
            with self.subTest(ident):
                self.start(entry('', link('CHARACTER', ident, 'Ana')))
                self.assertEqual(self.key('_right'), 'Ana.')
                self.assertEqual(self.enter(), ('character', ('uint32', ident)))

    def test_a_message_without_links_and_one_that_cannot_open_yet(self):
        h = self.start(entry('Plain', 'nothing here'), entry('Faith', link('FAITH', 12, 'Catholicism')))
        self.assertEqual(self.key('_right'), 'Este mensaje no tiene enlaces.')
        self.assertEqual(h.e.values['aac_ms_cursor'], 'messages/0')
        h.speak('_down')
        self.assertEqual(self.key('_right'), 'Catholicism, fe.')
        self.assertEqual(self.enter(), 'Este enlace todavía no se puede abrir.')
        self.assertEqual(self.opened, [])

    def test_the_portraits_follow_and_are_not_repeated(self):
        self.start(entry('War Declared', 'Declared war on Earl Báetán', LeftCharacter=person(33, 'Queen Aoife'),
                         RightCharacter=person(333, 'Earl Báetán'), RightTitle=person(606, 'Ulster')))
        self.assertEqual([self.key('_right') for _ in range(4)],
                         ['Retrato: Queen Aoife.', 'Retrato: Earl Báetán.', 'Escudo: Ulster.', 'Sin más enlaces.'])
        self.assertEqual(self.enter(), ('title', ('uint32', 606)))
        self.assertEqual(self.key('_left'), 'Retrato: Earl Báetán.')
        self.assertEqual(self.enter(), ('character', ('uint32', 333)))
        self.start(entry('Raid', f'{link("CHARACTER", 333, "Ana")} and {link("CHARACTER", 3333, "Bea")}', LeftCharacter=person(333, 'Ana'),
                         RightCharacter=person(33, 'Eva'), LeftHouse=person(5, 'Uí Néill'), RightHouse=person(5, 'Uí Néill')))
        self.assertEqual([self.key('_right') for _ in range(5)], ['Ana.', 'Bea.', 'Escudo: Uí Néill.', 'Retrato: Eva.', 'Sin más enlaces.'])

    def test_any_alphabet_icons_and_quotes_between_links(self):
        text = (f'Ñandú “ł” Žižka Καλή Анна العربية \x16stress_icon! +5\xa0% "the Old" ‘x’ 漢字 かな 한국 😀 {{a|b}}\n\n'
                f'{link("CULTURE", 262, "Ḥijāzi’s")}{link("DYNASTY", 9, "Þórr")}')
        self.start(entry('«Título»', text))
        self.assertEqual(self.key('_right'), 'Ḥijāzi’s, cultura.')
        self.assertEqual(self.enter(), ('view', 'culture_window', ('uint32', 262)))
        self.assertEqual(self.key('_right'), 'Þórr, dinastía.')

    def test_an_unknown_character_is_said_not_hidden(self):
        self.start(entry('Odd', f'{link("CHARACTER", 1, "Ana")} #x {link("CHARACTER", 2, "Bea")}'))
        self.assertEqual(self.key('_right'), 'Ana.')
        self.assertEqual(self.key('_right'), 'No se pueden leer los demás enlaces de este mensaje.')
        self.assertEqual(self.enter(), ('character', ('uint32', 1)))

    def test_a_second_press_waits_for_the_first(self):
        h = self.start(entry('', ' '.join(link('CHARACTER', n, f'N{n}') for n in (1, 2, 3))))
        h.press('_right')
        self.pulse()
        h.press('_right')
        self.assertEqual(self.say(), 'N2.')
        self.assertEqual(self.enter(), ('character', ('uint32', 2)))

    def test_enter_waits_for_the_search_and_ignores_modifiers(self):
        h = self.start(entry('', f'{link("CHARACTER", 1, "Ana")} {link("CHARACTER", 2, "Bea")}'))
        self.key('_right')
        enabled = lambda **keys: [b.get('name') for b in self.engine if b.kind == 'button' and h.evaluate(b.get('enabled'), **keys)]
        self.assertEqual(enabled(), ['aac_ms_ln_open_character'])
        self.assertEqual(enabled(IsShiftDown=True), [])
        h.press('_right')
        h.step(next(b for b in self.engine if b.get('name') == 'aac_ms_ln_orders'))
        self.assertTrue(h.e.values[links.PH])
        self.assertEqual(enabled(), [])

    # --- el foco mientras la ventana abierta tapa la de mensajes ---
    def world(self, *entries):
        """La hoja de mensajes con el HUD real de F1 y de la vista de condado."""
        h = self.start(*entries)
        self.others = [b for sheet in (character_sheet.SHEET, county_sheet.SHEET) for b in parse(sheet.hud_widgets(SESSION)).children]
        self.viewer = next(b for b in self.engine if b.get('name') == 'aac_ms_ln_viewer')
        return h

    def beat(self, pulses: int = 4) -> str:
        h = self.h
        for _ in range(pulses):
            if h.evaluate(self.viewer.get('visible')):
                h.step(self.viewer)
            for name in ('aac_cs_alive', 'aac_co_alive'):                       # sus ventanas laten
                h.e.values[name] = 'yes'
            for block in self.others:
                if (block.get('name') or '').endswith('_release') and h.evaluate(block.get('visible')):
                    h.step(block)
            h.hud_pulse()
            h.settle()
        return h.e.values['aac_campaign_focus']

    def show(self, view: str, shown: bool) -> None:
        """Abre o cierra F1 o el condado en la variable de su apertura."""
        raw = campaign_sheets.spec(view).raw
        self.h.e.values[re.fullmatch(r"GetVariableSystem\.HasValue\('(\w+)', 'yes'\)", raw).group(1)] = 'yes' if shown else ''

    def test_the_opened_window_gets_the_focus_and_returns_it_to_the_same_link(self):
        h = self.world(entry('Other', 'plain'), entry('Raid', f'{link("CHARACTER", 62135, "Ana")} {link("PROVINCE", 28, "Mayo")}'))
        h.speak('_down')
        for view, heard in (('character', 'Ana.'), ('county', 'Mayo, posesión en el mapa.')):
            with self.subTest(view):
                self.assertEqual(self.key('_right'), heard)
                self.enter()
                self.assertEqual(self.beat(1), 'messages')                      # todavía no se ha abierto
                self.show(view, True)
                self.assertEqual(self.beat(), view)
                self.assertTrue(h.evaluate(campaign_sheets.LINK_VIEWING))       # Escape es de ella
                self.show(view, False)
                self.assertEqual(self.beat(), 'messages')
                self.assertEqual(h.e.values['aac_ms_cursor'], 'messages/1/link')
                self.assertEqual(h.speak(), heard)
                self.beat()
                self.assertFalse(h.e.values.get(links.GO))
        self.show('character', True)                                            # una ficha abierta después por otra vía no cuenta
        self.assertEqual(self.beat(), 'messages')

    def test_a_window_already_open_below_does_not_keep_the_focus(self):
        """F1 abierta y M encima: al cerrar el condado, el foco vuelve al mensaje y no a F1."""
        h = self.world(entry('Raid', f'{link("PROVINCE", 28, "Mayo")} {link("CHARACTER", 7, "Ana")}'))
        self.show('character', True)
        self.assertEqual(self.beat(), 'messages')
        self.assertEqual(self.key('_right'), 'Mayo, posesión en el mapa.')
        self.enter()
        self.show('county', True)
        self.assertNotEqual(self.beat(), 'messages')
        self.show('county', False)
        self.assertEqual(self.beat(), 'messages')
        self.assertFalse(h.evaluate(campaign_sheets.LINK_VIEWING))
        self.assertEqual(self.key('_right'), 'Ana.')
        self.enter()                                                            # la misma ficha, con otro personaje, sí
        self.assertEqual(self.beat(), 'character')
        self.show('character', False)
        self.assertEqual(self.beat(), 'messages')
        self.assertEqual(h.e.values['aac_ms_cursor'], 'messages/0/link')

    def test_an_absent_portrait_is_never_read(self):
        """Un ciclo con trigger_on_create corre al crearse aunque esté oculto: leería un personaje o un título nulo."""
        reads = re.compile(r'(?<![A-Za-z])(Character|Dynasty|DynastyHouse|Title)\.Get')
        rows = [b for b in self.start(entry('', '')).window.descendants() if (b.get('name') or '') == 'aac_ms_ln_load'][0]
        states = [s for s in rows.descendants() if s.kind == 'state' and any(reads.search(p.value) for p in s.properties)]
        self.assertEqual(len(states), len(links.ICONS))
        fills = [b for b in rows.descendants() if (b.get('name') or '').endswith('_fill')]
        self.assertEqual(len(fills), len(links.ICONS))
        for fill, (getter, *_) in zip(fills, links.ICONS):
            cycles = [c for c in fill.children if c.kind == 'state']
            self.assertFalse([c for c in cycles if c.get('trigger_on_create')])
            self.assertEqual([c.get('trigger_when') for c in cycles if c.get('trigger_when')], [f'[{getter}.IsValid]'])

    def test_the_native_window_gives_up_its_keys(self):
        _, windows = ms.build(GAME, (GUI / 'hud.gui').read_text(encoding='utf-8-sig'), SESSION, BINDINGS)
        root = next(b for b in parse(windows['gui/window_message_settings.gui']).children if b.get('name') == ms.ROOT)
        for key in ('tab_1', 'tab_2'):
            button = next(b for b in root.descendants() if b.get('shortcut') == key)
            self.assertEqual(button.get('enabled'), f'[Not({campaign_sheets.LINK_VIEWING})]')
        for state in (b for b in root.children if b.kind == 'state' and b.get('name') in ('_show', '_hide')):
            self.assertTrue(any(links.VIEW in p.value for p in state.properties))


class LinkTextTests(unittest.TestCase):
    def test_only_the_label_is_said(self):
        body = 'AAC_LINK ' + link('CHARACTER', 62135, 'Earl \x15weak Fiachnae' + OFF)[1:] + ' has raided \x15L Mayo' + OFF
        self.assertEqual(model.link_text(body), 'Earl Fiachnae')
        self.assertEqual(model.link_text('AAC_LINK ' + link('TITLE', 606, '\x16title_icon! Mayo')[1:] + 'x').split(', ')[-1], 'título'
                         if voice_text.language() == 'spanish' else 'title')
        self.assertIsNone(model.link_text('Ana has raided Mayo'))

    def test_both_languages_name_the_same_kinds(self):
        english, spanish = (voice_text.MODULES[x].LINK_KINDS for x in ('english', 'spanish'))
        self.assertEqual(set(english), set(spanish))
        self.assertLessEqual(set(links.OPENERS) - {'CHARACTER'}, set(english))

    def test_every_byte_but_the_mark_and_the_codes_is_skipped(self):
        """Localización: los bytes de UTF-8 válidos, menos la marca y los que la localización interpreta."""
        members = set(LOC[links.PLAIN_KEY].encode('utf-8'))
        missing = {n for n in [*range(0x20, 0x7F), *range(0x80, 0xC0), *range(0xC2, 0xF1)] if n not in members}
        self.assertEqual({chr(n) for n in missing - {0xEE}}, set('[]#$@\\'))    # EE: uso privado
        self.assertNotIn(0x15, members)
        self.assertIsNone(re.search(r'[\[\]$#]', links.TEXTS[links.PLAIN_KEY]))


if __name__ == '__main__':
    unittest.main()
