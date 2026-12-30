"""0.26.0: Leyendas (legends, AACLN1): la leyenda impulsada, las semillas, las tres pestañas internas y el cronista."""
from __future__ import annotations

from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'tests')]

import campaign_sheets  # noqa: E402
import court_position_footer as footer  # noqa: E402
import legends_sheet as lg  # noqa: E402
import tutorial_hints  # noqa: E402
from build_mod import GAME  # noqa: E402
from gui_source import parse  # noqa: E402
from test_main_tab_sheets import LOC, SESSION, environment, harness, person, player, with_toggle  # noqa: E402
from test_sheet_engine import Obj  # noqa: E402

CHRONICLER = 'chronicler_court_position'
TEXTS = {**LOC, 'LEGENDS_TITLE': 'Leyendas', 'PROMOTED_LEGEND': 'Impulsar leyenda', 'PROMOTED_OWNED_LEGEND': 'Impulsar leyenda propia',
         'FOCUSED_LEGEND': 'Leyenda seleccionada', 'PROMOTED_LEGEND_EMPTY': 'No estás impulsando una leyenda',
         'PROMOTED_LEGEND_EMPTY_INSTRUCTION': 'Comienza una leyenda de la lista', 'RETURN_TO_PROMOTED_LEGEND_TT': 'Volver a leyenda impulsada',
         'legend_tab_realm': 'Leyendas del señorío', 'legend_tab_distant': 'Leyendas lejanas', 'legend_tab_library': 'Biblioteca de leyendas',
         'legend_tab_seeds': 'Semillas de leyenda', 'LEGEND_SEEDS_EMPTY': 'No tienes semillas de leyenda',
         'NO_REALM_ACTIVE_LEGENDS': 'Ahora mismo no se están formando leyendas en tu señorío',
         'NO_DISTANT_ACTIVE_LEGENDS': 'Todavía no se están formando leyendas fuera de tu señorío',
         'NO_DISTANT_COMPLETED_LEGENDS': 'No sabes que haya leyendas completadas fuera de tu señorío',
         'LEGEND_LIBRARY_INSTRUCTION': 'La biblioteca contiene las leyendas completadas',
         'game_concept_legend_protagonist': 'Protagonista de la leyenda', 'game_concept_legend_promoters': 'Impulsores de leyenda',
         'SUMMARY_LEGEND_IS_COMPLETED': 'Esta leyenda está completada', 'AFFECTING_MODIFIERS_LABEL': 'Modificadores afectados:',
         'OWNER_MODIFIERS': 'Modificadores del propietario', 'LEGEND_PROMOTER_MODIFIERS': 'Modificadores de impulsor',
         'PROVINCE_AND_COUNTY_MODIFIERS': 'Modificadores de baronía y condado', 'PROVINCE_MODIFIERS': 'Modificadores de baronía',
         'COUNTY_MODIFIERS': 'Modificadores condales', 'LEGEND_UPGRADE_LABEL': 'Mejora:', 'LEGEND_MAINTENANCE_LABEL': 'Impulsando:',
         'LEGEND_CREATION_LABEL': 'Creación:', 'game_concept_aptitude': 'Aptitud'}


class Legend(Obj):
    def IsCharacterPromotingLegend(self, who):
        return self.promoting

    def GetUpgradeCostDescription(self, who):
        return 150

    def GetMaintenanceCost(self, who):
        return 2

    def GetImpactModifiers(self, kind):
        return self.modifiers.get(kind, '')

    def HasImpactModifiers(self, kind):
        return kind in self.modifiers

    def __getattr__(self, name):
        if name == 'PanCameraTo':
            self.log.append(('pan', self.GetNameNoTooltip))
            return None
        return super().__getattr__(name)


class Window(Obj):
    def __getattr__(self, name):
        if name == 'ClearFocusedLegend':
            self.focus = self.promoted
            return None
        if name == 'GetFocusedLegend':
            return self.focus
        if name == 'GetPromotedLegend':
            return self.promoted
        return super().__getattr__(name)

    def SetFocusedLegend(self, legend):
        self.log.append(('focus', legend.GetNameNoTooltip))
        self.focus = Obj(GetLegend=legend, GetModifiers=[])


def seed(name: str, possible: bool = True) -> Obj:
    return Obj(GetName=lambda who: name, GetDescription=lambda who: f'Descripción de {name}', GetType=Obj(GetName='Epopeya heroica'),
               GetQualityLevel='Famosa', HasImpactModifiers=lambda kind: kind == 'owner', GetImpactModifiers=lambda kind: 'Prestigio +1',
               GetCreationCost=lambda who: 100, GetMaintenanceCost=lambda who: 1, possible=possible)


