"""0.17.0: buscador de personajes (tecla C): recuento, búsqueda por texto, coincidencias, fichas y filtros."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'companion'), str(ROOT / 'tests')]
from build_mod import GAME  # noqa: E402
import character_finder_sheet as fi  # noqa: E402
from gui_source import parse  # noqa: E402
from keyboard_trace import TypedSearch  # noqa: E402
from gui_text import PHRASES  # noqa: E402
import voice_text  # noqa: E402
from sheet_harness import Obj, number  # noqa: E402
import courtier_item  # noqa: E402
from test_courtier_item import courtier, item, trait  # noqa: E402
from test_main_tab_sheets import BINDINGS, SESSION, person, player  # noqa: E402
from test_realm_windows import Base, Calls  # noqa: E402

MODEL = f"DataModelFirst({fi.LIST}.GetList, '(int32){fi.LIMIT}')"


class Pattern(Obj):
    """Una coincidencia: leer un nombre que no es de su tipo es un fallo (en el juego, un objeto nulo)."""

    def __getattr__(self, name):
        if name.startswith('Is'):
            return False
        if name == 'OnClick':
            return self.log.append(('elegir', self.label))
        raise AttributeError(f'Atributo no simulado: {name}')


class FinderTests(Base):
    module = fi
    contexts = {MODEL: 'CharacterListItem', fi.MATCHES: 'PatternItem', "GetNullCharacterDataModel('(int32)1')": 'Character', 'CharacterListFilter.GetOptions': 'CharacterListFilterOption', courtier_item.LINES: 'Character', courtier_item.TRAITS: 'Trait'}
    datacontexts = {'CharacterListItem.GetCharacter': 'Character', fi.LIST: 'CharacterSelectionList',
                    **{f"CharacterSelectionList.GetFilter('{key}')": 'CharacterListFilter' for key in fi.FILTER_KEYS}}

    def make(self, people=2, shown=None, total=5000):
        self.items = [self.finder_item(f'Persona {n}', n) for n in range(people)]
        self.list = Calls(GetList=self.items, IsBuildingList=False, HasItems=bool(people), FiltersShown=False,
                          NumberOfShownCharacters=people if shown is None else shown, GetTotalNumber=total, GetMatchedPatterns=[],
                          HasTextInEdit=False, GetFilter=lambda key: Obj(GetOptions=[]), IsSortingBySkill=lambda n: False, GetSortOrder=False, IsAllDefault=True, log=self.log,
                          actions={'OnToggleFilters': self.toggle, 'ClearPattern': 'borrar', 'FinishEdit': 'vaciar', 'ApplyFiltersSort': 'aplicar', 'RevertSortOrder': 'invertir'})
        window = Calls(GetCharacterList=self.list, log=self.log, actions={'Close': 'cerrar'})
        return self.sheet(CharacterFinderWindow=window, GetNullCharacter=None,
                          GetPlayer=player(GetPlayerHeir=person('Otro', 99), GetHouse=Obj(IsValid=False)),
                          GetNullCharacterDataModel=lambda n: [None] * number(n), GreaterThan_CFixedPoint=lambda a, b: number(a) > number(b),
                          DataModelFirst=lambda model, n: list(model)[:number(n)],
                          DefaultOnCharacterRightClick=lambda ident: self.log.append(('menu', ident)))

    @staticmethod
    def finder_item(name, ident, **values):
        base = dict(GetHealth=5.5, GetHealthInfo='Base 5', HasInspiration=False, HasCompletedAnInspiration=False, UsesObedience=False,
                    IsObedientTo=lambda other: False, GetOverlord=None, IsPlayer=False, IsOtherPlayer=False)
        entry = item(courtier(name, ident, **{**base, **values}), [trait('Valiente', 'Pierde menos estrés')], claims=1)
        entry.GetCharacter.__dict__['GetSkill'] = lambda key: {'prowess': 3}[key]
        return entry

    def speak(self, h, shortcut=None, **modifiers):
        """Como h.speak, dejando que el lector de rasgos termine."""
        if shortcut:
            h.press(shortcut, **modifiers)
        for _ in range(4):
            if published := h.publish():
                return published.speech
            for stage in ('_reset', '_row', '_complete'):
                for block, context in h.live():
                    for state in block.children:
                        if state.kind == 'state' and (state.get('name') or '') == 'aac_fi_tr' + stage:
                            h.execute(state, **context)
        return None

    def test_three_lines_per_person_with_everything_on_screen(self):
        h = self.make()
        h.e.values['aac_fi_cursor'] = 'people/0'
        self.assertEqual(self.speak(h), 'Persona 0, 28 años, Cortesano, salud buena, opinión +5.')
        self.assertEqual(self.speak(h, '_down'), 'Diplomacia 10, Marcial 8, Administración 19, Intriga 1, Saber 10, game_concept_prowess 3.')
        self.assertEqual(self.speak(h, '_down'), 'Casa Carthaigh. Rasgos: Valiente. Reclamaciones: 1. Reclamación presionada. '
                                           'Condado de Oriel. Fe: católica. Cultura: irlandesa.')
        self.assertTrue(self.speak(h, '_down').startswith('Persona 1, '))
        detail = self.speak(h, '_shift_v', IsShiftDown=True)
        self.assertIn('Opinión sobre ti: Amistad +10', detail)
        self.assertIn('Base 5', detail)

    def test_portrait_icons_are_read(self):
        h = self.make()
        self.items[0].GetCharacter.__dict__.update(IsImprisoned=True, HasInspiration=True, UsesObedience=True)
        h.e.values['aac_fi_cursor'] = 'people/0'
        self.assertTrue(self.speak(h).endswith(', encarcelado, con inspiración, desobediente.'))

    def test_control_arrows_jump_from_name_to_name(self):
        h = self.make(people=3)
        self.speak(h)
        self.assertTrue(self.speak(h, '_ctrl_down', IsCtrlDown=True).startswith('Persona 0, '))      # desde el recuento
        self.assertTrue(self.speak(h, '_ctrl_down', IsCtrlDown=True).startswith('Persona 1, '))
        self.assertTrue(self.speak(h, '_down', IsCtrlDown=False).startswith('Diplomacia'))
        self.assertTrue(self.speak(h, '_ctrl_up', IsCtrlDown=True).startswith('Persona 1, '))        # primero, su propio nombre
        self.assertTrue(self.speak(h, '_ctrl_up', IsCtrlDown=True).startswith('Persona 0, '))
        self.speak(h, '_down', IsCtrlDown=False)
        self.speak(h, '_down')
        self.assertTrue(self.speak(h, '_ctrl_down', IsCtrlDown=True).startswith('Persona 1, '))      # desde la tercera línea
        self.assertTrue(self.speak(h, '_ctrl_down', IsCtrlDown=True).startswith('Persona 2, '))
        self.assertTrue(self.speak(h, '_ctrl_down', IsCtrlDown=True).startswith('Persona 2, '))      # en el último, lo repite
        self.speak(h, '_down', IsCtrlDown=False)
        self.assertTrue(self.speak(h, '_end').startswith('Persona 2, '))                             # Fin e Inicio, desde cualquier línea
        self.speak(h, '_down')
        self.assertEqual(self.speak(h, '_home'), '3 personajes de 5000.')

    def test_control_arrows_work_when_the_game_has_not_seen_control(self):
        """Run 2713e58b: 9 de 26 pulsaciones perdidas. El atajo ya incluye Ctrl; IsCtrlDown puede llegar tarde."""
        h = self.make(people=3)
        self.speak(h)
        self.assertTrue(self.speak(h, '_ctrl_down', IsCtrlDown=False).startswith('Persona 0, '))
        self.assertTrue(self.speak(h, '_ctrl_down', IsCtrlDown=False).startswith('Persona 1, '))
        self.speak(h, '_down')
        self.assertTrue(self.speak(h, '_ctrl_up', IsCtrlDown=False).startswith('Persona 1, '))
        self.assertTrue(self.speak(h, '_ctrl_up', IsCtrlDown=False).startswith('Persona 0, '))
        with self.assertRaises(AssertionError):      # con Mayús, ningún botón activo
            h.press('_ctrl_down', IsCtrlDown=True, IsShiftDown=True)

    def test_control_down_leaves_the_matches(self):
        h = self.make()
        self.list.GetMatchedPatterns = [self.pattern('IsName', str(n), GetName=str(n)) for n in range(3)]
        h.e.values['aac_fi_cursor'] = 'matches/1'
        self.assertTrue(self.speak(h, '_ctrl_down', IsCtrlDown=True).startswith('Persona 0, '))

    def test_count_tells_the_relation_filter_and_changed_filters(self):
        h = self.make()
        h.e.values['aac_fi_relation'] = 'Relación: Tu reino'
        self.list.IsAllDefault = False
        self.assertEqual(h.speak(), '2 personajes de 5000. Relación: Tu reino. CHARACTER_FINDER_FILTER_SET.')

    def test_relation_mirror_copies_the_chosen_option(self):
        h = self.make()
        block = parse(fi.relation_mirror()).children[0]
        state = next(b for b in block.descendants() if b.kind == 'state')
        relation = Obj(GetName='Relación')
        for name, chosen in (('Todos', False), ('Tu reino', True), ('Corte', False)):
            h.execute(state, CharacterListFilter=relation, CharacterListFilterOption=Obj(IsSelected=chosen, GetName=name))
        self.assertEqual(h.e.values['aac_fi_relation'], 'Relación: Tu reino')

    def test_order_says_criterion_and_direction(self):
        h = self.make()
        h.e.values.update(aac_fi_cat='filters', aac_fi_cursor='sort_by', aac_fi_criterion='Rango')
        self.assertEqual(h.speak(), 'Ordenado por: Rango.')
        self.assertEqual(h.speak('_down'), 'Orden descendente. Intro: invertir.')
        h.press('confirm')
        self.assertEqual(self.log, ['invertir'])
        self.assertEqual(h.announce(), 'Orden ascendente.')

    def test_houses_with_the_same_name_are_told_apart(self):
        h = self.make()
        def house(head, members):
            return Obj(GetBaseNameNoTooltip='Dong', GetHeadOfHouse=Obj(IsValid=bool(head), GetUINameNoTooltip=head), GetNumberOfMembers=members,
                       GetDynasty=Obj(GetBaseNameNoTooltip='Dong', GetPrestigeLevelName='Oscura'), IsPlayerMember=False, GetMotto='Firmes')
        self.list.GetMatchedPatterns = [self.pattern('IsHouse', 'a', GetHouse=house('Dong Zhuo', 4)), self.pattern('IsHouse', 'b', GetHouse=house('', 1))]
        h.e.values['aac_fi_cursor'] = 'matches/0'
        self.assertEqual(h.speak(), 'Dong, Tipo, cabeza: Dong Zhuo, miembros vivos: 4. Intro: elegir. 1 de 2.')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True), 'Dinastía: Dong. Esplendor: Oscura. Lema: Firmes')
        self.assertEqual(h.speak('_down', IsShiftDown=False), 'Dong, Tipo, miembros vivos: 1. Intro: elegir.')

    def toggle(self):
        self.list.FiltersShown = not self.list.FiltersShown
        self.log.append('panel')

    def finish(self, h):
        h.step(next(b for b in parse(fi.watcher()).children if b.get('name') == 'aac_fi_watch'))

    def test_reads_count_and_people_and_opens_their_sheet(self):
        h = self.make()
        self.assertEqual(h.speak(), '2 personajes de 5000.')
        self.assertEqual(h.speak('_down'), 'Buscar por texto. Intro: escribir.')
        self.assertTrue(h.speak('_down').startswith('Persona 0, 28 años'))
        h.press('confirm')
        self.assertEqual(self.opened, [0])
        h.press('_shift_return', IsShiftDown=True)
        self.assertEqual(self.log, [('menu', 0)])

    def test_long_lists_are_cut_and_say_so(self):
        h = self.make(people=130)
        self.assertEqual(h.speak(), '130 personajes de 5000. Se leen los 100 primeros: busca o filtra para encontrar a los demás.')
        h.e.values['aac_fi_cursor'] = f'people/{fi.LIMIT - 1}'
        self.assertTrue(h.speak().startswith('Persona 99, '))
        h.press('_ctrl_down', IsCtrlDown=True)
        self.assertEqual(h.e.values['aac_fi_cursor'], f'people/{fi.LIMIT - 1}')

    def test_home_and_end_go_to_the_ends_of_the_list(self):
        h = self.make(people=5)
        h.speak()
        self.assertTrue(h.speak('_end').startswith('Persona 4, '))
        self.assertEqual(h.speak('_home'), '5 personajes de 5000.')
        h.e.values['aac_fi_cursor'] = 'people/2'
        self.assertTrue(h.speak('_end').startswith('Persona 4, '))
        h.e.values['aac_fi_cursor'] = 'search'
        h.e.values['aac_fi_edit'] = 'yes'                           # al escribir son del campo
        with self.assertRaises(AssertionError):
            h.press('_home')

    def test_nobody_matches(self):
        self.assertEqual(self.read(self.make(people=0))[-1], 'CHARACTER_FINDER_NO_MATCH.')

    def test_typing_shows_the_native_field_and_enter_or_escape_finish(self):
        h = self.make()
        h.speak()
        h.speak('_down')
        h.press('confirm')
        self.assertEqual(self.log, ['panel', 'borrar'])             # el panel estaba oculto: se muestra con su campo
        self.assertEqual(h.e.values['aac_fi_edit'], 'yes')
        self.assertTrue(h.speak().startswith('Escribe el nombre'))
        with self.assertRaises(AssertionError):                     # las teclas son del campo: ningún receptor de la hoja
            h.press('_down')
        end = next(b for b in parse(fi.watcher()).children if b.get('name') == 'aac_fi_end')
        self.assertTrue(h.evaluate(end.get('enabled')))             # Escape termina la escritura
        h.execute(end, 'onclick')
        self.list.GetMatchedPatterns = [self.pattern('IsName', 'Edith', GetName='Edith')]
        self.finish(h)
        self.assertEqual(h.e.values['aac_fi_edit'], '')
        self.assertEqual(h.announce(), 'Escritura terminada. Abajo: elegir una coincidencia.')
        h.press('confirm')                                          # el panel ya está a la vista: no se alterna
        self.assertEqual(self.log, ['panel', 'borrar', 'borrar'])   # cada búsqueda empieza sin el texto anterior
        self.assertEqual(h.e.values['aac_fi_edit'], 'yes')

    def pattern(self, kind, label, **values):
        return Pattern(**{kind: True}, GetType='' if kind == 'IsName' else 'Tipo', IsSelected=False, label=label, log=self.log, **values)

    def test_search_row_tells_that_there_is_text(self):
        h = self.make()
        self.list.HasTextInEdit = True
        h.speak()
        self.assertEqual(h.speak('_down'), 'Buscar por texto. Hay texto escrito. Intro: empezar otra búsqueda.')

    def test_choosing_a_match_runs_the_three_native_actions(self):
        h = self.make()
        self.list.GetMatchedPatterns = [self.pattern('IsName', 'Edith', GetName='Edith'),
                                        self.pattern('IsTrait', 'Genio', GetTrait=Obj(GetNameNoTooltip=lambda who: 'Genio'))]
        h.speak()
        h.speak('_down')
        self.assertEqual(h.speak('_down'), 'Nombre de pila que coincide con Edith. Intro: elegir.')
        self.assertEqual(h.speak('_down'), 'Genio, Tipo. Intro: elegir.')
        h.press('confirm')
        self.assertEqual(self.log, [('elegir', 'Genio'), 'borrar', 'aplicar'])
        self.assertEqual(h.e.values['aac_fi_cursor'], 'count')
        self.assertEqual(h.e.values['aac_fi_wait'], 'yes')
        self.list.NumberOfShownCharacters = 1
        self.finish(h)
        self.assertEqual(h.announce(), 'Buscando: Genio. 1 personaje de 5000.')
        self.assertEqual(h.e.values['aac_fi_result'], '')

    def test_own_filter_panel_keeps_the_matches_when_typing_ends(self):
        # 0.17.1: FinishEdit vacía las coincidencias; el panel del buscador no puede llamarla.
        own = fi.panel(self.filters())
        self.assertNotIn('FinishEdit', own)
        self.assertIn('ontextedited = "[CharacterSelectionList.SetPattern]"', own)
        self.assertIn('focus_on_visible = yes', own)
        parse(own)

    def test_count_is_said_when_the_list_is_ready(self):
        h = self.make(total=0)
        self.assertEqual(h.speak(), 'Buscando personajes.')
        h.e.values['aac_fi_wait'] = 'yes'
        self.finish(h)
        self.assertEqual(h.e.values['aac_fi_wait'], 'yes')
        self.list.GetTotalNumber = 5000
        self.finish(h)
        self.assertEqual(h.announce(), '2 personajes de 5000.')
        self.assertEqual(h.e.values['aac_fi_wait'], '')

    @staticmethod
    def filters():
        return (GAME / fi.FILTERS).read_text(encoding='utf-8-sig')

    def test_audit_and_generated_window(self):
        source = (GAME / fi.SOURCE).read_text(encoding='utf-8-sig')
        self.assertEqual(fi.SHEET.audit(source, GAME / 'game/gui', BINDINGS), [])
        lists = (GAME / fi.LISTS).read_text(encoding='utf-8-sig')
        adapted = fi.adapt_window(source, SESSION, self.filters(), lists)
        self.assertIn('blockoverride "sort_dropdown" { aac_finder_sort = {} }', adapted)
        self.assertEqual(adapted.count('name = aac_fi_criterion '), 1)
        self.assertNotIn('window_character_filter = {', adapted)
        tree = parse(adapted)
        root = next(b for b in tree.children if b.get('name') == fi.ROOT)
        names = {b.get('name') for b in root.children}
        self.assertLessEqual({'aac_character_finder_sheet', 'aac_fi_watch', 'aac_fi_end'}, names)


class TypedSearchTests(unittest.TestCase):
    TYPING = 'Escribe el nombre, la casa, un rasgo, la cultura o la fe. Intro o Escape terminan'
    ROW = 'Buscar por texto. Hay texto escrito. Intro: empezar otra búsqueda'
    KNOWN = 'Buscar por texto. Escrito: {}. Intro: empezar otra búsqueda'

    def write(self, typed, keys, late=0):
        """Intro, las teclas (las primeras «late» antes de que llegue la fila de escribir) e Intro."""
        typed.key(0x0D, '\r')
        for index, (vk, *rest) in enumerate(keys):
            if index == late:
                typed.observe(self.TYPING)
            typed.key(vk, *rest)
        typed.key(0x0D, '\r')
        typed.observe('Escritura terminada. Sin coincidencias')

    @staticmethod
    def letters(text):
        return [(ord(c.upper()), c) for c in text]

    def test_row_says_what_was_written(self):
        with voice_text.speaking('spanish'):
            typed = TypedSearch()
            self.write(typed, self.letters('domnalk') + [(0x08, '\b')] + self.letters('l'), late=2)
            self.assertEqual(typed.observe(self.ROW), self.KNOWN.format('domnall'))
            typed.key(0x0D, '\r')                       # Intro en otra fila (una ficha): no se olvida
            typed.observe('Borrar el texto buscado. Intro')
            self.assertEqual(typed.observe(self.ROW), self.KNOWN.format('domnall'))
            self.write(typed, self.letters('lust'))      # otra búsqueda empieza de cero
            self.assertEqual(typed.observe(self.ROW), self.KNOWN.format('lust'))
            self.assertEqual(typed.observe('Buscar por texto. Intro: escribir'), 'Buscar por texto. Intro: escribir')

    def test_accents(self):
        with voice_text.speaking('spanish'):
            typed = TypedSearch()
            self.write(typed, [(0xBA, '´', True), (0x4F, 'ó'), (0xBA, '´', True), (0x41, 'a')])
            self.assertEqual(typed.observe(self.ROW), self.KNOWN.format('óá'))

    def test_uncertain_text_is_not_invented(self):
        with voice_text.speaking('spanish'):
            for keys in ([(0x25, '')], [(0x56, '\x16', False, True)]):
                typed = TypedSearch()
                self.write(typed, self.letters('dom') + keys + self.letters('x'))
                self.assertEqual(typed.observe(self.ROW), self.ROW)
            self.assertEqual(TypedSearch().observe(self.ROW), self.ROW)

    def test_generated_row_matches_the_rule_in_both_languages(self):
        self.assertIn(self.ROW, fi.SEARCH.text)
        for language, row in (('spanish', self.ROW), ('english', PHRASES[self.ROW])):
            with self.subTest(language), voice_text.speaking(language):
                self.assertEqual(len(voice_text.rule('typed_row').findall(row)), 1)
                self.assertFalse(voice_text.rule('typing_row').match(row))


if __name__ == '__main__':
    unittest.main()
