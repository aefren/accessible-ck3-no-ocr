"""Pestaña Prisioneros de la Corte (0.29.0): tarjetas, lista larga, botones, acciones masivas y presos que salen."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'companion')]
import court_sheet as ct  # noqa: E402
import prison_rows as pr  # noqa: E402
from gui_source import parse  # noqa: E402
from sheet_harness import Obj, number  # noqa: E402
from test_courtier_item import courtier, item, trait  # noqa: E402
from test_main_tab_sheets import BINDINGS, GAME, GUI, environment, harness, person, player  # noqa: E402

LOC = {'INTRIGUE_WINDOW_PRISONERS': 'Prisioneros', 'MASS_PRISONER_ACTION_RANSOM': 'Rescate en masa',
       'MASS_PRISONER_ACTION_RELEASE': 'Liberación en masa', 'MASS_PRISONER_ACTION_EXECUTE': 'Ejecución en masa',
       'MASS_PRISONER_ACTION_RANSOM_ACCEPT': 'Rescatar', 'MASS_PRISONER_ACTION_RELEASE_ACCEPT': 'Liberar',
       'MASS_PRISONER_ACTION_EXECUTE_ACCEPT': 'Ejecutar', 'PRISON_EMPTY': 'Tus mazmorras no contienen prisioneros importantes',
       'PRISON_INTERACTIONS_BUTTON_TOOLTIP': 'Mostrar todas las interacciones de prisión', 'LOWBORN': 'Plebeyo',
       'NO_CHARACTERS_TO_SELECT': 'No se encontraron personajes válidos', 'CHARACTER_FINDER_FILTER_SET': 'Hay filtros cambiados'}


class PrisonTests(unittest.TestCase):
    CONTEXTS = {'CourtWindow.GetCourt.GetList': 'CharacterListItem', 'CourtWindow.GetPrisoners.GetList': 'CharacterListItem',
                'CharacterListItem.GetTraits': 'Trait', "GetNullCharacterDataModel('(int32)2')": 'Character', pr.NO_CHILDREN: 'Character'}

    def setUp(self):
        self.opened, self.log = [], []
        owner = Obj(Custom=lambda key: {'GetCourtierPlural': 'cortesanos', 'GetCourtPositionPlural': 'puestos'}[key], GetEmployedCourtPositions=[])
        self.list = []
        self.prisoners = Obj(GetList=self.list, GetTotalNumber=0, NumberOfShownCharacters=0, IsAllDefault=True, IsBuildingList=False)
        self.allowed = {'ransom': False, 'release': True, 'execute': True}
        self.window = Obj(IsShowPositions=False, IsShowCourt=False, IsShowPrison=True, GetCourtOwner=owner, GetPrisoners=self.prisoners,
                          GetCourt=Obj(GetList=[], IsBuildingList=False, GetTotalNumber=0, NumberOfShownCharacters=0, IsAllDefault=True),
                          AccessCourtPositionWindow=Obj(GetCourtOrCouncilPositionItems=[], GetDeniedCourtPositions=[], HasEmployedPositions=False),
                          CanDoMassPrisonerAction=lambda key: self.allowed[key], GetMassPrisonerActionTooltip=lambda key: f'Tooltip masivo {key}',
                          MassPrisonerAction=lambda key: self.log.append(('mass', key)))
        self.h = harness(self, ct, self.CONTEXTS, {'CharacterListItem.GetCharacter': 'Character'}, CourtWindow=self.window,
                         IsDataModelEmpty=lambda model: not model, ObjectsEqual=lambda a, b: a is b,
                         GetNullCharacterDataModel=lambda n: [None] * min(5, number(n)),
                         ToggleFilteredCharacterInteractionMenu=lambda who, category: self.log.append((who.GetUINameNoTooltip, category)),
                         **environment(('court_window',), self.opened, Localize=lambda key: LOC.get(key, key), GetPlayer=player(
                             GetPlayerHeir=person('Otro', 99), GetHouse=Obj(IsValid=False), IsIndependentRuler=True)))

    def prisoner(self, name, ident, traits=(), can=(False, True, True), **values):
        base = dict(IsImprisoned=True, GetImprisonedBy=Obj(GetUINameNoTooltip='Murchad'), GetOpinionOf=lambda other: -25,
                    GetRelationToString=lambda other: '', GetRelationToStringExtended=lambda other: '', HasInspiration=False,
                    HasCompletedAnInspiration=False, UsesObedience=False, IsPlayer=False, IsOtherPlayer=False, GetOverlord=None,
                    IsObedientTo=lambda other: False, IsAwayFromHome=False, IsFavoriteChildOf=lambda other: False,
                    MakeScope=Obj(Var=lambda key: Obj(GetValue=0)))
        entry = item(courtier(name, ident, **{**base, **values}), traits)
        flags = {'can_' + key: value for key, value in zip(('ransom', 'release', 'execute'), can)}
        flags['is_mass_action_locked'] = False

        def click(key):
            self.log.append((name, key))
            if key == 'mass_action_lock':
                flags['is_mass_action_locked'] = not flags['is_mass_action_locked']
        entry.GetText = lambda key: {'tooltip': 'En arresto domiciliario', 'imprisoned_time': 'En prisión durante 2 días'}.get(key, f'Texto {key}')
        entry.GetBool, entry.OnClick = flags.__getitem__, click
        return entry

    def fill(self, *names, **values):
        self.list[:] = [self.prisoner(name, n, **values) for n, name in enumerate(names, 1)]
        self.count()

    def count(self, total=None):
        self.prisoners.NumberOfShownCharacters = len(self.list)
        self.prisoners.GetTotalNumber = len(self.list) if total is None else total

    def speak(self, shortcut=None, **modifiers):
        """Como speak, pero deja trabajar al lector de rasgos hasta que la línea se publica."""
        if shortcut:
            self.h.press(shortcut, **modifiers)
        for _ in range(4):
            published = self.h.publish()
            if published:
                self.beat()
                return published.speech
            for stage in ('_reset', '_row', '_complete'):
                for block, context in self.h.live():
                    for state in block.children:
                        if state.kind == 'state' and (state.get('name') or '') == pr.TRAIT_PREFIX + stage:
                            self.h.execute(state, **context)
        return None

    def beat(self):
        """Los estados que anotan quién ocupa la fila del cursor: _show, al hacerse visible su contenedor."""
        for block, context in self.h.live():
            names = [b.get('name') or '' for b in block.children if b.kind == 'state']
            if any(name.endswith(('_noted', '_who')) for name in names):
                self.h.execute(next(b for b in block.children if b.get('name') == '_show'), **context)

    def test_a_card_reads_everything_the_window_draws(self):
        """La captura del jugador: Paltoi, con el rescate apagado en su tarjeta y en las acciones masivas."""
        self.fill('Paltoi')
        self.h.claim()
        self.assertEqual(self.speak(), 'Pestaña Prisioneros 1. Paltoi, En arresto domiciliario, En prisión durante 2 días, opinión -25.')
        # El retrato va en Mayús+V, con el desglose de la opinión y quién lo tiene preso.
        self.assertEqual(self.speak('_shift_v', IsShiftDown=True), 'Opinión sobre ti: Amistad +10. Encarcelado por Murchad.')
        lines = [self.speak('_down') for _ in range(7)]
        self.assertEqual(lines, ['Rescatar Paltoi, no disponible.', 'Liberar Paltoi. Ctrl+Intro.', 'Ejecutar Paltoi. Ctrl+Intro.',
                                 'Mostrar todas las interacciones de prisión. Intro.', 'Rescate en masa, no disponible.',
                                 'Liberación en masa. Ctrl+Intro o Alt+2.', 'Ejecución en masa. Ctrl+Intro o Alt+3.'])
        self.assertEqual(self.speak('_up'), 'Liberación en masa. Ctrl+Intro o Alt+2.')
        self.assertEqual(self.speak('_shift_v', IsShiftDown=True), 'Tooltip masivo release')

    def test_portrait_icons_relation_and_crown(self):
        self.fill('Paltoi', GetRelationToString=lambda other: 'Tu rival', HasLandedTitles=True, IsAwayFromHome=True,
                  PlayerHasHooksOrHookableSecrets=True, HookTooltip='Anzuelo débil', GetPrimaryTitle=Obj(GetNameNoTooltip='Condado de Sligo'),
                  MakeScope=Obj(Var=lambda key: Obj(GetValue=1)))
        self.h.claim()
        self.assertEqual(self.speak(), 'Pestaña Prisioneros 1. Paltoi, En arresto domiciliario, En prisión durante 2 días, Tu rival, '
                                       'opinión -25, con ganchos, con tierras, fuera de casa, personaje histórico.')
        detail = self.speak('_shift_v', IsShiftDown=True)
        for part in ('Anzuelo débil', 'Condado de Sligo', 'Está fuera de casa.', 'Personaje histórico.'):
            self.assertIn(part, detail)

    def test_buttons_act_with_control_enter_or_say_why_not(self):
        self.fill('Paltoi')
        h = self.h
        h.claim()
        self.speak()
        self.speak('_down')
        h.press('_ctrl_return', IsCtrlDown=True)
        self.assertEqual((h.announce(), self.log), ('Texto ransom_tooltip.', []))
        self.assertEqual(self.speak('_shift_v', IsShiftDown=True), 'Texto ransom_tooltip')
        for line in ('Liberar', 'Ejecutar'):
            self.assertTrue(self.speak('_down').startswith(line))
            h.press('_ctrl_return', IsCtrlDown=True)
            self.assertEqual(h.announce(), f'{line} Paltoi.')      # aunque el juego no abra nada ni quite al preso
        self.assertEqual(self.log, [('Paltoi', 'release'), ('Paltoi', 'execute')])
        self.speak('_down')
        h.press('confirm')
        self.assertEqual(self.log[-1], ('Paltoi', 'interaction_category_prison'))
        self.speak('_down')
        h.press('_ctrl_return', IsCtrlDown=True)
        self.assertEqual(h.announce(), 'Tooltip masivo ransom.')
        self.speak('_down')
        h.press('_ctrl_return', IsCtrlDown=True)
        self.assertEqual((self.log[-1], h.announce()), (('mass', 'release'), 'Liberación en masa.'))

    def test_plain_enter_never_releases_or_executes(self):
        rows = {a.key: a for a in pr.ACTIONS}
        for key in ('ransom', 'release', 'execute'):
            self.assertIsNone(rows[key].intro, key)
            self.assertIsNone(rows[key].person, key)

    def test_enter_on_the_name_opens_the_sheet_and_control_arrows_jump(self):
        self.fill('Paltoi', 'Sven')
        self.h.claim()
        self.speak()
        self.h.press('confirm')
        self.assertEqual(self.opened, [1])
        self.assertTrue(self.speak('_ctrl_down', IsCtrlDown=True).startswith('Sven, '))
        self.speak('_down')
        self.assertTrue(self.speak('_ctrl_up', IsCtrlDown=True).startswith('Sven, '))
        self.assertTrue(self.speak('_ctrl_up', IsCtrlDown=True).startswith('Paltoi, '))
        self.assertEqual(self.speak('_down'), 'Rescatar Paltoi, no disponible.')
        self.assertTrue(self.speak('_ctrl_down', IsCtrlDown=True).startswith('Sven, '))

    def test_a_prisoner_who_leaves_does_not_silence_the_arrows(self):
        """El único preso liberado, y uno de dos: la fila enfocada ya no existe o es de otra persona."""
        self.fill('Paltoi', 'Sven')
        self.h.claim()
        self.speak()
        self.speak('_ctrl_down', IsCtrlDown=True)
        self.speak('_down')
        self.speak('_down')
        self.list.pop(1)
        self.count()
        self.h.settle()
        self.assertEqual(self.speak(), 'Prisioneros 1. Paltoi, En arresto domiciliario, En prisión durante 2 días, opinión -25.')
        self.assertEqual(self.speak('_down'), 'Rescatar Paltoi, no disponible.')
        self.list.clear()
        self.count()
        self.h.settle()
        self.assertEqual(self.speak(), 'Prisioneros 0. Tus mazmorras no contienen prisioneros importantes.')

    def test_another_prisoner_in_the_same_row_is_read_before_any_key_acts(self):
        """El orden cambia con el mismo número de presos y el cursor en «Ejecutar»: vuelve al nombre, que se lee."""
        self.fill('Paltoi', 'Sven')
        self.h.claim()
        self.speak()
        for _ in range(3):
            line = self.speak('_down')
        self.assertEqual(line, 'Ejecutar Paltoi. Ctrl+Intro.')
        self.list.reverse()
        self.h.settle()
        self.beat()
        self.assertEqual(self.h.e.values['aac_ct_cursor'], 'prisoner_rows/0')
        self.assertFalse([b for b, c in self.h.live() if b.kind == 'button' and any(p.key == 'shortcut' and p.value == '_ctrl_return' for p in b.properties)
                          and self.h.evaluate(b.get('enabled'), **{**c, 'IsCtrlDown': True, 'IsAltDown': False, 'IsShiftDown': False})])
        self.assertTrue(self.speak().startswith('Sven, '))
        self.assertEqual(self.speak('_down'), 'Rescatar Sven, no disponible.')
        # Llegar a los botones del anterior con Arriba no es un cambio de persona.
        self.speak('_ctrl_down', IsCtrlDown=True)
        self.assertEqual(self.speak('_up'), 'Mostrar todas las interacciones de prisión. Intro.')
        self.beat()
        self.assertEqual(self.h.e.values['aac_ct_cursor'], 'prisoner_rows/0/a7')
        self.assertEqual(self.speak('_up'), 'Ejecutar Sven. Ctrl+Intro.')

    def test_rebuilding_the_list_keeps_the_cursor(self):
        """Al rehacer la lista pasa por cero sin que salga nadie."""
        self.fill('Paltoi', 'Sven')
        self.h.claim()
        self.speak()
        self.speak('_ctrl_down', IsCtrlDown=True)
        held = self.h.e.values['aac_ct_cursor']
        everyone = list(self.list)
        watched = self.h.e.values['aac_ct_jump0']
        self.prisoners.IsBuildingList = True
        self.list.clear()
        self.h.settle()
        self.assertEqual(self.h.e.values['aac_ct_jump0'], watched)
        self.list[:] = everyone
        self.prisoners.IsBuildingList = False
        self.h.settle()
        self.assertEqual(self.h.e.values['aac_ct_jump0_go'], '')
        self.assertEqual(self.h.e.values['aac_ct_cursor'], held)

    def test_the_count_does_not_move_the_cursor_of_another_tab(self):
        self.fill('Paltoi')
        self.window.IsShowPrison, self.window.IsShowPositions = False, True
        self.h.claim()
        self.speak()
        cursor = self.h.e.values['aac_ct_cursor']
        self.fill('Paltoi', 'Sven')
        self.h.settle()
        self.assertEqual((self.h.e.values['aac_ct_cursor'], self.h.e.values['aac_ct_cat']), (cursor, 'positions'))

    def test_more_than_four_prisoners_use_the_long_layout(self):
        names = [f'Preso {n}' for n in range(1, 6)]
        self.fill(*names, traits=[trait('Valiente', 'Pierde menos estrés')])
        self.list[1].GetCharacter.HasDynasty = False
        self.h.claim()
        self.assertEqual(self.speak(), 'Pestaña Prisioneros 5. Preso 1, 28 años, En arresto domiciliario, En prisión durante 2 días, opinión -25.')
        self.assertEqual(self.speak('_down'), 'Diplomacia 10, Marcial 8, Administración 19, Intriga 1, Saber 10.')
        self.assertEqual(self.speak('_down'), 'Casa Carthaigh. Rasgos: Valiente. Fe: católica. Cultura: irlandesa.')
        self.assertTrue(self.speak('_shift_v', IsShiftDown=True).startswith('Carthaigh. Rasgos: Valiente. Pierde menos estrés'))
        self.h.press('confirm')
        self.assertEqual(self.opened, [1])
        self.assertEqual(self.speak('_down'), 'Dentro de las acciones masivas. Intro: cambiar.')
        self.h.press('confirm')
        self.assertEqual((self.h.announce(), self.log), ('Fuera de las acciones masivas.', [('Preso 1', 'mass_action_lock')]))
        self.assertEqual(self.speak('_alt_v', IsAltDown=True), 'Fuera de las acciones masivas. Intro: cambiar.')
        self.assertEqual(self.speak('_down'), 'Rescatar Preso 1, no disponible.')
        # El segundo no tiene dinastía: su línea de la casa es la de plebeyo, también al volver desde abajo.
        self.speak('_ctrl_down', IsCtrlDown=True)
        self.speak('_down')
        self.assertEqual(self.speak('_down'), 'Plebeyo. Rasgos: Valiente. Fe: católica. Cultura: irlandesa.')
        self.speak('_down')
        self.assertEqual(self.speak('_up'), 'Plebeyo. Rasgos: Valiente. Fe: católica. Cultura: irlandesa.')
        self.assertEqual(self.speak('_end'), 'Prisioneros: 5.')

    def test_filters_of_the_long_layout(self):
        self.fill(*(f'Preso {n}' for n in range(1, 6)))
        keys = [c.key for c in ct.CATEGORIES]
        category = ct.CATEGORIES[keys.index('prisoners_sort')]
        self.assertEqual((keys[-2:], category.tab), (['prisoners', 'prisoners_sort'], 'prison'))
        self.assertTrue(self.h.evaluate(category.available))
        # Los filtros dejan la lista vacía: se dice, y el recuento avisa.
        self.list.clear()
        self.count(5)
        self.prisoners.IsAllDefault = False
        self.h.claim()
        self.assertEqual(self.speak(), 'Pestaña Prisioneros 5. No se encontraron personajes válidos.')
        self.assertEqual(self.speak('_end'), 'Prisioneros: 0 de 5. Hay filtros cambiados.')
        self.count(4)
        self.assertFalse(self.h.evaluate(category.available))

    def test_filters_are_the_ones_of_the_prison_panel(self):
        source = (GAME / ct.SOURCE).read_text(encoding='utf-8-sig')
        panel = source[source.index('datacontext = "[CourtWindow.GetPrisoners]"\n\t\tblockoverride "addition_filter"'):source.index('types PrisonTypes')]
        import re
        self.assertEqual(tuple(re.findall(r"GetFilter\('(\w+)'\)", panel)), pr.FILTERS)

    def test_prison_sort_dropdown_mirrors_its_criterion(self):
        source, lists = ((GAME / name).read_text(encoding='utf-8-sig') for name in (ct.SOURCE, ct.LISTS))
        adapted = ct.adapt_window(source, 'test', lists)
        used = [b for b in parse(adapted).descendants() if b.kind == ct.PRISON_SORT]
        self.assertEqual(len(used), 1)
        self.assertEqual((used[0].parent.kind, used[0].get('name')), ('"sort_dropdown"', None))
        self.assertEqual(adapted.count(f'name = {ct.PRISON_CRITERION} '), 1)
        # El tipo conserva el nombre por el que el juego lo llena.
        self.assertEqual(adapted.count('name = "sort_options"'), 2)

    def test_native_mass_keys_are_still_announced(self):
        h = self.h
        self.fill('Paltoi')
        h.claim()
        source = ct.SHEET.announce_native((GAME / ct.SOURCE).read_text(encoding='utf-8-sig'), GUI, BINDINGS)
        execute = next(b for b in parse(source).descendants()
                       if any(p.key == 'onclick' and p.value == "[CourtWindow.MassPrisonerAction('execute')]" for p in b.properties))
        self.assertIn("aac_campaign_focus', 'character'", execute.get('enabled'))
        h.execute(execute, 'onclick')
        self.assertEqual(self.log, [('mass', 'execute')])
        self.assertEqual(h.announce(), 'Ejecución en masa.')


if __name__ == '__main__':
    unittest.main()