class LegendsTests(unittest.TestCase):
    MODELS = ('GetRealmActiveLegends', 'GetRealmCompletedLegends', 'GetDistantActiveLegends', 'GetDistantCompletedLegends', 'GetLibraryLegends')
    CONTEXTS = {**{f'LegendsWindow.{m}': 'LegendItem' for m in MODELS}, 'GetPlayer.GetLegendSeeds': 'LegendSeed',
                'AccessLocalPlayerCachedData.GetTriggeredLegendSeeds': 'TriggeredLegendSeed', 'Legend.GetPromoters': 'Character',
                'LegendItem.GetModifiers': 'ModifierItem', f"GetCourtPositionType('{CHRONICLER}').GetTasks": 'CourtPositionTaskType',
                footer.APTITUDE_LIST: 'ValueBreakdown'}
    DATACONTEXTS = {'LegendsWindow.GetFocusedLegend': 'LegendItem', 'LegendItem.GetLegend': 'Legend',
                    'TriggeredLegendSeed.GetSeed': 'LegendSeed', f"GetCourtPositionType('{CHRONICLER}')": 'CourtPositionType',
                    'GetPlayer.GetFirstEmployedOfType(CourtPositionType.Self)': 'CourtPosition', 'CourtPosition.GetEmployee': 'Character'}

    def setUp(self):
        self.log = []
        self.start()

    def legend(self, name, **values):
        base = dict(GetNameNoTooltip=name, IsValid=True, GetType=Obj(GetName='Epopeya heroica'), GetProtagonist=person('Brian Boru', 40, GetNameNoTooltip='Brian Boru'),
                    GetQualityLevel='Famosa', IsCompleted=False, GetDescription=f'Descripción de {name}', GetCurrentNumProvinces=7,
                    GetOwner=person('Toirdelbach', 41, GetShortUINameNoTooltip='Toirdelbach'), promoting=False, modifiers={}, log=self.log,
                    GetPromoters=[Obj(GetShortUINameNoTooltip='Toirdelbach'), Obj(GetShortUINameNoTooltip='Murchad')],
                    GetCreationDate=Obj(GetYear=1066), GetCompletionDate=Obj(GetYear=1081))
        return Legend(**{**base, **values})

    def item(self, legend, *modifiers):
        return Obj(GetLegend=legend, GetModifiers=[Obj(GetName=n, GetStaticModifier=Obj(GetDescWithEffects=d)) for n, d in modifiers])

    def start(self, seeds=(), triggered=(), focus=None, promoted=None, **lists):
        nothing = Obj(GetLegend=Obj(IsValid=False))
        self.window = Window(log=self.log, focus=focus or promoted or nothing, promoted=promoted or nothing,
                             **{m: lists.get(m, []) for m in self.MODELS})
        self.me = player(GetLegendSeeds=list(seeds), StartPromotingLegend=lambda legend: legend, CanCreateLegend=lambda s: s.possible,
                         GetCanCreateLegendDesc=lambda s: 'Falta prestigio', CanCreateTriggeredLegend=lambda s: s.GetSeed.possible,
                         GetCanCreateTriggeredLegendDesc=lambda s: 'Falta oro', GetCharacterEmployedAs=lambda key: Obj(IsValid=False),
                         GetFirstEmployedOfType=lambda kind: Obj(IsValid=False, GetEmployee=None))
        post = Obj(IsShown=lambda who: True, CalcTriggeredNameNoTooltip=lambda who: 'Cronista de la corte', CanHirePosition=lambda who: True, GetTasks=[],
                   CalcTriggeredDescription=lambda who: 'Escribe leyendas', GetEmployerModifierDescription='', HasLiegeRequirements=False,
                   GetLiegeRequirementDescriptionText='', GetRevokeCostText='', GetEmployerSalaryTextFor=lambda who: '',
                   HasEmployeeRequirements=False, GetEmployeeRequirementDescriptionText='')
        self.opened = []
        env = environment((), self.opened, NOP=None, GetPlayer=self.me, LegendsWindow=self.window, Localize=lambda key: TEXTS.get(key, key),
                          AccessLocalPlayerCachedData=Obj(GetTriggeredLegendSeeds=list(triggered)), GetCourtPositionType=lambda key: {CHRONICLER: post}[key],
                          GetNullCharacterDataModel=lambda count: [], IsDataModelEmpty=lambda model: not model, DataModelHasItems=bool,
                          ObjectsEqual=lambda a, b: a is b, IsValidCommand=lambda legend: legend.joinable if 'joinable' in legend.__dict__ else False,
                          GetCostString=lambda cost: f'{cost} de oro', GetIntervalCostString=lambda cost, every: f'{cost} de oro al mes',
                          ShowAppointCourtPositionIfNoEmployee=lambda who, key: self.log.append(('appoint', key)),
                          ToggleGameViewData=lambda view, what: self.log.append((view, what if isinstance(what, str) else self.name(what))))
        self.h = harness(self, lg, self.CONTEXTS, self.DATACONTEXTS, **env)
        with_toggle(self.h)
        self.h.e.values.update({'aac_ln_open': 'yes', 'realm': 'true'})

    @staticmethod
    def name(what):
        return what.GetNameNoTooltip if isinstance(what, Legend) else what.GetName(None)

    def flags(self):
        """Un latido de las condiciones de la tarjeta y un pase de sus dos lectores (cuelgan de la ventana, no de la hoja)."""
        tree = parse(lg.focus_widgets(lg.SHEET))
        for wanted in (lambda n: n.startswith('aac_ln_focus_flags'), lambda n: n.endswith('_reset'), lambda n: n.endswith('_row'),
                       lambda n: n.endswith('_complete')):
            for top in tree.children:
                for block, context in self.h.walk(top, {}):
                    for state in block.children:
                        if state.kind == 'state' and wanted(state.get('name') or ''):
                            self.h.execute(state, **context)

    def readers(self):
        """Un pase de los lectores de la leyenda enfocada de una lista."""
        tree = parse(lg.SHEET.window_widgets(SESSION))
        for stage in ('_reset', '_row', '_complete'):
            for top in tree.children:
                for block, context in self.h.walk(top, {}):
                    for state in block.children:
                        if state.kind == 'state' and (state.get('name') or '').startswith(lg.LIST_READER) and state.get('name').endswith(stage):
                            self.h.execute(state, **context)

    def test_without_legends_it_reads_what_the_window_shows(self):
        # Captura del jugador (10 de noviembre de 1081): ninguna leyenda impulsada, semillas (0) y en formación (0).
        h = self.h
        h.claim()
        self.assertEqual(h.speak(), 'Leyendas. Impulsar leyenda. No estás impulsando una leyenda.')
        self.assertEqual(h.speak('_down'), 'Comienza una leyenda de la lista.')
        self.assertEqual(h.speak('zoom_in'), 'Leyendas del señorío. Semillas de leyenda (0).')
        self.assertEqual(h.speak('_down'), 'No tienes semillas de leyenda.')
        self.assertEqual(h.speak('_down'), 'Leyendas en formación (0).')
        self.assertEqual(h.speak('_down'), 'Ahora mismo no se están formando leyendas en tu señorío.')
        # «Leyendas completadas» solo existe en el señorío si hay alguna, como en la ventana.
        self.assertEqual(h.speak('_down'), 'Cronista de la corte: vacante.')
        h.press('confirm')
        self.assertEqual(self.log, [('appoint', CHRONICLER)])
        self.assertEqual(h.speak('_down'), 'Leyendas lejanas. Intro o Alt+2: cambiar a esta pestaña.')
        self.assertEqual(h.speak('_down'), 'Biblioteca de leyendas. Intro o Alt+3: cambiar a esta pestaña.')

    def test_the_other_tabs_switch_with_the_native_variables(self):
        h = self.h
        h.claim()
        h.speak()
        h.speak('zoom_in')
        h.speak('_end')
        h.press('confirm')
        self.assertEqual({k for k in lg.NAMES if h.e.values.get(k)}, {'library'})
        h.settle()
        self.assertEqual(h.speak(), 'Pestaña Biblioteca de leyendas. La biblioteca contiene las leyendas completadas.')
        h.speak('_end')
        h.press('confirm')
        h.settle()
        self.assertEqual(h.speak(), 'Pestaña Leyendas lejanas. Leyendas en formación (0).')
        self.assertEqual(h.speak('_down'), 'Todavía no se están formando leyendas fuera de tu señorío.')
        self.assertEqual(h.speak('_down'), 'Leyendas completadas (0).')
        self.assertEqual(h.speak('_down'), 'No sabes que haya leyendas completadas fuera de tu señorío.')

    def test_a_seed_reads_its_card_and_enter_starts_it_or_says_why_not(self):
        self.start(seeds=[seed('La saga de Brian')], triggered=[Obj(GetName=lambda who: 'El rey perdido', GetDescription=lambda who: 'Un rey', GetSeed=seed('x', False))])
        h = self.h
        h.claim()
        h.speak()
        self.assertEqual(h.speak('zoom_in'), 'Leyendas del señorío. Semillas de leyenda (2).')
        self.assertEqual(h.speak('_down'), 'La saga de Brian, Epopeya heroica, Famosa.')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True), 'Descripción de La saga de Brian. Intro: empezar esta leyenda')
        h.press('confirm')
        self.assertEqual(self.log, [('legend_creation', 'La saga de Brian')])
        self.assertEqual(h.announce(), 'Creación de la leyenda: lectura pendiente.')
        self.assertEqual(h.speak('_down'), 'Modificadores del propietario.')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True), 'Modificadores del propietario. Prestigio +1')
        self.assertEqual(h.speak('_down'), 'Creación: 100 de oro.')
        self.assertEqual(h.speak('_down'), 'Impulsando: 1 de oro al mes.')
        self.assertEqual(h.speak('_down'), 'El rey perdido, Epopeya heroica, Famosa.')
        h.press('confirm')
        self.assertEqual(h.announce(), 'No disponible. Falta oro.')
        self.assertEqual(len(self.log), 1)

    def test_a_forming_legend_reads_its_card_line_by_line(self):
        saga = self.legend('Saga de Munster', joinable=True, modifiers={'owner': 'Prestigio +2', 'province': 'Impuestos +5%', 'county': 'Control +1'})
        self.start(GetRealmActiveLegends=[self.item(saga, ('Rumor', 'Opinión +5'), ('Fama', 'Prestigio +1'))])
        h = self.h
        h.claim()
        h.speak()
        h.speak('zoom_in')
        h.speak('_down')
        self.assertEqual(h.speak('_down'), 'Leyendas en formación (1).')
        self.assertEqual(h.speak('_down'), 'Saga de Munster, Epopeya heroica sobre Brian Boru, Famosa.')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True),
                         'Descripción de Saga de Munster. Intro: elegirla y abrir su crónica. Ctrl+Intro: elegirla y llevar la cámara a su zona')
        self.assertEqual(h.speak('_down'), 'Protagonista de la leyenda: Brian Boru.')
        self.readers()
        h.press('confirm')
        self.assertEqual(self.opened, [40])
        self.assertEqual(h.speak('_down'), 'Impulsores de leyenda: 2.')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True), 'Impulsores de leyenda: 2. Toirdelbach, Murchad')
        self.assertEqual(h.speak('_down'), 'Difusión en baronías: 7.')
        self.assertEqual(h.speak('_down'), 'Propiedad de: Toirdelbach.')
        h.press('confirm')
        self.assertEqual(self.opened, [40, 41])
        self.assertEqual(h.speak('_down'), 'Modificadores afectados: Rumor, Fama.')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True), 'Modificadores afectados: Rumor: Opinión +5. Fama: Prestigio +1')
        self.assertEqual(h.speak('_down'), 'Modificadores del propietario.')
        self.assertEqual(h.speak('_down'), 'Modificadores de baronía y condado.')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True),
                         'Modificadores de baronía y condado. Modificadores de baronía: Impuestos +5%. Modificadores condales: Control +1')
        # No es suya: sin «Mejora»; puede impulsarla: lo que cuesta.
        self.assertEqual(h.speak('_down'), 'Impulsando: 2 de oro al mes.')
        self.assertEqual(h.speak('_down'), 'Cronista de la corte: vacante.')

    def test_enter_and_ctrl_enter_are_the_two_clicks_of_a_legend(self):
        saga = self.legend('Saga de Munster')
        self.start(GetRealmActiveLegends=[self.item(saga)])
        h = self.h
        h.claim()
        h.speak()
        h.speak('zoom_in')
        for _ in range(3):
            h.speak('_down')
        h.press('confirm')
        self.assertEqual(self.log, [('legend_chronicle', 'Saga de Munster'), ('focus', 'Saga de Munster')])
        self.assertEqual(h.announce(), 'Crónica de la leyenda: lectura pendiente.')
        self.log.clear()
        h.press('_ctrl_return', IsCtrlDown=True)
        self.assertEqual(self.log, [('focus', 'Saga de Munster'), ('pan', 'Saga de Munster')])
        self.assertEqual(h.announce(), 'Cámara en Saga de Munster.')

    def test_the_promoted_legend_is_always_on_top(self):
        mine = self.legend('Mi saga', GetOwner=None, promoting=True)
        self.start(promoted=self.item(mine, ('Rumor', 'Opinión +5')))
        mine.__dict__['GetOwner'] = Obj(Self=self.me, GetShortUINameNoTooltip='Murchad', GetID=1, IsValid=True)
        self.me.__dict__['Self'] = self.me
        h = self.h
        h.claim()
        self.flags()
        self.assertEqual(h.speak(), 'Leyendas. Impulsar leyenda propia: Mi saga, Epopeya heroica sobre Brian Boru, Famosa, la impulsas.')
        lines = [h.speak('_down') for _ in range(8)]
        self.assertEqual(lines, ['Protagonista de la leyenda: Brian Boru.', 'Impulsores de leyenda: 2.', 'Difusión en baronías: 7.', 'Propiedad de: Murchad.',
                                 'Modificadores afectados: Rumor.', 'Mejora: 150 de oro.', 'Impulsando: 2 de oro al mes.',
                                 # Es la impulsada: sin «Volver a leyenda impulsada». Al final se repite la última.
                                 'Impulsando: 2 de oro al mes.'])

    def test_a_selected_legend_offers_the_way_back_to_the_promoted_one(self):
        mine, other = self.legend('Mi saga', promoting=True), self.legend('Otra saga', IsCompleted=True)
        self.start(promoted=self.item(mine), focus=self.item(other))
        h = self.h
        h.claim()
        self.flags()
        self.assertEqual(h.speak(), 'Leyendas. Leyenda seleccionada: Otra saga, Epopeya heroica sobre Brian Boru, Famosa.')
        self.assertEqual([h.speak('_down') for _ in range(5)],
                         ['Protagonista de la leyenda: Brian Boru.', 'Esta leyenda está completada.', 'Difusión en baronías: 7.', 'Modificadores afectados:',
                          'Volver a leyenda impulsada.'])
        h.press('confirm')
        self.assertEqual(h.announce(), 'Volver a leyenda impulsada.')
        self.assertIs(self.window.focus, self.window.promoted)

    def test_completed_legends_are_one_line_with_their_years(self):
        old = self.legend('Cantar de Clontarf', IsCompleted=True)
        self.start(GetRealmCompletedLegends=[self.item(old)], GetLibraryLegends=[self.item(old)])
        h = self.h
        h.claim()
        h.speak()
        h.speak('zoom_in')
        for _ in range(3):
            h.speak('_down')
        self.assertEqual(h.speak('_down'), 'Leyendas completadas (1).')
        self.assertEqual(h.speak('_down'), 'Cantar de Clontarf, Epopeya heroica sobre Brian Boru, Famosa, 1066 - 1081.')
        h.speak('_up')
        h.press('confirm')
        self.assertEqual(h.announce(), 'Plegado.')
        self.assertEqual(h.speak('_down'), 'Cronista de la corte: vacante.')
        for name in lg.NAMES:
            h.e.values.pop(name, None)
        h.e.values['library'] = 'true'
        h.settle()
        self.assertEqual(h.speak(), 'Pestaña Biblioteca de leyendas. Cantar de Clontarf, Epopeya heroica sobre Brian Boru, Famosa, 1066 - 1081.')


