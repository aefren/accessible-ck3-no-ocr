"""0.7.4: Pestes (epidemics, AACEP1): lista con secciones plegables, ficha en filas y detalle de la lupa.

0.26.0: el pie con el médico personal (court_position_footer), el lugar del brote como enlace y el nombre de la ventana al abrirla.
"""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'companion'), str(ROOT / 'tests')]
from build_mod import GAME  # noqa: E402
import campaign_sheets  # noqa: E402
import court_position_footer as footer  # noqa: E402
import epidemics_sheet as ep  # noqa: E402
from gui_source import parse  # noqa: E402
from sheet_engine import key_bindings  # noqa: E402
from sheet_harness import Obj, number  # noqa: E402
from test_main_tab_sheets import LOC, SESSION, environment, harness, person, player, with_toggle  # noqa: E402

GUI = GAME / 'game/gui'
BINDINGS = key_bindings((GUI / 'shortcuts.shortcuts').read_text(encoding='utf-8-sig'))
TEXTS = {'EPIDEMICS_TITLE': 'Pestes', 'EPIDEMICS_IN_OWN_REALM': 'Pestes del señorío', 'EPIDEMICS_NEARBY': 'Pestes cercanas',
         'EPIDEMICS_REST_OF_WORLD': 'Pestes mundiales', 'EPIDEMICS_IN_OWN_REALM_EMPTY': 'No hay pestes en tu señorío',
         'AFFECTING_MODIFIERS_LABEL': 'Modificadores afectados:', 'game_concept_fatalities': 'Fallecidos',
         'game_concept_fatalities_desc': 'Personajes que han perecido', 'EPIDEMIC_MODIFIER_HEADING_REALM': 'Modificadores del señorío',
         'PROVINCE_AND_COUNTY_MODIFIERS': 'Modificadores de baronía y condado', 'OPEN_EPIDEMIC_DETAIL': 'Ver peste',
         'EPIDEMIC_GO_TO': 'Ir a la enfermedad', 'EPIDEMIC_BACK_LABEL': 'Volver a Pestes',
         'EPIDEMIC_INFECTION_IN_DOMAIN': 'Infecciones del dominio', 'EPIDEMIC_INFECTION_IN_OWN_REALM': 'Infecciones de señorío',
         'EPIDEMIC_INFECTION_IN_OTHER_REALMS': 'Infecciones mundiales', 'game_concept_infection_rate': 'Índice de infección',
         'game_concept_baronies': 'Baronías', 'game_concept_realm_capital': 'Capital del señorío', 'game_concept_aptitude': 'Aptitud'}
PHYSICIAN = 'court_physician_court_position'


class Window(Obj):
    """EpidemicsWindow: la lupa elige la peste enfocada y Volver la quita."""

    def __getattr__(self, name):
        if name == 'ClearFocusedEpidemic':
            self.log.append('clear')
            self.focused = None
            return None
        if name == 'HasFocusedEpidemic':
            return self.focused is not None
        if name == 'GetFocusedEpidemic':
            return self.focused
        raise AttributeError(f'Atributo no simulado: {name}')


class Epidemic(Obj):
    def __getattr__(self, name):
        if name == 'ZoomCameraTo':
            self.log.append(('zoom', self.GetNameNoTooltip))
            return None
        raise AttributeError(f'Atributo no simulado: {name}')


class Province(Obj):
    def __getattr__(self, name):
        if name == 'ZoomCameraTo':
            self.log.append(('zoom', self.GetNameNoTooltip))
            return None
        raise AttributeError(f'Atributo no simulado: {name}')


class Position(Obj):
    """CourtPosition: la orden de una tarea la alterna."""

    def IsActiveTask(self, task):
        return task in self.active

    def ToggleTaskCmd(self, task):
        return ('toggle', self, task)


