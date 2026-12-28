"""0.16.0: resultado de guerra, asedio, comandante, heredero, buscar vasallo, historia y leyes del título, agentes de conjura,
jurisdicciones tributarias e invitados. Cada prueba recorre la hoja como el jugador y comprueba qué acción nativa se ejecuta."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'companion'), str(ROOT / 'tests')]
from build_mod import GAME  # noqa: E402
import campaign_sheets  # noqa: E402
import commander_sheet as sc  # noqa: E402
import designate_heir_sheet as dh  # noqa: E402
import find_vassal_sheet as fv  # noqa: E402
import guests_sheet as gu  # noqa: E402
import intrigue_sheet as ig  # noqa: E402
import scheme_agent_sheet as sa  # noqa: E402
import siege_sheet as si  # noqa: E402
import tax_sheet as tx  # noqa: E402
import tax_slot_sheet as tc  # noqa: E402
import title_child_sheet as th  # noqa: E402
import war_results_sheet as wr  # noqa: E402
from gui_source import parse  # noqa: E402
from sheet_harness import Obj, SheetHarness, number  # noqa: E402
from test_main_tab_sheets import BINDINGS, SESSION, candidate, environment, listed_candidate, scheme, with_toggle  # noqa: E402

HUD = (GAME / 'game/gui/hud.gui').read_text(encoding='utf-8-sig')
NONE = Obj(IsValid=False)      # un objeto que falta: leer cualquier otra cosa de él es un fallo
NEW = (sc, dh, fv, gu, sa, si, tx, tc, th, wr)
CHARACTER = {'CharacterListItem.GetCharacter': 'Character'}


class Calls(Obj):
    """Contexto con acciones: leer una de `actions` la registra o ejecuta su función; las funciones de `live` se recalculan."""

    def __getattr__(self, name):
        if name in self.__dict__.get('live', {}):
            return self.live[name]()
        action = self.__dict__.get('actions', {}).get(name)
        if action is None:
            raise AttributeError(f'Atributo no simulado: {name}')
        return action() if callable(action) else self.log.append(action)


def listing(items) -> Obj:
    return Obj(GetList=items, IsBuildingList=False, HasItems=bool(items), NumberOfShownCharacters=len(items),
               GetFilter=lambda key: Obj(GetOptions=[]), IsSortingBySkill=lambda n: False)


def ruler(title: str, name: str, ident: int, mine: bool = False) -> Obj:
    return Obj(IsValid=True, IsLocalPlayer=mine, GetNameNoTooltip=name, GetUINameNoTooltip=name, GetID=ident,
               GetPrimaryTitle=Obj(GetNameNoTooltip=title), GetRelationToStringExtended=lambda other: 'Tu rival')


def breakdown(value: str, *rows: tuple[str, str], fixed: float = 0) -> Obj:
    return Obj(GetValue=value, GetFixedPointValue=fixed, GetSubValues=[
        Obj(GetName=n, ShouldShowValue=True, GetValue=v, GetSubValues=[]) for n, v in rows])


class Base(unittest.TestCase):
    module = None
    contexts: dict = {}
    datacontexts: dict = {}

    def setUp(self):
        self.log, self.opened = [], []

    def sheet(self, sheet=None, **env):
        spec, module = self.module.SPEC, self.module
        base = environment((), self.opened, ObjectsEqual=lambda a, b: a is b, StringIsEmpty=lambda v: v == '',
                           DataModelHasItems=bool, Negate_int32=lambda v: -number(v), Negate_CFixedPoint=lambda v: -number(v),
                           Subtract_CFixedPoint=lambda a, b: number(a) - number(b),
                           NotEqualTo_CFixedPoint=lambda a, b: number(a) != number(b),
                           OpenGameViewData=lambda view, value: self.log.append((view, value)),
                           ToggleGameViewData=lambda view, value: self.log.append((view, value)),
                           CloseGameView=lambda view: self.log.append(('cerrar', view)))
        h = SheetHarness(self, sheet or module.SHEET, SESSION, self.contexts, self.datacontexts, environment={**base, **env},
                         decoder={'sheets': {spec.window: campaign_sheets.manifest_entry(spec, module.contract())}})
        with_toggle(h)
        if "HasValue('" in spec.raw:
            h.e.values[spec.prefix + 'open'] = 'yes'
        else:
            h.e.environment['IsGameViewOpen'] = lambda view: view in spec.raw
        h.claim()
        self.assertEqual(h.e.values['aac_campaign_focus'], spec.focus)
        return h

    def read(self, h):
        lines = [h.speak()]
        while (line := h.speak('_down')) is not None and line != lines[-1]:
            lines.append(line)
        return lines

    def go(self, h, start: str) -> str:
        """Baja hasta el primer elemento que empieza así."""
        for _ in range(60):
            line = h.speak('_down')
            if line is None:
                break
            if line.startswith(start):
                return line
        self.fail(f'No se encontró «{start}».')

    def ctrl(self, h):
        h.press('_ctrl_return', IsCtrlDown=True)
        return h.announce()


class WarResultsTests(Base):
    module = wr
    datacontexts = {'WarResultsWindow.GetOpponent': 'Character', 'WarResultsWindow.GetBeneficiary': 'Character'}

    def window(self, **values):
        side = lambda n: Obj(GetBattleLosses=n, GetAttritionLosses=2, GetCharactersLost=1, GetParticipantLossesTooltip='Por ejército',
                             GetCharacterLossesTooltip='Un caballero')
        base = dict(GetOutcome='Victoria', GetWarName='Guerra por Kent', GetStartDate=Obj(GetStringShort='1 ene 1067'),
                    GetEndDate=Obj(GetStringShort='3 mar 1068'), IsPlayerAttacker=True, GetOpponent=ruler('Kent', 'Harold', 9),
                    IsInvalidated=False, GetMessage='Has ganado.', GetSimpleDescription='', GetPlayerSide=side(120), GetOpponentSide=side(300),
                    GetPeaceDescription='Obtienes Kent', HasBeneficiary=False, GetBeneficiary=NONE, HasGWHShare=False, IsSecondaryParticipant=False,
                    IsContributionShareSetup=False, log=self.log, actions={'Dismiss': 'dismiss'})
        return Calls(**{**base, **values})

    def test_reads_in_order_and_ctrl_enter_dismisses(self):
        h = self.sheet(WarResultsWindow=self.window())
        self.assertEqual(self.read(h), [
            'Victoria. Guerra por Kent.', 'Del 1 ene 1067 al 3 mar 1068.', 'Defensor: Harold.', 'Has ganado.',
            'Bajas de tu bando: 120 en batalla, 2 por desgaste, 1 personajes.', 'Bajas del bando rival: 300 en batalla, 2 por desgaste, 1 personajes.',
            'Obtienes Kent.', 'WAR_RESULTS_DISMISS: Ctrl+Intro.'])
        self.assertEqual(self.ctrl(h), 'Resultado de la guerra cerrado.')
        self.assertEqual(self.log, ['dismiss'])

    def test_invalidated_war_without_opponent(self):
        h = self.sheet(WarResultsWindow=self.window(IsInvalidated=True, GetOpponent=NONE))
        lines = self.read(h)
        self.assertIn('WAR_RESULTS_INVALIDATED_DESC.', lines)
        self.assertFalse(any('Kent.' == line[-5:] and line.startswith('Obtienes') for line in lines))


class SiegeTests(Base):
    module = si
    contexts = {'Province.GetLootBreakdownTooltip.GetSubValues': 'ValueBreakdown', 'ValueBreakdown.GetSubValues': 'ValueBreakdown'}
    datacontexts = {'Siege.GetSiegingRealmCharacter': 'Character', 'Province.GetController': 'Character'}

    def make(self, siege=None, **window):
        s = dict(GetName='Asedio de Dover', IsBlocked=False, GetBlockedReasonShort='Batalla', GetBlockedReason='Hay una batalla',
                 IsAssaultInProgress=False, IsPlayerInAttackerSide=True, CalculateAssaultCasualties=30, CalculateAssaultProgress=2.5,
                 HasSiegingRealm=True, GetSiegingRealmCharacter=ruler('Normandía', 'William', 5, True), GetAttackerMen=900, GetDefenderMen=250,
                 FortLevelHasImpact=False, ShowAssaultButton=True, EnableAssaultButton=False, GetAssaultButtonTooltip='Faltan brechas', GetID=3)
        province = Obj(GetController=NONE, GetFortLevel=2, GetFortLevelTooltip='Nivel 2', GetLoot=4,
                       GetLootBreakdownTooltip=breakdown('4', ('Base', '4')), GetTerrain=Obj(GetNameNoTooltip='Colinas', GetEffects='Defensa'),
                       HasWinterLevel=lambda n: False, GetWinterSeverityName='', GetWinterEffectsDesc='', GetCounty=Obj(GetTitle=Obj(GetID=31)))
        w = dict(GetTimeLeftShort='40 días', GetTimeLeft='Hasta mayo', GetSiegeProgressTooltip='12 de 100', GetNumberOfTroopsTooltip='Tropas',
                 GetDailyProgress=1.5, GetDailyProgressTooltip='Base', GetSiegeMachinesCount=0, GetSiegeMachinesRegiments=[], GetSiegePhaseLength='8 días',
                 GetSiegePhaseTooltip='Fase', HasActionHistory=lambda n: False, GetStarvationStateTooltip='Llenos', GetDiseaseStateTooltip='Ninguna',
                 GetBreachStateTooltip='Intactas', HasPlayerOwnedArmies=False, log=self.log,
                 actions={'StartStopAssault': 'assault', 'OpenHoldingView': 'holding', 'Close': 'close'})
        self.siege = Obj(**{**s, **(siege or {})})
        return self.sheet(SiegeWindow=Calls(**{**w, **window}), Siege=self.siege, Province=province)

    def test_reads_without_controller_weapons_or_last_event(self):
        self.assertEqual(self.read(self.make()), [
            'Asedio de Dover. Tiempo restante: 40 días.', 'Progreso: 12 de 100.', 'Sitiador: Normandía, William (tú).',
            'Soldados sitiadores: 900. Guarnición: 250.', 'Progreso diario: 1,5.', 'Sin armas de asedio.', 'Próximo evento de asedio: 8 días.',
            'Suministros: Llenos.', 'Enfermedad: Ninguna.', 'Murallas: Intactas.', 'Nivel de fuerte: 2.', 'Botín: 4. Intro: desplegar el desglose.',
            'Terreno: Colinas.', 'SW_START_ASSAULT. No disponible, Mayús+V lee el motivo.', 'Posesión asediada. Intro: abrirla.', 'Ir allí.',
            'Cerrar: Escape.'])

    def test_assault_only_with_ctrl_enter_and_says_why_not(self):
        h = self.make()
        h.speak()
        self.go(h, 'SW_START_ASSAULT')
        self.assertEqual(self.ctrl(h), 'Faltan brechas.')
        self.assertEqual(self.log, [])
        self.siege.EnableAssaultButton = True
        self.assertEqual(self.ctrl(h), 'Asaltando.')
        self.assertEqual(self.log, ['assault'])

    def test_blocked_siege_and_defender_without_button(self):
        lines = self.read(self.make(dict(IsBlocked=True, IsPlayerInAttackerSide=False)))
        self.assertEqual(lines[0], 'Asedio de Dover. Detenido: Batalla.')
        self.assertFalse(any('ASSAULT' in line for line in lines))

    def test_flag_goes_with_the_native_one(self):
        source = (GAME / si.SOURCE).read_text(encoding='utf-8-sig')
        self.assertEqual(len(si.states(source)), 2)
        self.assertIn("GetVariableSystem.Set('aac_si_open', 'yes')", si.adapt_window(source, SESSION))


class CommanderTests(Base):
    module = sc
    contexts = {f'{sc.LIST}.GetList': 'CharacterListItem'}
    datacontexts = {**CHARACTER, 'CSelectCommanderWindow.GetArmy': 'Army', sc.LIST: 'CharacterSelectionList'}

    def test_ctrl_enter_appoints_and_guest_is_recruited(self):
        advantage = dict(GetInt=lambda key: 14, GetText=lambda key: 'Ventaja 14')
        known = lambda name, ident, guest=False: candidate(
            name, ident, IsKnightInSpecificArmy=lambda army: ident == 7, GetCommanderLeadingOwnAdvantageDesc=lambda p: '',
            IsPlayerInteractionShown=lambda key: guest, OpenPlayerInteraction=lambda key: self.log.append((key, name)))
        items = [listed_candidate(known('Ragnar', 7), self.log, **advantage), listed_candidate(known('Ivar', 8, True), self.log, **advantage),
                 listed_candidate(known('Sven', 9), self.log, IsSelectable=False, **advantage)]
        h = self.sheet(CSelectCommanderWindow=Calls(GetListItems=listing(items), GetArmy=Obj(GetName='Primer ejército'), CanDetachCommander=False,
                                                    log=self.log, actions={'DetachCommander': 'detach'}))
        self.assertEqual(h.speak(), 'Elegir comandante de Primer ejército. Intro: ficha. Ctrl+Intro: nombrar.')
        self.assertEqual(h.speak('_down'), 'Ragnar, 28 años, Cortesano, opinión +5, ventaja 14, campeón de este ejército.')
        self.assertEqual(self.ctrl(h), 'Nombrando comandante: Ragnar.')
        self.assertIn('invitado: Ctrl+Intro lo recluta', h.speak('_down'))
        self.ctrl(h)
        self.assertEqual(self.log, [('character', 'Ragnar'), ('recruit_guest_interaction', 'Ivar')])
        self.assertIn('no disponible', h.speak('_down'))
        self.assertEqual(self.ctrl(h), 'Ventaja 14.')
        self.assertEqual(h.speak('_down'), 'DETACH_COMMANDER. No disponible.')
        self.assertEqual(self.ctrl(h), 'No hay comandante que quitar.')
        self.assertEqual(len(self.log), 2)


class DesignateHeirTests(Base):
    module = dh
    contexts = {f'{dh.LIST}.GetList': 'CharacterListItem'}
    datacontexts = {**CHARACTER, dh.LIST: 'CharacterSelectionList'}

    def test_enter_chooses_and_ctrl_enter_designates(self):
        items = [listed_candidate(candidate('Edgar', 3), self.log), listed_candidate(candidate('Magnus', 4), self.log)]
        window = Calls(GetHeirs=listing(items), CanDesignate=False, GetDesignateTooltip='Elige a alguien', GetCostDescription='Coste: 100',
                       log=self.log, actions={'Designate': 'designate'})
        h = self.sheet(DesignateHeirWindow=window, IsDesignatedHeir=lambda c: c.GetID == 3)
        h.speak()
        self.assertIn('heredero nombrado actual', h.speak('_down'))
        h.press('confirm')
        self.assertEqual((h.announce(), self.log), ('Ya es tu heredero nombrado.', []))
        h.speak('_down')
        h.press('confirm')
        self.assertEqual(self.log, [('character', 'Magnus')])
        h.settle()
        h.announce()
        self.assertEqual(self.ctrl(h), 'Elige a alguien.')
        window.CanDesignate = True
        self.assertEqual(self.ctrl(h), 'Nombrando heredero.')
        self.assertEqual(self.log[-1], 'designate')


class SchemeAgentTests(Base):
    module = sa
    contexts = {f'{sa.LIST}.GetList': 'CharacterListItem'}
    datacontexts = {**CHARACTER, sa.LIST: 'CharacterSelectionList'}

    def test_invite_with_ctrl_enter(self):
        texts = {'acceptance': 'Aceptará', 'acceptance_desc': 'Amistad +20', 'contribution_desc': 'Intriga'}
        items = [listed_candidate(candidate('Ylva', 3), self.log, GetText=texts.__getitem__, GetInt=lambda key: -4)]
        h = self.sheet(PotentialAgentWindow=Obj(GetListItems=listing(items), GetAgentSlotType=Obj(GetNameNoTooltip='Ladrona', GetDesc='Ayuda')))
        self.assertEqual(h.speak(), 'Elegir agente: Ladrona. Intro: ficha. Ctrl+Intro: invitar.')
        self.assertEqual(h.speak('_down'), 'Ylva, 28 años, Cortesano, opinión +5, aportación 4, Aceptará.')
        h.press('confirm')
        self.assertEqual((self.opened, self.log), ([3], []))
        self.assertEqual(self.ctrl(h), 'Invitando a Ylva.')
        self.assertEqual(self.log, [('character', 'Ylva')])


class SchemeSlotsTests(Base):
    module = ig
    contexts = {**{f'IntrigueWindow.Get{g}Schemes.GetSchemes': 'SchemeItem' for g in ig.GROUPS}, 'SchemeItem.GetAgentSlots': 'SchemeAgentSlotItem'}
    datacontexts = {'SchemeAgentSlotItem.GetCharacter': 'Character'}

    def test_slots_under_the_scheme(self):
        kind = Obj(GetSlotType=Obj(GetName='Ladrón', GetDesc='Roba'))
        slot = lambda who, filled: Obj(GetSlot=kind, IsFilled=filled, GetCharacter=who, GetContribution=6, IsExposed=False, RemoveAgent='quitar',
                                       GetContributionDesc='Más éxito', GetContributionBreakdown='Intriga +6')
        item = scheme('Asesinar a Ylva', candidate('Ylva', 8))
        slots = [slot(NONE, False), slot(candidate('Bjorn', 2), True)]
        item.__dict__.update(GetAgentSlots=slots, ShowPotentialAgents=lambda s: self.log.append(('lista', slots.index(s))))
        groups = {f'Get{g}Schemes': Obj(GetSchemes=[item] if g == ig.GROUPS[0] else []) for g in ig.GROUPS}
        h = self.sheet(IntrigueWindow=Calls(IsTabShown=lambda tab: tab == 'schemes', IsAutoAssigningAgents=False, GetKnownSchemes=[], GetMyHooks=[], GetHooksOnMe=[], GetMySecrets=[], GetSecretsKnownToMe=[], log=self.log,
                                            actions={'ToggleAutoAssigningAgents': 'auto'}, **groups),
                       CreateCommandPopup=lambda command: self.log.append(('confirmar', command)), GetGameTimeDurationDays=lambda d: 'días')
        h.speak()
        self.assertEqual(h.speak('_down'), 'Ladrón: vacío. Intro: elegir agente.')
        h.press('confirm')
        self.assertEqual(self.log, [('lista', 0)])
        self.assertEqual(self.ctrl(h), 'Este puesto está vacío.')
        self.assertEqual(h.speak('_down'), 'Ladrón: Bjorn. Aportación: 6. Ctrl+Intro: retirarlo.')
        self.ctrl(h)
        self.assertEqual(self.log[-1], ('confirmar', 'quitar'))
        self.assertEqual(h.speak('_down'), 'Invitar agentes automáticamente: desactivado.')
        h.press('confirm')
        self.assertEqual(self.log[-1], 'auto')


class FindVassalTests(Base):
    module = fv
    contexts = {f'{fv.LIST}.GetList': 'CharacterListItem'}
    datacontexts = {**CHARACTER, fv.LIST: 'CharacterSelectionList'}

    def make(self, county=True, local='Inglesa'):
        mine = Obj(GetNameNoTooltip='Nórdica')
        there = mine if local is None else Obj(GetNameNoTooltip=local)
        title = Calls(GetNameNoTooltip='Condado de Kent', GetKey='c_kent', IsBarony=False, IsCounty=county,
                      GetAutoGrantTitleToLocalRulerDesc='Un local', log=self.log,
                      actions={'CreateHolderForTitle': 'mine', 'CreateLocalHolderForTitle': 'local'})
        if county:
            title.__dict__['GetProvince'] = Obj(GetCulture=there)
        items = [listed_candidate(candidate('Ragnar', 7), self.log)]
        window = Calls(GetTitle=title, GetFindVassalList=listing(items), GetGrantVassalToSameCultureTooltip='De los tuyos', log=self.log,
                       actions={'Close': 'close'})
        env = environment((), self.opened)
        env['GetPlayer'].__dict__['GetCulture'] = mine
        return self.sheet(FindVassalListWindow=window, GetPlayer=env['GetPlayer'])

    def test_enter_grants_and_nobles_need_ctrl_enter(self):
        h = self.make()
        self.assertEqual(h.speak(), 'Conceder Condado de Kent a un personaje. Intro: abrir la concesión.')
        h.speak('_down')
        h.press('confirm')
        self.assertEqual(self.log, [('character', 'Ragnar')])
        self.assertTrue(h.speak('_down').startswith('Crear un noble de tu cultura, Nórdica, y concederle'))
        self.ctrl(h)
        self.assertEqual(self.log[1:], ['mine', 'close'])
        self.assertTrue(h.speak('_down').startswith('Crear un noble de la cultura local, Inglesa'))
        self.ctrl(h)
        self.assertEqual(self.log[3:], ['local', 'close'])

    def test_same_culture_and_duchy_without_province(self):
        lines = self.read(self.make(local=None))
        self.assertEqual(lines[-1], 'La cultura local es la tuya.')
        self.log.clear()
        self.assertEqual(len(self.read(self.make(county=False))), 2)     # un ducado no tiene provincia: no se lee


class TitleChildTests(Base):
    module = th
    contexts = {'TitleHistoryWindow.GetHistory': 'TitleHistory', 'TitleAddLawWindow.GetLawItems': 'LawItem'}
    datacontexts = {'TitleHistory.GetCharacter': 'Character', 'LawItem.GetLaw': 'Law', 'TitleAddLawWindow.GetSelectedLaw': 'Law'}

    def test_history(self):
        entry = lambda date, how, who: Obj(GetDate=Obj(GetString=date), GetTitleTransferName=how, GetCharacter=who)
        history = [entry('1066', 'Conquista', candidate('William', 5, HasDynasty=True, GetDynastyHouseNameNoTooltip='Normandía')),
                   entry('1000', 'Creado', NONE), entry('990', 'Herencia', candidate('Knut', 6, HasDynasty=False, GetDynastyHouseNameNoTooltip=''))]
        window = Calls(GetTitle=Obj(GetKey='k_england', GetNameNoTooltip='Inglaterra'), GetHistory=history, log=self.log, actions={'Close': 'close'})
        h = self.sheet(th.HISTORY_SHEET, TitleHistoryWindow=window)
        self.assertEqual(self.read(h), ['Historia de Inglaterra: 3 cambios.', '1066. William, Conquista. Casa Normandía.', '1000. Sin titular, Creado.',
                                        '990. Knut, Herencia.'])
        h.press('confirm')
        self.assertEqual((self.opened, self.log), ([6], ['close', ('cerrar', 'title_view_window')]))

    def test_add_law(self):
        law = lambda name: Obj(GetNameNoTooltip=name, GetEnactCostForPlayer='500 de prestigio', GetEnactBreakdownForPlayer='Base 500', HasSubName=False, GetSubName='',
                               GetEffectDescription='Votan los duques', GetTitleEnactEffectDescriptionForPlayer=lambda title: '')
        laws = [law('Electiva feudal'), law('Electiva sajona')]
        window = Calls(GetTitle=Obj(GetKey='k_england', GetNameNoTooltip='Inglaterra'), HasSelectedLaw=False, CanSelect=False, GetSelectedLaw=NONE,
                       GetSelectTooltip='Elige una ley', log=self.log, actions={'Select': 'select'})

        def pick(item):
            window.__dict__.update(HasSelectedLaw=True, CanSelect=True, GetSelectedLaw=item.GetLaw)
            item.IsSelected = True
        items = [Calls(GetLaw=one, IsSelected=False) for one in laws]
        for item in items:
            item.__dict__['actions'] = {'OnClick': lambda item=item: pick(item)}
        window.__dict__['GetLawItems'] = items
        h = self.sheet(th.LAW_SHEET, TitleAddLawWindow=window)
        h.speak()
        self.assertEqual(self.ctrl(h), 'Elige una ley.')
        self.assertEqual(h.speak('_down'), 'Electiva feudal. 500 de prestigio.')
        h.press('confirm')
        self.assertEqual(h.announce(), 'Elegida: Electiva feudal.')
        self.assertEqual(self.go(h, 'Efectos'), 'Efectos de Electiva feudal: Votan los duques.')
        self.assertEqual(self.ctrl(h), 'Añadiendo la ley.')
        self.assertEqual(self.log, ['select'])


def slot(name: str, ident: int, collector, **values) -> Obj:
    base = dict(GetName=name, GetID=ident, GetTaxedVassalsAmount=2, GetVassalLimit=5, GetVassalLimitDesc='Límite', CheckObligationCooldown=True,
                GetObligationCooldownDesc='', GetOnFireTaxCollectorDesc='Se enfadará', GetTaxCollector=collector,
                GetObligation=Obj(GetNameNoTooltip='Estándar', GetFlavorDesc='Nada', GetEffectText='Sin cambios'),
                GetTaxSlotType=Obj(GetTaxCollectorAptitudeTextFor=lambda who: 'Buena'))
    return Obj(**{**base, **values})


class TaxTests(Base):
    module = tx
    contexts = {'ManageTaxSlotsWindow.GetTaxSlotItems': 'TaxSlotItem', 'TaxSlotItem.GetTaxBreakdown.GetSubValues': 'ValueBreakdown',
                'ValueBreakdown.GetSubValues': 'ValueBreakdown',
                **{f'{s}.GetSubValues': 'ValueBreakdown' for s in (tx.SLOTS, tx.GOLD, tx.LEVIES)}}
    datacontexts = {'TaxSlotItem.GetTaxSlot': 'TaxSlot', tx.DECISION: 'Decision'}

    def test_summary_slots_and_actions(self):
        item = lambda s: Obj(GetTaxSlot=s, AccessSelf=s.GetName, GetTaxCollector=s.GetTaxCollector, HasTaxCollector=s.GetTaxCollector is not NONE,
                             GetTaxBreakdown=breakdown('3', ('Harold', '2')), GetLevyBreakdown=breakdown('100'))
        window = Calls(GetTaxSlotItems=[item(slot('Oeste', 11, candidate('Bjorn', 6))), item(slot('Este', 12, NONE))],
                       GetLiege=Obj(GetTaxedTaxSlotsCount=1, GetUntaxedJurisdictionCount=1, GetUnassignedVassalsCount=0),
                       GetTotalTaxSlotsBreakdown=breakdown('2', ('Ley', '2')), GetTotalTaxBreakdown=breakdown('6'), GetTotalLevyBreakdown=breakdown('200'),
                       ShouldAutoAssign=False, RemoveTaxCollector=lambda who: self.log.append(('despedir', who)), log=self.log,
                       actions={'ToggleAutoAssign': 'auto'})
        h = self.sheet(ManageTaxSlotsWindow=window)
        self.assertEqual(self.read(h), [
            'Recaudadores: 1 de 2. Intro: desplegar el desglose.', 'Jurisdicciones sin recaudador: 1.',
            'Oro de todas las jurisdicciones: 6. Intro: desplegar el desglose.', 'Levas de todas las jurisdicciones: 200. Intro: desplegar el desglose.',
            'Asignación automática de vasallos: desactivada.'])
        self.assertTrue(h.speak('zoom_in').startswith(
            'Lista de jurisdicciones. Oeste. Estándar. Contribuyentes: 2 de 5. Oro: 3, levas: 100.'))
        self.assertEqual(h.speak('_down'), 'Recaudador: Bjorn, aptitud Buena.')
        self.assertEqual(h.speak('_down'), 'Sustituir al recaudador.')
        h.press('confirm')
        h.speak('_down')
        self.ctrl(h)
        self.assertEqual(self.log, [('tax_slot_appoint_tax_collector', 11), ('despedir', 'Oeste')])
        self.assertEqual(h.speak('_down'), 'Decreto fiscal: Estándar. Intro: cambiar.')
        self.assertEqual(h.speak('_down'), 'Contribuyentes: 2 de 5. Intro: gestionarlos.')
        self.assertEqual(h.speak('_down'), 'Aporta oro: Harold: 2.')
        self.assertTrue(h.speak('_down').startswith('Este, sin recaudador.'))
        self.assertEqual(h.speak('_down'), 'Nombrar recaudador.')           # sin fila de recaudador: no existe
        self.assertEqual(h.speak('_down'), 'Decreto fiscal: Estándar. Intro: cambiar.')


class TaxSlotTests(Base):
    module = tc
    contexts = {f'{tc.COLLECTORS}.GetList': 'CharacterListItem', f'{tc.DECREE}.GetObligations': 'TaxSlotObligation',
                **{f'{model}Base.GetList': 'CharacterListItem' for model in tc.PEOPLE.values()}}
    datacontexts = {**CHARACTER, tc.CURRENT: 'Character', tc.SELECTED: 'Character', tc.COLLECTORS: 'CharacterSelectionList',
                    tc.PEOPLE['Assigned']: 'AssignedVassalList', tc.PEOPLE['Unassigned']: 'UnassignedVassalList',
                    f'{tc.VASSALS}.AccessUnassignedVassalsBase': 'CharacterSelectionList',
                    f'{tc.VASSALS}.GetRemoveChanges': 'TaxSlotVassalChange', f'{tc.VASSALS}.GetAssignChanges': 'TaxSlotVassalChange'}

    def test_appoint(self):
        now = candidate('Bjorn', 6)
        change = lambda value, new, old: Obj(GetBreakdown=breakdown(value, fixed=new), GetForCurrentCollector=old)
        window = Calls(GetTaxSlot=slot('Oeste', 11, now), GetTaxCollector=now, HasTaxCollector=True, HasSelectedCharacter=False, GetSelectedCharacter=NONE,
                       IsCurrentTaxCollector=lambda who: who is now, GetTaxpayerLimitChange=change('6', 6, 5), GetTaxChange=change('4,5', 4.5, 3),
                       GetLevyChange=change('100', 100, 100), log=self.log, actions={'AppointCharacter': 'appoint'})
        window.__dict__['IsCharacterSelected'] = lambda item: item.GetCharacter is window.GetSelectedCharacter
        items = [listed_candidate(now, self.log), listed_candidate(candidate('Ylva', 8), self.log)]
        items[1].__dict__['OnClick'] = lambda what: window.__dict__.update(HasSelectedCharacter=True, GetSelectedCharacter=items[1].GetCharacter)
        window.__dict__['GetPotentialTaxCollectors'] = listing(items)
        h = self.sheet(tc.APPOINT_SHEET, **{tc.APPOINT: window})
        self.assertEqual(h.speak(), 'Sustituir al recaudador de Oeste. Contribuyentes: 2 de 5. Intro: elegir.')
        self.assertEqual(self.ctrl(h), 'Elige antes un personaje con Intro.')
        self.assertEqual(h.speak('_down'), 'Recaudador actual: Bjorn, aptitud Buena.')
        self.assertEqual(h.speak('_down'), 'Ylva, 28 años, Cortesano, opinión +5, aptitud Buena.')
        h.press('confirm')
        self.assertEqual(h.announce(), 'Elegido: Ylva.')
        self.assertEqual([self.go(h, start) for start in ('Elegido', 'Despedirás', 'Límite', 'Oro', 'Levas')], [
            'Elegido: Ylva, aptitud Buena.', 'Despedirás a Bjorn. Se enfadará.', 'Límite de contribuyentes: 6, cambio +1.', 'Oro: 4,5, cambio +1,5.', 'Levas: 100.'])
        self.assertEqual(self.ctrl(h), 'Nombrando recaudador.')
        self.assertEqual(self.log, ['appoint'])

    def test_decree(self):
        decree = lambda name: Obj(GetNameNoTooltip=name, GetEffectText=f'Efecto {name}', GetFlavorDesc='Texto')
        one, two = decree('Estándar'), decree('Tolerante')
        state = {'pick': one}
        window = Calls(GetTaxSlot=slot('Oeste', 11, NONE), GetObligations=[one, two], CanSelectObligation=lambda o: True,
                       CanSelectObligationDesc=lambda o: '', GetInvalidVassalsForObligationDesc=lambda o: '', GetCurrentTaxBreakdown=breakdown('3'),
                       GetCurrentLevyBreakdown=breakdown('100'), GetPreviewTaxBreakdown=breakdown('2'), GetPreviewLevyBreakdown=breakdown('150'),
                       SelectObligation=lambda o: state.update(pick=o), log=self.log, actions={'ApplyChanges': 'apply', 'Close': 'close'},
                       live={'HasObligationChanges': lambda: state['pick'] is not one, 'CanApplyObligationChanges': lambda: state['pick'] is not one})
        h = self.sheet(tc.DECREE_SHEET, IsCurrentTaxObligation=lambda o: o is one, IsSelectedTaxObligation=lambda o: o is state['pick'],
                       **{tc.DECREE: window})
        h.speak()
        self.assertEqual(h.speak('_down'), 'Estándar, actual, elegido. Efecto Estándar.')
        self.assertEqual(self.ctrl(h), 'Elige antes un decreto distinto del actual.')
        h.speak('_down')
        h.press('confirm')
        self.assertEqual(h.announce(), 'Elegido: Tolerante.')
        self.assertEqual(self.go(h, 'Con el'), 'Con el decreto elegido: oro 2, levas 150.')
        self.ctrl(h)
        self.assertEqual(self.log, ['apply', 'close'])

    def test_vassals_each_category_acts_on_its_own_marks(self):
        marks = {'Assigned': [], 'Unassigned': []}

        def people(kind, item, **values):
            item.__dict__['OnClick'] = lambda what: marks[kind].remove(item) if item in marks[kind] else marks[kind].append(item)
            return Calls(IsCharacterSelected=lambda i: i in marks[kind], live={'GetSelectedCharacters': lambda: marks[kind]}, log=self.log,
                         actions={'SelectAllCharacters': 'all', 'ClearSelectedCharacters': 'clear'}, **values)
        mine, other = listed_candidate(candidate('Harold', 3), self.log), listed_candidate(candidate('Sven', 4), self.log)
        change = Obj(GetTaxBreakdown=breakdown('1'), GetLeviesBreakdown=breakdown('50'), GetTaxChange=2.5, GetLeviesChange=60)
        window = Calls(GetTaxSlot=slot('Oeste', 11, NONE), AccessAssignedVassalsBase=listing([mine]), AccessUnassignedVassalsBase=listing([other]),
                       AccessAssignedVassals=people('Assigned', mine, GetTaxContribution=lambda i: 2.5, GetLevyContribution=lambda i: 60),
                       AccessUnassignedVassals=people('Unassigned', other, GetTaxableIncome=lambda i: 4.5, GetLevies=lambda i: 80),
                       GetTaxSlotStatusForCharacter=lambda c: 'Sin jurisdicción', GetRemoveChanges=change, GetAssignChanges=change, log=self.log,
                       actions={'RemoveVassals': 'remove', 'AssignVassals': 'assign'})
        h = self.sheet(tc.VASSAL_SHEET, **{tc.VASSALS: window})
        self.assertEqual(h.speak(), 'Contribuyentes de Oeste: 2 de 5. Intro: marcar. Av Pág: asignar otros.')
        self.assertEqual(h.speak('_down'), 'Harold, 28 años, Cortesano, opinión +5, oro +2,5, levas +60.')
        self.assertEqual(self.ctrl(h), 'Marca antes algún vasallo con Intro.')
        h.press('confirm')
        self.assertIn(', marcado', h.speak())
        self.assertEqual(self.go(h, 'La jur'), 'La jurisdicción tras el cambio: oro 1 (-2,5), levas 50 (-60).')
        self.assertEqual(self.ctrl(h), 'Quitando a los marcados.')
        self.assertIn('Asignar contribuyentes', h.speak('zoom_in'))
        self.assertIn('Sin jurisdicción, oro imponible +4,5, levas 80', h.speak('_down'))
        # Con marcas solo en la otra categoría, Ctrl+Intro aquí no hace nada.
        self.ctrl(h)
        self.assertEqual(self.log, ['remove'])
        h.press('confirm')
        self.ctrl(h)
        self.assertEqual(self.log, ['remove', 'assign'])


class GuestsTests(Base):
    module = gu
    contexts = {f'{gu.LIST}.GetList': 'CharacterListItem', f'{gu.TYPE}.GetGuestInviteRules': 'OrderedActivityInviteRule',
                f'{gu.W}.AccessSpecialGuests': 'ActivitySpecialGuest', f'{gu.W}.GetSpecialGuests': 'ActivitySpecialGuest'}
    datacontexts = {**CHARACTER, 'OrderedActivityInviteRule.GetRule': 'ActivityGuestInviteRule', 'ActivitySpecialGuest.GetCharacter': 'Character',
                    f'{gu.W}.GetHost': 'Character', gu.LIST: 'CharacterSelectionList'}

    def make(self, planning=True, choosing=False, **values):
        special = lambda name, who, **v: Calls(GetCharacter=who, AccessSelf=name, log=self.log, actions={'ClearCharacter': ('vaciar', name)}, GetType=Obj(
            GetNameForHost=name, GetNameIfHost=lambda host: name, GetDescriptionForHost='Honor', GetDescriptionIfHost=lambda host: 'Honor',
            **{'HasAutoSelectCharacter': False, 'IsRequired': False, **v}))
        self.specials = [special('Prometida', NONE, IsRequired=True), special('Padrino', candidate('Olaf', 5)),
                         special('Tú', candidate('Harold', 1), HasAutoSelectCharacter=True)]
        rules = [Obj(GetRule=Obj(GetName=n, IsLocked=locked)) for n, locked in (('Vasallos', False), ('Familia', True))]
        items = [listed_candidate(candidate('Ylva', 3, GetActivityStateText=lambda verb: 'Bebiendo'), self.log)]
        base = dict(AccessList=listing(items), GetActivityType=Obj(GetNameNoTooltip='Banquete', GetKey='feast', GetGuestInviteRules=rules,
                                                                   GetLocalizedText=lambda key: 'Ayuda'),
                    GetMaxNumGuests=30, IsFromPlanning=planning, IsSelectingSpecialGuest=choosing, AccessSpecialGuests=self.specials if planning else [],
                    GetSpecialGuests=[] if planning else self.specials[:2], IsInviteRuleActive=lambda rule: rule is rules[0],
                    ToggleInviteFromRules=lambda rule: self.log.append(('regla', rules.index(rule))), log=self.log, actions={'Close': 'close'})
        if planning:       # sin planificación no hay planificador: leer algo de esto es un fallo
            base.update(GetJoinChance=lambda i: 40, GetJoinChanceBreakdown=lambda i: 'Opinión +40',
                        GetTravelTimeEstimation=lambda i: 12, MayNotArriveInTime=lambda i: True, GetSpecialGuestOnInviteEffectDesc=lambda g: '')
        else:
            base['GetHost'] = candidate('Harold', 1)
        if choosing:
            base['GetSelectingSpecialGuest'] = Obj(GetType=Obj(GetNameForHost='Padrino'))
        return self.sheet(ActivityGuestListWindow=Calls(**{**base, **values}))

    def test_planning(self):
        h = self.make()
        self.assertEqual(self.read(h), [
            'Invitados: Banquete. En la lista: 1.', 'Categorías de invitados. Intro: incluir o excluir.', 'Vasallos, incluida.', 'Familia, excluida, obligatoria.',
            'Prometida: nadie, obligatorio. Intro: elegir.', 'Padrino: Olaf. Intro: cambiar. Ctrl+Intro: quitar.', 'Tú: Harold.',
            'Ylva, 28 años, Cortesano, opinión +5, viaje de 12 días, aceptará, puede que no llegue a tiempo.', 'Cerrar los invitados. Intro.'])

    def test_rules_and_special_guests_act(self):
        h = self.make()
        h.speak()
        self.go(h, 'Vasallos')
        h.press('confirm')
        self.assertEqual(h.announce(), 'Excluida: Vasallos.')
        h.speak('_down')
        h.press('confirm')
        self.assertEqual(h.announce(), 'Invitación obligatoria: no se puede excluir.')
        self.assertEqual(self.log, [('regla', 0)])
        h.speak('_down')
        h.press('confirm')
        self.assertEqual(self.ctrl(h), 'Aquí no hay nadie que puedas quitar.')
        h.speak('_down')
        self.assertEqual(self.ctrl(h), 'Invitado de honor quitado.')
        self.assertEqual(self.log[1:], [('activity_guest_list', 'Prometida'), ('vaciar', 'Padrino')])

    def test_choosing_a_special_guest(self):
        h = self.make(choosing=True)
        self.assertEqual(self.read(h)[1:3], ['Elige con Intro un invitado para el puesto de Padrino.', 'Ylva, 28 años, Cortesano, opinión +5. Intro: elegir.'])
        h.speak('_up')
        h.press('confirm')
        self.assertEqual(self.log, [('select_special_guest', 'Ylva')])

    def test_ongoing(self):
        lines = self.read(self.make(planning=False))
        self.assertEqual(lines[1:5], ['Anfitrión: Harold.', 'Prometida: nadie.', 'Padrino: Olaf.', 'Ylva, 28 años, Cortesano, opinión +5, Bebiendo.'])


class RegistryTests(unittest.TestCase):
    def test_windows_generate_with_the_real_game_and_are_installed(self):
        installer = (ROOT / 'tools/dev-common.ps1').read_text(encoding='utf-8')
        events = (ROOT / 'tools/event_contract.json').read_text(encoding='utf-8')
        for module in NEW:
            with self.subTest(module=module.__name__):
                hud, windows = module.build(GAME, HUD, SESSION, BINDINGS)
                self.assertIn(module.SPEC.prefix, hud)
                for relative, text in windows.items():
                    parse(text)
                    self.assertTrue(relative in installer or relative in events, relative)

    def test_contract_knows_every_category_of_the_variants(self):
        for module, sheets in ((tc, tc.VARIANTS), (th, (th.HISTORY_SHEET, th.LAW_SHEET))):
            for sheet in sheets:
                self.assertLessEqual({c.key for c in sheet.categories}, set(module.contract()['categories']))
                self.assertEqual(sheet.variables(), module.SHEET.variables())

    def test_native_primary_buttons_yield_enter(self):
        for module, click in ((wr, '[WarResultsWindow.Dismiss]'), (dh, '[DesignateHeirWindow.Designate]'), (fv, '[FindVassalListWindow.GetTitle.CreateHolderForTitle]')):
            self.assertIn(click, [c for c, _ in module.SHEET.ceded_controls()])


if __name__ == '__main__':
    unittest.main()
