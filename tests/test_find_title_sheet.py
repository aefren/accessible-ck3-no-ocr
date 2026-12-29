"""0.20.0: buscar título (tecla V): escribir, resultados, abrir el título e ir a su condado."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'companion'), str(ROOT / 'tests')]
from build_mod import GAME  # noqa: E402
import campaign_sheets  # noqa: E402
import find_title_sheet as ft  # noqa: E402
import title_sheet  # noqa: E402
from gui_source import parse  # noqa: E402
from gui_text import PHRASES  # noqa: E402
from keyboard_trace import TypedSearch  # noqa: E402
import voice_text  # noqa: E402
from sheet_harness import Obj, number  # noqa: E402
from test_main_tab_sheets import BINDINGS, SESSION  # noqa: E402
from test_realm_windows import HUD, NONE, Base, Calls  # noqa: E402


class FindTitleTests(Base):
    module = ft
    contexts = {ft.TITLES: 'Title'}

    def place(self, key):
        return Calls(GetTitle=Obj(GetKey='b_' + key), log=self.log, actions={'PanCameraTo': ('cámara', key)})

    def title(self, name, ident, tier='county', holder='Diarmait', mine=False, capital='dublin'):
        """Leer la provincia de un ducado, o el nombre de un titular que falta, es un fallo (en el juego, un objeto nulo)."""
        own = tier in ('county', 'barony')
        who = Obj(IsValid=True, IsPlayer=mine, GetUINameNoTooltip=holder) if holder else Obj(IsValid=False, IsPlayer=False, GetUINameNoTooltip='')
        values = dict(GetNameNoTooltip=name, GetID=ident, IsBarony=tier == 'barony', IsCounty=tier == 'county', GetTierAsNameNoTooltip='Barony',
                      GetHolder=who, GetCOADefaultTooltip='Holder: ' + (holder or 'nadie'),
                      GetPreferredCapital=NONE if own or not capital else Obj(IsValid=True, GetProvince=self.place(capital)))
        if own:
            values['GetProvince'] = self.place(name)
        return Obj(**values)

    def make(self, titles=()):
        self.window = Calls(GetTitles=list(titles), log=self.log, actions={'Close': 'cerrar'})
        return self.sheet(FindTitleView=self.window, DataModelFirst=lambda model, n: list(model)[:number(n)],
                          ToggleOnCoatOfArmsClick=lambda ident: self.log.append(('título', ident)))

    def widget(self, name):
        return next(b for b in parse(ft.watcher()).children if b.get('name') == name)

    def finish(self, h):
        """Intro del campo, el fin de la escritura y los dos pulsos que esperan a la búsqueda. Al ocultarse, el campo puede
        avisar otra vez de que se dejó de editar: el recuento se dice igual y una sola vez."""
        for _ in range(2):
            h.e.values[ft.FIN] = 'end'
            h.step(self.widget('aac_ft_watch'))
            self.assertEqual((h.e.values[ft.EDIT], h.e.values[ft.FIN], h.e.values[ft.WAIT]), ('', '', 'wait'))
        h.step(self.widget('aac_ft_tell'))
        h.step(self.widget('aac_ft_tell'))
        self.assertEqual(h.e.values[ft.WAIT], '')
        return h.announce()

    def test_type_and_go_through_the_results(self):
        h = self.make()
        self.assertEqual(h.speak(), 'Buscar por nombre. Intro: escribir.')
        h.press('confirm')
        self.assertEqual(h.e.values[ft.EDIT], 'yes')
        self.assertEqual(h.speak(), 'Escribe el nombre del título. Intro o Escape terminan.')
        for key in ('_down', '_home', '_end', 'confirm'):            # las teclas son del campo
            with self.assertRaises(AssertionError):
                h.press(key)
        self.window.GetTitles = [self.title('Duchy of Leinster', 1, 'duchy'), self.title('Earldom of Leinster', 2, holder=None),
                                 self.title('Leinster', 3, 'barony', mine=True)]
        self.assertEqual(self.finish(h), '3 títulos. Abajo: recorrerlos.')
        self.assertEqual(h.speak('_down'), '3 títulos. Intro: abrir el título. Ctrl+Intro: ir a su condado en el mapa.')
        self.assertEqual(h.speak('_down'), 'Duchy of Leinster, titular: Diarmait.')
        self.assertEqual(h.speak('_down'), 'Earldom of Leinster, sin titular.')
        self.assertEqual(h.speak('_down'), 'Leinster, Barony, titular: tú.')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True), 'Holder: Diarmait')
        self.assertTrue(h.speak('_home', IsShiftDown=False).startswith('Buscar por nombre. Hay texto escrito. Intro: cambiarlo'))
        self.assertTrue(h.speak('_end').startswith('Leinster, Barony'))

    def test_second_search_warns_that_the_text_is_still_there(self):
        h = self.make()
        h.speak()
        h.press('confirm')
        self.finish(h)
        h.press('confirm')
        self.assertEqual(h.speak(), 'Escribe el nombre del título. Hay texto escrito. Mantén Retroceso para borrarlo. Intro o Escape terminan.')

    def test_typing_again_at_once_drops_the_old_count(self):
        h = self.make()
        h.speak()
        h.press('confirm')
        h.e.values[ft.FIN] = 'end'
        h.step(self.widget('aac_ft_watch'))
        h.speak()
        h.press('confirm')
        self.assertEqual((h.e.values[ft.EDIT], h.e.values[ft.WAIT]), ('yes', ''))

    def test_nothing_found(self):
        h = self.make()
        self.assertEqual(self.read(h), ['Buscar por nombre. Intro: escribir.'])       # sin buscar no se dice que falte nada
        h.press('confirm')
        self.assertEqual(self.finish(h), 'Ningún título coincide.')
        self.assertEqual(h.speak('_down'), 'Ningún título coincide.')

    def test_enter_opens_the_title_and_keeps_the_finder(self):
        h = self.make([self.title('Duchy of Leinster', 1, 'duchy'), self.title('Earldom of Leinster', 2, holder=None)])
        for cursor, ident in (('titles/0', 1), ('titles/1', 2)):
            h.e.values['aac_ft_cursor'] = cursor
            h.speak()
            h.press('confirm')
            self.assertEqual(self.log.pop(), ('título', ident))
        self.assertEqual(self.log, [])

    def test_control_enter_goes_to_the_county(self):
        for title, place in ((self.title('cork', 1), 'cork'), (self.title('kells', 2, 'barony'), 'kells'),
                             (self.title('Kingdom of Ireland', 3, 'kingdom', holder=None), 'dublin')):
            with self.subTest(place=place):
                self.log.clear()
                h = self.make([title])
                h.e.values['aac_ft_cursor'] = 'titles/0'
                h.speak()
                h.press('_ctrl_return', IsCtrlDown=True)
                self.assertEqual(self.log, [('cámara', place), 'cerrar'])
                self.assertEqual((h.e.values['aac_province_focus'], h.e.values['aac_province_request']), ('b_' + place, 'locate'))

    def test_control_enter_without_capital_says_why(self):
        h = self.make([self.title('Papacy', 1, 'duchy', capital=None)])
        h.e.values['aac_ft_cursor'] = 'titles/0'
        h.speak()
        self.assertEqual(self.ctrl(h), 'Este título no tiene capital en el mapa.')
        self.assertEqual(self.log, [])

    def test_long_lists_are_cut_and_say_so(self):
        h = self.make([self.title(f'Título {n}', n) for n in range(70)])
        h.speak()
        self.assertTrue(h.speak('_down').startswith('70 títulos. Se leen los 50 primeros. Intro'))
        self.assertTrue(h.speak('_end').startswith('Título 49'))

    def test_escape_only_ends_the_typing(self):
        h = self.make()
        end = self.widget('aac_ft_end')
        self.assertFalse(h.evaluate(end.get('enabled')))
        h.speak()
        h.press('confirm')
        self.assertTrue(h.evaluate(end.get('enabled')))
        h.execute(end, 'onclick')
        self.assertEqual(h.e.values[ft.FIN], 'end')

    def test_generated_window(self):
        source = (GAME / ft.SOURCE).read_text(encoding='utf-8-sig')
        self.assertEqual(ft.SHEET.audit(source, GAME / 'game/gui', BINDINGS), [])
        adapted = ft.adapt_window(source, SESSION)
        self.assertNotIn('OnDone', adapted)
        root = next(b for b in parse(adapted).children if b.get('name') == ft.ROOT)
        field = next(b for b in root.descendants() if b.kind == 'editbox_search_field')
        self.assertEqual(field.get('visible'), f'[{ft.EDITING}]')
        properties = next(b for b in field.descendants() if b.get('name') == 'input')
        self.assertEqual((properties.get('name'), properties.get('ontextedited'), properties.get('focus_on_visible')),
                         ('input', '[FindTitleView.OnEdit]', 'yes'))
        self.assertLessEqual({'aac_find_title_sheet', 'aac_ft_watch', 'aac_ft_tell', 'aac_ft_end'}, {b.get('name') for b in root.children})

    def test_registered_and_installed(self):
        hud, windows = ft.build(GAME, HUD, SESSION, BINDINGS)
        self.assertIn("IsGameViewOpen('find_title')", hud)
        self.assertEqual(list(windows), ['gui/window_find_title.gui'])
        self.assertIn("'gui/window_find_title.gui'", (ROOT / 'tools/dev-common.ps1').read_text(encoding='utf-8'))
        self.assertIn(('find_title', 'find_title'), campaign_sheets.FILTER_VIEWS)
        # «Ir a la posesión» desde el título cierra el buscador: si no, taparía la vista de condado.
        holding = next(s for s in title_sheet.SUMMARY if s.key == 'holding')
        self.assertIn("CloseGameView( 'find_title' )", holding.action.then)


class TypedTitleTests(unittest.TestCase):
    FIRST = 'Escribe el nombre del título. Intro o Escape terminan'
    AGAIN = 'Escribe el nombre del título. Hay texto escrito. Mantén Retroceso para borrarlo. Intro o Escape terminan'
    EMPTY = 'Buscar por nombre. Intro: escribir'
    ROW = 'Buscar por nombre. Hay texto escrito. Intro: cambiarlo'

    def write(self, typed, text, row, backspaces=0):
        typed.key(0x0D, '\r')
        heard = typed.observe(row)
        for _ in range(backspaces):
            typed.key(0x08, '\b')
        for c in text:
            typed.key(ord(c.upper()), c)
        typed.key(0x0D, '\r')
        typed.observe('3 títulos. Abajo: recorrerlos')
        return heard

    def test_the_text_stays_between_searches(self):
        with voice_text.speaking('spanish'):
            typed = TypedSearch('find_title_sheet')
            typed.observe(self.EMPTY)
            self.assertEqual(self.write(typed, 'cor', self.FIRST), self.FIRST)
            self.assertEqual(typed.observe(self.ROW), 'Buscar por nombre. Escrito: cor. Intro: cambiarlo')
            self.assertIn('Escrito: cor. Mantén Retroceso', self.write(typed, 'k', self.AGAIN))
            self.assertIn('Escrito: cork.', typed.observe(self.ROW))
            self.write(typed, '', self.AGAIN, backspaces=9)
            self.assertIn('Sin texto escrito.', typed.observe(self.ROW))
            self.write(typed, 'ulster', self.AGAIN)
            self.assertIn('Escrito: ulster.', typed.observe(self.ROW))

    def test_reopening_makes_it_uncertain(self):
        with voice_text.speaking('spanish'):
            typed = TypedSearch('find_title_sheet')
            typed.observe(self.EMPTY)
            self.write(typed, 'cork', self.FIRST)
            self.assertIn('Escrito: cork.', typed.observe(self.ROW))
            typed.opened()
            self.assertEqual(typed.observe(self.ROW), self.ROW)
            self.write(typed, 'x', self.AGAIN)
            self.assertEqual(typed.observe(self.ROW), self.ROW)
            typed.opened()                                  # otra partida: el campo es nuevo
            self.assertEqual(typed.observe(self.EMPTY), self.EMPTY)
            self.write(typed, 'ulster', self.FIRST)
            self.assertIn('Escrito: ulster.', typed.observe(self.ROW))

    def test_companion_started_late_does_not_guess(self):
        with voice_text.speaking('spanish'):
            typed = TypedSearch('find_title_sheet')
            self.assertEqual(typed.observe(self.ROW), self.ROW)

    def test_closing_while_writing_makes_it_uncertain(self):
        with voice_text.speaking('spanish'):
            typed = TypedSearch('find_title_sheet')
            typed.key(0x0D, '\r')
            typed.observe(self.FIRST)
            typed.key(ord('A'), 'a')
            typed.opened()
            self.assertEqual(typed.observe(self.ROW), self.ROW)

    def test_character_finder_still_starts_from_nothing(self):
        with voice_text.speaking('spanish'):
            typed = TypedSearch()
            for text in ('ana', 'luz'):
                self.write(typed, text, 'Escribe el nombre, la casa')
                typed.opened()
                self.assertIn(f'Escrito: {text}.', typed.observe('Buscar por texto. Hay texto escrito. Intro: empezar otra búsqueda'))

    def test_rows_match_the_rules_in_both_languages(self):
        for language in ('spanish', 'english'):
            with self.subTest(language), voice_text.speaking(language):
                said = lambda text: text if language == 'spanish' else PHRASES[text]
                for text, typing, written in ((self.FIRST, True, False), (self.AGAIN, True, True), (self.ROW, False, True)):
                    self.assertIn(text, ft.SEARCH.text)
                    self.assertEqual(bool(voice_text.rule('typing_row').match(said(text))), typing)
                    self.assertEqual(bool(voice_text.rule('typed_row').search(said(text))), written)
                self.assertIn(self.EMPTY, ft.SEARCH.text)
                self.assertTrue(voice_text.rule('empty_search').match(said(self.EMPTY)))


if __name__ == '__main__':
    unittest.main()