class GenerationTests(unittest.TestCase):
    def test_the_real_window_is_recognised_and_adapted(self):
        source = (GAME / lg.SOURCE).read_text(encoding='utf-8-sig')
        adapted = lg.adapt_window(source, SESSION)
        root = next(b for b in parse(adapted).children if b.get('name') == lg.ROOT)
        names = {b.get('name') for b in root.children}
        self.assertLessEqual({'aac_ln_beat', 'aac_ln_focus_readers', 'aac_ln_chronicler_readers', 'aac_legends_sheet'}, names)
        for state in ('_show', '_hide'):
            block = next(b for b in root.children if b.kind == 'state' and b.get('name') == state)
            self.assertIn('aac_ln_open', adapted[block.opening:block.closing])
        with self.assertRaises(ValueError):
            lg.adapt_window(source.replace('GetTriggeredLegendSeeds', 'GetOtherSeeds'), SESSION)

    def test_registration(self):
        order = [s.focus for s in campaign_sheets.layer('maintab')]
        self.assertGreater(order.index('legends'), order.index('epidemics'))
        self.assertEqual(lg.SPEC.protocol, 'AACLN1')
        self.assertEqual(len(lg.VARIABLES), len(set(lg.VARIABLES)))
        self.assertEqual(tutorial_hints.WIDGETS['legends_window'], 'legends')
        footer.check(GAME)


if __name__ == '__main__':
    unittest.main()