class Footer:
    """El puesto de médico en una partida simulada: ocupado o vacante, y el resto de lo que lee su pie."""

    CONTEXTS = {f"GetCourtPositionType('{PHYSICIAN}').GetTasks": 'CourtPositionTaskType', footer.APTITUDE_LIST: 'ValueBreakdown'}
    DATACONTEXTS = {f"GetCourtPositionType('{PHYSICIAN}')": 'CourtPositionType',
                    'GetPlayer.GetFirstEmployedOfType(CourtPositionType.Self)': 'CourtPosition', 'CourtPosition.GetEmployee': 'Character'}

    def __init__(self, log, employed=True, shown=True, can_hire=True, bonuses='Resistencia a la peste: +5\nRealiza tratamientos médicos'):
        def task(name, visible=True):
            return Obj(GetName=name, IsShown=lambda who: visible, GetDescription=f'Descripción de {name}',
                       GetEmployerModifierDescription=lambda position: 'Salud +1', GetEmployerModifierGenericDescription='Salud +0,5',
                       GetOnStartEffectDesc=lambda position: '', GetOnStartEffectGenericDesc='', GetEmployeeModifierDescription='',
                       GetOnEndEffectDesc=lambda position: '', GetOnEndEffectGenericDesc='', GetEmployerCostText=lambda who: '0.12 al mes')
        self.wellness, self.hidden, self.research = task('Cuidar la salud'), task('Oculta', False), task('Investigar')
        self.type = Obj(CalcTriggeredNameNoTooltip=lambda who: 'Médico personal', IsShown=lambda who: shown,
                        CanHirePosition=lambda who: can_hire, GetTasks=[self.wellness, self.hidden, self.research],
                        CalcTriggeredDescription=lambda who: 'Cuida de la corte', GetEmployerModifierDescription='Resistencia a la peste',
                        HasLiegeRequirements=True, GetLiegeRequirementDescriptionText='Ser conde', GetRevokeCostText='',
                        GetEmployerSalaryTextFor=lambda who: '0.12/mes', HasEmployeeRequirements=False,
                        GetEmployeeRequirementDescriptionText='')
        self.doctor = person('Áed ua Canannáin', 7, GetShortUINameNoTooltip='Áed ua Canannáin', GetOpinionOf=lambda other: 65)
        parts = [Obj(GetName='Base', GetValue='1', ShouldShowValue=True), Obj(GetName='Erudición', GetValue='+30', ShouldShowValue=True)]
        self.position = Position(IsValid=employed, GetEmployee=self.doctor if employed else None, GetEmployerSalaryText='0.12/mes',
                                 GetEmployerSalaryBreakdownTooltip='Salario base: 0.12', GetAptitudeText='Regular',
                                 GetAptitudeTooltip=Obj(GetSubValues=parts), GetEmployerBonuses=bonuses, active=[self.wellness],
                                 GetEmployer=Obj(), GetIsValidTaskDesc=lambda task: 'Falta oro')
        self.employed, self.log, self.valid = employed, log, True

    def player(self) -> dict:
        return dict(GetFirstEmployedOfType=lambda kind: self.position, GetCharacterEmployedAs=lambda key: Obj(IsValid=self.employed))

    def environment(self) -> dict:
        def post(command):
            _, position, task = command
            self.log.append(('task', task.GetName))
            position.active = [t for t in position.active if t is not task] if task in position.active else [*position.active, task]
        return dict(GetCourtPositionType=lambda key: {PHYSICIAN: self.type}[key], IsValidCommand=lambda command: self.valid,
                    GetCommandDesc=lambda command: '', PostCommand=post,
                    ShowAppointCourtPositionIfNoEmployee=lambda who, key: self.log.append(('appoint', who, key)))


def level(threshold, province=None, county=None):
    return Obj(GetThreshold=threshold, HasRealmModifier=False, HasProvinceModifier=province is not None,
               HasCountyModifier=county is not None, GetProvinceModifierDesc=province or '', GetCountyModifierDesc=county or '',
               GetRealmModifierDesc='')


class EpidemicsTests(unittest.TestCase):
    CONTEXTS = {'EpidemicsWindow.GetOwnRealmEpidemics': 'Epidemic', 'EpidemicsWindow.GetNearbyEpidemics': 'Epidemic',
                'EpidemicsWindow.GetOtherEpidemics': 'Epidemic', ep.NO_CHILDREN: 'Nobody',
                'Epidemic.GetType.GetInfectionLevels': 'EpidemicInfectionLevel',
                'EpidemicsWindow.GetFocusedEpidemicDomainInfections': 'EpidemicInfectedProvinceItem',
                'EpidemicsWindow.AccessFocusedEpidemicOwnRealmInfections': 'EpidemicInfectedRealm',
                'EpidemicsWindow.AccessFocusedEpidemicInfectedRealms': 'EpidemicInfectedRealm',
                'EpidemicInfectedRealm.GetInfectedProvinces': 'EpidemicInfectedProvinceItem', **Footer.CONTEXTS}
    DATACONTEXTS = {'EpidemicsWindow.GetFocusedEpidemic': 'Epidemic', 'EpidemicInfectedProvinceItem.GetProvince': 'Province',
                    'EpidemicInfectedRealm.GetTitle': 'Title', 'Epidemic.GetStartingOutbreakProvince': 'Province', **Footer.DATACONTEXTS}

    def setUp(self):
        self.log = []
        self.start()

    def start(self, **physician):
        self.footer = Footer(self.log, **physician)
        self.nobody = Obj(GetFaith=Obj())
        trait = Obj(GetNameNoTooltipWithDefault=lambda who: 'Tuberculosis', GetFullDescription=lambda who, rite: 'Tos persistente' if who is self.nobody else 'El jugador tiene tos')
        consumption = Obj(GetName='Tuberculosis', GetTrait=trait, HasRealmModifiers=False, HasProvinceModifiers=True,
                          HasCountyModifiers=False, GetInfectionLevels=[level(10, 'Desarrollo -2'), level(50, 'Desarrollo -3')])
        typhus = Obj(GetName='Tifus', GetTrait=trait, HasRealmModifiers=False, HasProvinceModifiers=False, HasCountyModifiers=False,
                     GetInfectionLevels=[])

        def epidemic(name, kind, where, when, deaths):
            place = Province(GetNameNoTooltip=where, GetEpidemicResistance=3, GetTerrain=Obj(GetNameNoTooltip='Bosque'), log=self.log,
                             GetCounty=Obj(GetTitle=Obj(GetNameNoTooltip='Tír Chonaill')))
            return Epidemic(GetNameNoTooltip=name, GetType=kind, GetIntensityName='Menor', IsValidCheck=True,
                            GetStartingOutbreakProvince=place, GetOutbreakStartDate=Obj(GetString=when),
                            GetTotalCharacterDeaths=deaths, log=self.log)
        self.flu = epidemic('Gripe del humor frío', consumption, 'Ráth Bhoth', '11 enero 870', 0)
        self.tick = epidemic('Tifus de la garrapata', typhus, 'Monastir', '19 julio 869', 13)
        bar = Obj(GetCurrentValue=40, GetNextValue=45, GetMaxValue=80)
        province = Province(GetNameNoTooltip='Ráth Bhoth', IsRealmCapital=True, GetEpidemicResistance=12, log=self.log)
        infected = Obj(GetProvince=province, GetInfectionProgress=bar)
        realm = Obj(GetTitle=Obj(GetNameNoTooltip='Úlster'), GetInfectedProvinces=[infected], GetAverageInfection=40,
                    IsExpanded=False, ToggleExpanded=None)
        self.window = Window(focused=None, log=self.log, GetOwnRealmEpidemics=[], GetNearbyEpidemics=[self.flu],
                             GetOtherEpidemics=[self.tick], GetFocusedAreaHeading='Pestes cercanas',
                             GetFocusedEpidemicDomainInfections=[infected], AccessFocusedEpidemicOwnRealmInfections=[realm],
                             AccessFocusedEpidemicInfectedRealms=[],
                             SelectFocusedEpidemicNearby=lambda index: self.select(self.window.GetNearbyEpidemics, index),
                             SelectFocusedEpidemicInOther=lambda index: self.select(self.window.GetOtherEpidemics, index),
                             SelectFocusedEpidemicInOwnRealm=lambda index: self.select([], index))
        self.opened = []
        env = environment((), self.opened, Localize=lambda key: {**LOC, **TEXTS}.get(key, key), GetPlayer=player(GetRite=Obj(), **self.footer.player()), **self.footer.environment())
        self.h = harness(self, ep, self.CONTEXTS, self.DATACONTEXTS, EpidemicsWindow=self.window,
                         GetNullCharacter=self.nobody, GetNullCharacterDataModel=lambda n: [None] * min(5, number(n)),
                         IsDataModelEmpty=lambda model: not model, DataModelHasItems=lambda model: bool(model),
                         OpenGameViewData=lambda view, data: self.log.append((view, data.GetNameNoTooltip)), **env)
        with_toggle(self.h)
        for var in ('expand_epidemics_realm', 'expand_epidemics_nearby', 'expand_epidemics_world',
                    'expand_epidemic_domain_infections', 'expand_epidemic_realm_infections'):
            self.h.e.values[var] = 'true'
        self.h.e.values['aac_ep_open'] = 'yes'

    def select(self, model, index):
        self.log.append(('select', index))
        self.window.focused = model[index]
        # Lo que copia focus_readers desde el contexto de la peste enfocada (fuera de la hoja simulada).
        self.h.e.values['aac_ep_focus_local'] = 'yes'


    def test_list_reads_sections_and_each_card_line_in_the_order_of_the_window(self):
        h = self.h
        h.claim()
        self.assertEqual(h.speak(), 'Pestes. Pestes del señorío.')
        self.assertEqual(h.speak('_down'), 'No hay pestes en tu señorío.')
        self.assertEqual(h.speak('_down'), 'Pestes cercanas.')
        self.assertEqual(h.speak('_down'), 'Gripe del humor frío, Tuberculosis, Menor.')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True), 'Tuberculosis. Tos persistente. Intro: Ver peste')
        self.assertEqual(h.speak('_down'), 'El brote comenzó el Ráth Bhoth.')
        self.assertEqual(h.speak('_down'), 'El 11 enero 870.')
        self.assertEqual(h.speak('_down'), 'Fallecidos: 0.')
        self.assertEqual(h.speak('_down'), 'Modificadores afectados:')
        self.assertEqual(h.speak('_down'), 'Tuberculosis.')
        # Sin modificadores del señorío: esa fila no existe.
        self.assertEqual(h.speak('_down'), 'Modificadores de baronía y condado.')
        self.assertEqual(h.speak('_down'), 'Pestes mundiales.')
        self.assertEqual(h.speak('_down'), 'Tifus de la garrapata, Tifus, Menor.')
        self.assertEqual(h.speak('_down'), 'El brote comenzó el Monastir.')
        self.assertEqual(h.speak('_up'), 'Tifus de la garrapata, Tifus, Menor.')
        self.assertEqual(h.speak('_up'), 'Pestes mundiales.')
        self.assertEqual(h.speak('_up'), 'Modificadores de baronía y condado.')

    def test_intro_folds_a_section_with_the_game_variable(self):
        h = self.h
        h.claim()
        h.speak('_down')
        h.speak('_down')
        h.press('confirm')
        self.assertEqual(h.announce(), 'Plegado.')
        self.assertNotIn('expand_epidemics_nearby', h.e.values)
        self.assertEqual(h.speak('_alt_v', IsAltDown=True), 'Pestes cercanas, plegado.')
        self.assertEqual(h.speak('_down'), 'Pestes mundiales.')
        h.speak('_up')
        h.press('confirm')
        self.assertEqual(h.announce(), 'Desplegado.')
        self.assertEqual(h.speak('_down'), 'Gripe del humor frío, Tuberculosis, Menor.')

    def test_magnifier_opens_the_detail_and_back_returns_to_the_list(self):
        h = self.h
        h.claim()
        for _ in range(3):
            h.speak('_down')
        h.press('confirm')
        self.assertEqual(self.log, [('zoom', 'Gripe del humor frío'), ('select', 0)])
        self.assertIsNone(h.announce())
        h.settle()
        # 0.26.0: en la lista esa sección se llama igual; el encabezado del detalle dice la peste.
        self.assertEqual(h.speak(), 'Pestes cercanas: Gripe del humor frío.')
        self.assertEqual(h.speak('_up'), 'Volver a Pestes.')
        self.assertEqual(h.speak('_up'), 'Ir a la enfermedad.')
        h.speak('_down')
        h.speak('_down')
        self.assertEqual(h.speak('_down'), 'Gripe del humor frío, Tuberculosis, Menor.')
        self.assertEqual(h.speak('_down'), 'El brote comenzó el Ráth Bhoth.')
        for _ in range(5):
            h.speak('_down')
        self.assertEqual(h.speak('_down'), 'Infecciones del dominio.')
        self.assertEqual(h.speak('_down'), 'Ráth Bhoth, Capital del señorío, Índice de infección 40%.')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True),
                         'Índice de infección en Ráth Bhoth: 40%. Índice de infección mañana: 45%. Infección máxima: 80%. '
                         'Resistencia a la peste: 12. REALM_CAPITAL_TOOLTIP')
        h.press('confirm')
        self.assertEqual(self.log[-2:], [('holding_view', 'Ráth Bhoth'), ('zoom', 'Ráth Bhoth')])
        self.assertEqual(h.speak('_down'), 'Infecciones de señorío.')
        self.assertEqual(h.speak('_down'), 'Úlster. Baronías infectadas: 1, índice de infección medio: 40%.')
        # Volver: la lista vuelve a leerse desde su primera sección.
        for _ in range(12):
            h.speak('_up')
        self.assertEqual(h.speak(), None)
        h.press('_up')
        self.assertEqual(h.speak('_down'), 'Volver a Pestes.')
        h.press('confirm')
        self.assertIn('clear', self.log)
        self.assertEqual(h.announce(), 'Volver a Pestes.')
        h.settle()
        self.assertEqual(h.speak(), 'Pestes del señorío.')

    def test_the_outbreak_place_opens_its_barony_from_the_list_and_from_the_detail(self):
        # Sesión 8e5c2f2e: en pantalla es un enlace; Intro no hacía nada y Mayús+V decía «Sin información adicional».
        h = self.h
        h.claim()
        for _ in range(4):
            h.speak('_down')
        detail = ('Ráth Bhoth. Condado: Tír Chonaill. Terreno: Bosque. Resistencia a la peste: 3. Intro: abrir la vista de la baronía')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True), detail)
        h.press('confirm')
        self.assertEqual(self.log, [('holding_view', 'Ráth Bhoth'), ('zoom', 'Ráth Bhoth')])
        h.speak('_up')
        h.press('confirm')
        h.settle()
        h.speak()
        h.speak('_down')
        self.assertEqual(h.speak('_down'), 'El brote comenzó el Ráth Bhoth.')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True), detail)
        self.log.clear()
        h.press('confirm')
        self.assertEqual(self.log, [('holding_view', 'Ráth Bhoth'), ('zoom', 'Ráth Bhoth')])

    def read_aptitude(self):
        """Un pase del lector del desglose de la aptitud, que cuelga de la ventana y no de la hoja."""
        tree = parse(ep.PHYSICIAN.readers(ep.SHEET))
        for stage in ('_reset', '_row', '_complete'):
            for top in tree.children:
                for block, context in self.h.walk(top, {}):
                    for state in block.children:
                        if state.kind == 'state' and state.get('name') == ep.PHYSICIAN.reader + stage:
                            self.h.execute(state, **context)

    def test_the_personal_physician_at_the_foot_of_the_window(self):
        h = self.h
        h.claim()
        h.speak()
        self.assertEqual(h.speak('_end'), 'Tarea: Investigar, inactiva.')
        # La tarea que el juego no enseña se salta.
        self.assertEqual(h.speak('_up'), 'Tarea: Cuidar la salud, activa.')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True),
                         'Cuidar la salud. Efecto sobre el señor: Salud +1. Coste: 0.12 al mes. Descripción de Cuidar la salud')
        self.assertEqual(h.speak('_up'), 'Resistencia a la peste: +5\nRealiza tratamientos médicos.')
        self.assertEqual(h.speak('_up'), 'Aptitud: Regular.')
        self.read_aptitude()
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True).replace('\n', '. '),
                         'Aptitud: Regular. Efecto sobre el señor: Resistencia a la peste: +5. Realiza tratamientos médicos. '
                         'Base: 1. Erudición: +30')
        self.assertEqual(h.speak('_up'), 'Salario: 0.12/mes.')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True), 'Salario base: 0.12')
        self.assertEqual(h.speak('_up'), 'Médico personal: Áed ua Canannáin, opinión +65.')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True),
                         'Cuida de la corte. Efecto sobre el señor: Resistencia a la peste. Requisitos del señor: Ser conde. Salario: 0.12/mes')
        h.press('confirm')
        self.assertEqual(self.opened, [7])

    def test_intro_on_a_task_toggles_it_or_says_why_not(self):
        h = self.h
        h.claim()
        h.speak()
        h.speak('_end')
        h.press('confirm')
        self.assertEqual(self.log, [('task', 'Investigar')])
        self.assertEqual(h.announce(), 'Activada: Investigar.')
        self.assertEqual(h.speak('_alt_v', IsAltDown=True), 'Tarea: Investigar, activa.')
        self.footer.valid = False
        h.press('confirm')
        self.assertEqual(h.announce(), 'No disponible. Falta oro.')
        self.assertEqual(len(self.log), 1)

    def test_vacant_physician_offers_the_appointment_when_the_post_can_be_filled(self):
        self.start(employed=False)
        h = self.h
        h.claim()
        h.speak()
        self.assertEqual(h.speak('_end'), 'Tarea: Investigar, no disponible.')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True),
                         'Descripción de Investigar. Efecto sobre el señor: Salud +0,5. Coste: 0.12 al mes')
        h.speak('_up')
        self.assertEqual(h.speak('_up'), 'Médico personal: vacante.')
        h.press('confirm')
        self.assertEqual(self.log, [('appoint', 1, PHYSICIAN)])
        # Sin salario, aptitud ni efectos: por encima está la última sección de la lista.
        self.assertEqual(h.speak('_up'), 'Tuberculosis.')
        self.start(employed=False, can_hire=False)
        h = self.h
        h.claim()
        h.speak()
        h.speak('_end')
        h.speak('_up')
        h.speak('_up')
        self.log.clear()
        h.press('confirm')
        self.assertEqual(self.log, [])
        self.assertEqual(h.announce(), 'No disponible. Ser conde.')

    def test_the_footer_is_absent_when_the_game_hides_the_post_and_stays_in_the_detail(self):
        self.start(shown=False)
        h = self.h
        h.claim()
        h.speak()
        self.assertNotIn('Médico', h.speak('_end'))
        self.start()
        h = self.h
        self.window.focused = self.flu
        h.claim()
        self.assertEqual(h.speak(), 'Pestes. Ir a la enfermedad.')
        self.assertEqual(h.speak('_end'), 'Tarea: Investigar, inactiva.')
        for _ in range(4):
            h.speak('_up')
        self.assertEqual(h.speak('_up'), 'Médico personal: Áed ua Canannáin, opinión +65.')
        self.assertEqual(h.speak('_up'), 'Úlster. Baronías infectadas: 1, índice de infección medio: 40%.')

    def read_levels(self):
        """Un pase de los lectores de niveles (list_text): reinicio, cada nivel y cierre."""
        for stage in ('_reset', '_row', '_complete'):
            for block, context in self.h.live():
                for state in block.children:
                    if state.kind == 'state' and (state.get('name') or '') in (ep.REALM_READER + stage, ep.LOCAL_READER + stage):
                        self.h.execute(state, **context)

    def test_shift_v_on_a_modifier_icon_reads_its_tooltip_with_every_infection_level(self):
        h = self.h
        h.claim()
        for _ in range(9):
            h.speak('_down')
        self.assertEqual(h.speak(), None)
        self.assertEqual(h.speak('_alt_v', IsAltDown=True), 'Modificadores de baronía y condado.')
        self.read_levels()
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True),
                         'Modificadores de baronía y condado. Gripe del humor frío, game_concept_epidemic. '
                         'EPIDEMIC_INFECTION_LEVEL_EXPLANATION Por encima del 10%: PROVINCE_MODIFIERS: Desarrollo -2. '
                         'Por encima del 50%: PROVINCE_MODIFIERS: Desarrollo -3')

    def test_registry_generation_and_installer_inventory(self):
        spec = campaign_sheets.spec('epidemics')
        self.assertEqual((spec.prefix, spec.protocol, spec.layer, spec.gui_mode), ('aac_ep_', 'AACEP1', 'maintab', True))
        hud, windows = ep.build(GAME, (GUI / 'hud.gui').read_text(encoding='utf-8-sig'), SESSION, BINDINGS)
        window = parse(windows['gui/window_epidemics.gui'])
        names = {b.get('name') for b in window.descendants()}
        self.assertTrue({'aac_ep_beat', 'aac_epidemics_sheet', 'aac_ep_focus_readers'} <= names)
        self.assertIn('aac_ep_watch', hud)
        common = (ROOT / 'tools/dev-common.ps1').read_text(encoding='utf-8')
        self.assertIn("$script:EpidemicsFiles = @('gui/window_epidemics.gui')", common)


if __name__ == '__main__':
    unittest.main()
