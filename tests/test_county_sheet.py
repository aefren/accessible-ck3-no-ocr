"""0.5.2: vista de condado (holding_view, AACCO1): lectura, cambio de baronía con Izquierda/Derecha y casillas de edificio."""
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'companion'), str(ROOT / 'tests')]
from build_mod import GAME  # noqa: E402
import campaign_sheets  # noqa: E402
import county_sheet as co  # noqa: E402
from sheet_engine import key_bindings  # noqa: E402
from sheet_harness import Obj, number  # noqa: E402
from test_main_tab_sheets import environment, harness, with_toggle  # noqa: E402

GUI = GAME / 'game/gui'
BINDINGS = key_bindings((GUI / 'shortcuts.shortcuts').read_text(encoding='utf-8-sig'))


class Loose(Obj):
    """Objeto de la vista: lo no simulado vale vacío (Get…), falso (Is…, Has…, Can…, Uses…) o una lista vacía (Access…)."""

    def __getattr__(self, name):
        if name.startswith(('Get', 'Calc')):
            return ''
        if name.startswith(('Is', 'Has', 'Can', 'Uses', 'Potential')):
            return False
        raise AttributeError(f'Atributo no simulado: {name}')


def district(state: str, name: str = '', buildings: int = 1, free: int = 0, **flags) -> Obj:
    """Casilla de distrito (GUIDistrictItem). Una casilla vacía no tiene distrito: leerlo falla, como el juego.

    `buildings` cuenta el edificio principal, como GetNumberOfBuildings. Los dos contadores solo existen con distrito
    (HasDistrict): en cola y en obras, solo si la prueba lo pide."""
    values = dict(IsEmptySlot=state.startswith('empty'), IsDistrictButtonEnabled=state != 'empty_closed',
                  CanConstructDistrict=state == 'empty', IsInQueue=state == 'queued', IsConstructing=state == 'building',
                  IsDistrictRuined=state == 'ruined', IsRebuilding=False, IsDistrictInactive=False, IsDistrictDisabled=False,
                  IsOperational=state == 'built', IsConstructingBuilding=False, HasConstructableBuildingOnceAffordable=False,
                  HasImmediatelyConstructableBuilding=False, CanConstructAnyDistrictOnceAffordable=False, IsRecommendedConstruction=False, CanShowCancel=state in ('queued', 'building'),
                  CanCancel=True, GetCancelTooltip='Cancelar', GetCannotHaveDistrictReason='Hace falta más prosperidad',
                  GetRemainingConstructionTime='3 meses', GetDistrictTypeText='Distrito agrícola', GetDistrictRuinedDesc='Ruinas',
                  GetDistrictDisabledDesc='', OnClick=None, CancelConstruction=None, name=name,
                  HasDistrict=state in ('built', 'ruined'))
    values.update(flags)
    if values['HasDistrict']:
        values.update(GetNumberOfBuildings=buildings, GetNumberOfFreeBuildingSlots=free)
    if not state.startswith('empty'):
        values['GetCurrentOrConstrucingDistrict'] = Obj(CalcTriggeredNameNoTooltip=lambda province: name)
    return Obj(**values)


class Barony(Obj):
    def __init__(self, world, index, name, kind, **values):
        super().__init__(index=index, world=world, name=name, kind=kind, **values)

    @property
    def IsSelected(self):
        return self.world.selected == self.index

    @property
    def OnClick(self):
        self.world.selected = self.index
        self.world.log.append(self.name)

    @property
    def GetHolding(self):
        return Loose(GetProvince=Loose(GetTitle=Loose(GetNameNoTierNoTooltip=self.name, IsCountyCapital=self.index == 0,
                                                      GetHolder=Loose(GetUINameNoTooltip='Harold'),
                                                      HasHolder=self.index != 2),
                                       GetTerrain=Loose(GetNameNoTooltip='Colinas')),
                     GetType=Loose(GetName=self.kind, GetConceptName=self.kind), IsEmpty=self.index == 4,
                     CanConstructAnyDistrict=lambda who: self.index == 1)


class View(Loose):
    def __init__(self, world):
        super().__init__(world=world)

    @property
    def barony(self):
        return self.world.baronies[self.world.selected]

    # Las acciones de la vista (propiedades sin paréntesis, como en la GUI) quedan en el registro del mundo.
    def _do(name):
        return property(lambda self: self.world.log.append(name))
    SetCountyCapital = _do('county capital')
    SetRealmCapital = _do('realm capital')
    OnConstructHoldingClick = _do('construct holding')
    CancelHoldingConstruction = _do('cancel holding')
    OnGotoFaction = _do('faction')
    PanToCountyCapital = _do('pan')
    GoToNextCounty = _do('next')
    ToggleFindVassalListWindow = _do('find vassal')
    Close = _do('close')
    del _do

    @property
    def GetProvince(self):
        b = self.barony
        w = self.world
        title = Obj(GetNameNoTierNoTooltip=b.name, IsCountyCapital=b.index == 0, GetID=100 + b.index, GetTradeMarket=w.market,
                    GetDeJureLiege=Obj(GetNameNoTooltip='Earldom de Wight', Self='c_wight'), Self=b.name)
        return Loose(GetCounty=self.world.county, GetTitle=title,
                   # 1.13.1: camino, tamaño del asentamiento y mercado.
                   GetHighestTierRoad=w.road, GetOtherRoadsDescription='', GetProvinceSizeLevel=3, GetProvinceSizeLevelMax=9,
                   GetProvinceSizeValue=4.14, GetNextSizeLevelValue=6, GetProvinceSizeBaseline=5.2, GetTradeMarket=w.market, GetCountyCapitalProvince=Obj(GetTradeMarket=w.market),
                   Self='province',
                   HasActiveSiege=False, HasActiveRaid=False, IsRealmCapital=self.world.realm_capital, IsOccupied=False, HasFort=b.index == 0,
                   GetFortLevel=2, GetEpidemicResistance=15, GetFaithsWithHolySiteInHoldingDesc='',
                   GetLoot=Obj(), GetLootTooltip='Botín', GetLootBreakdownTooltip=breakdown('0', sub_value('Impuesto', '0')), RazeHolding=lambda who: 'raze',
                   # 0.9.0: invierno, terreno y acantonamiento son datos propios de la ventana en CK3 1.21.
                   GetTerrain=Obj(GetNameNoTooltip='Colinas'), GetTerrainTooltipFor=lambda who: 'Defensa +2',
                   HasWinter=self.world.winter > 0, HasWinterLevel=lambda level: number(level) == self.world.winter,
                   GetWinterSeverityName='Normal', GetWinterEffectsDesc='-10 % de suministros',
                   GetMaaOriginHere=Obj(IsValid=False), GetEpidemics=[], GetLegends=self.world.legends)

    @property
    def HasHolding(self):
        return self.barony.index != 2

    @property
    def GetHoldingDesc(self):
        return f'Tu posesión {self.barony.kind}'

    @property
    def GetTitle(self):
        return Loose(HasHolder=self.barony.index != 2, IsLeasedOut=False, IsUnderTheocraticLease=False, CanUseFindVassal=lambda who: False,
                     GetLesseeOrHolder=self.world.player, GetHolder=self.world.holder or self.world.player,
                     GetLessee=Loose(GetUINameNoTooltip='Obispo', IsPlayerInteractionWithTargetTitleValid=lambda a, b: True,
                                     IsPlayerInteractionShownAndCanPickTitle=lambda a, b: False,
                                     GetPlayerInteractionWithTargetTitleTooltip=lambda a, b: 'Revocar'))

    @property
    def GetHolding(self):
        return Loose(GetFoodSupply=4, GetFoodRequirement=6, GetIncome=1.37, GetTaxTooltip='Desglose del impuesto', GetMaxLevySize=30, GetLeviesTooltip='Desglose de levas',
                   GetBarterGoodsIncome=0, GetBarterGoodsIncomeTooltip='', GetHolder=Obj(HasBarterGoods=False),
                   GetType=Obj(HasParameter=lambda key: False),
                   GetProvince=Loose(GetLoot=0, GetLootTooltip='Botín'))

    @property
    def GetGUIHoldingDistrict(self):
        return self.world.districts[self.world.selected][0]

    @property
    def GetDistricts(self):
        return self.world.districts[self.world.selected][1:]


class World:
    realm_capital = False
    holder = None      # titular de la baronía mostrada; sin él, el jugador

    def __init__(self):
        self.selected = 0
        self.winter = 0
        self.legends = []
        self.log = []
        self.player = Obj(GetUINameNoTooltip='Harold', GetID=1, IsValid=True, IsPlayer=True, IsOtherLiegeOrAbove=lambda who: False,
                          GetRelationToString=lambda who: '', GetTopLiege=Obj(GetPrimaryTitle=Obj(GetNameNoTooltip='Inglaterra')),
                          MakeScope=Obj(Var=lambda key: Obj(GetValue=0)), GetCulture=Obj(GetID=7), GetFaith=Obj(GetID=3), GetRite=Obj(Self='romano'),
                          GetCapitalLocation=Obj(Self='capital'), IsLocalPlayer=True,
                          CanOwnTradePosts=False)
        self.county = Loose(
            UsesCountyFertility=False, IsFullyOccupied=False, GetControlLevel='Control absoluto', GetControl=100,
            GetProsperityLevel=8, GetProsperityProgressOutOfMax='3/10',
            GetCount=Obj(GetGovernment=Obj(IsAffectedByProsperity=True, GetName='feudal')), GetCulture=Obj(GetNameNoTooltip='anglosajona', GetID=7, GetAcceptance=lambda culture: 100,
                GetYearlyAcceptanceChangeDesc=lambda c: '', GetAcceptanceBaselineDesc=lambda c: '', GetAcceptanceChangelog=lambda c: '',
                GetHeritage=Obj(GetNameNoTooltip='germánica'), GetLanguage=Obj(GetNameNoTooltip='inglés antiguo')),
            GetFaith=Obj(GetNameNoTooltip='Cristianismo', GetID=3), GetRite=Obj(GetNameNoTooltip='Rito romano', Self='romano', IsMain=True, GetDescription='El rito de Roma.',
                        GetFaith=Obj(GetAdjective='cristiana')),
            GetCurrentOpinion=11, GetOpinionLevel=4, GetBaseOpinionLevel=3, GetCountyControlLevel=9, GetCountyControlBaselineLevel=8,
            GetCountyProsperityEffectsDesc='+4 % de impuestos',
            GetControlLevelOutOfMax='Control absoluto 3/3', Self='condado', IsInSituation=lambda key: False,
            GetHerdFromCounty=0, GetHerdFromCountyTooltip='', GetCountyFertility=50)
        self.baronies = [Barony(self, 0, 'Carisbrooke', 'Castillo'), Barony(self, 1, 'Newport', 'Ciudad'),
                         Barony(self, 2, 'Yarmouth', 'Sin posesión')]
        self.districts = [
            [district('built', 'Castillo', HasImmediatelyConstructableBuilding=True), district('building', 'Granjas'),
             district('queued', 'Mercado'), district('ruined', 'Cantera'), district('empty'), district('empty_closed')],
            [district('built', 'Ciudad')], [district('built', 'Nada')]]
        # 1.13.1: sin camino por defecto (nivel 0, sin cambios: el juego no lo muestra) y un mercado.
        self.road = Obj(IsValid=True, GetTier=0, GetMaxTier=3, IsImproving=False, IsDeteriorating=False, GetNameNoTooltip='Sendero',
                        GetTierEffectsDescription=lambda tier: '+5 % de suministros', GetTierRulesDescription=lambda tier: '',
                        GetTradeRouteCount=1, GetTimeUntilTierChange='2 años')
        self.market = Obj(IsValid=True, GetNameNoTooltip='Mercado de Wessex', Self='market',
                          GetFulfillmentPriorityForBarony=lambda title: 1, GetFulfillmentPriorityForCounty=lambda title: 2,
                          GetFulfillmentPriorityInCounty=lambda title: 1)
        self.view = View(self)


COUNTY = 'HoldingView.GetProvince.GetCounty.Self'
CONTROL_MODEL = f'HoldingView.AccessCountyBreakdowns.AccessControl({COUNTY}).GetSubValues'
PROSPERITY_MODEL = f'HoldingView.AccessCountyBreakdowns.AccessProsperityChange({COUNTY}).GetSubValues'
OPINION_MODEL = f'HoldingView.AccessCountyBreakdowns.AccessOpinion({COUNTY}).GetSubValues'
FERTILITY_MODEL = f'HoldingView.AccessCountyBreakdowns.AccessFertilityChange({COUNTY}).GetSubValues'


def sub_value(name, value, children=()):
    return Obj(GetName=name, GetValue=value, ShouldShowValue=True, HasTooltip=bool(children), GetSubValues=list(children))


def breakdown(value, *rows):
    whole = re.match(r'[+-]?\d+', value)
    return Obj(GetValue=value, GetFixedPointValue=0.5, GetIntegerValue=int(whole.group()) if whole else 0, GetSubValues=list(rows))


class CountyTests(unittest.TestCase):
    CONTEXTS = {'HoldingView.GetDeJureLieges': 'Title', 'HoldingView.GetCountyModifiers': 'ModifierItem',
                'HoldingView.GetCountyHoldings': 'GUICountyHolding', co.RARE_STATUSES: 'HoldingStatus', 'HoldingView.GetHoldingModifiers': 'ModifierItem',
                'HoldingView.GetDistricts': 'GUIDistrictItem', 'ValueBreakdown.GetSubValues': 'ValueBreakdown',
                CONTROL_MODEL: 'ValueBreakdown', PROSPERITY_MODEL: 'ValueBreakdown', OPINION_MODEL: 'ValueBreakdown', FERTILITY_MODEL: 'ValueBreakdown',
                'HoldingView.AccessPlagueResistanceBreakdown.GetSubValues': 'ValueBreakdown',
                # 0.16.4: valores base, cambio mensual, botín y producción.
                f'HoldingView.AccessCountyBreakdowns.AccessMonthlyOpinion({COUNTY}).GetSubValues': 'ValueBreakdown',
                f'HoldingView.AccessCountyBreakdowns.AccessBaseControl({COUNTY}).GetSubValues': 'ValueBreakdown',
                'HoldingView.AccessCountyBreakdowns.AccessProvinceSizeBaseline(HoldingView.GetProvince.Self).GetSubValues': 'ValueBreakdown',
                'HoldingView.GetProvince.GetLootBreakdownTooltip.GetSubValues': 'ValueBreakdown',
                'GUIProductionItem.GetProductionBreakdown.GetSubValues': 'ValueBreakdown',
                # 1.13.1: producción, necesidades del mercado y desglose del tamaño.
                'HoldingView.GetProductionItems': 'GUIProductionItem',
                'HoldingView.GetProvince.GetCounty.GetPotentialTradeGoodTypes': 'TradeGoodType',
                'HoldingView.GetMarketNeeds': 'TradeMarketRealmNeed', 'HoldingView.GetHiddenMarketNeeds': 'TradeMarketRealmNeed',
                'HoldingView.AccessCountyBreakdowns.AccessProvinceSizeChange(HoldingView.GetProvince.Self).GetSubValues': 'ValueBreakdown'}

    # Los datos con contexto (Scalar.context): la expresión del datacontext y el nombre de tipo con que se llama dentro.
    DATACONTEXTS = {**{f'HoldingView.GetGUI{kind}District': 'GUIDistrictItem'
                       for kind in ('Holding', 'Resource', 'TradePost', 'DuchyCapital', 'Special', 'Great', 'Entrepot')},
                    'HoldingView.GetProvince': 'Province', 'HoldingView.GetTitle': 'Title', 'Title.GetLessee': 'Character',
                    'HoldingView.GetProvince.GetHighestTierRoad': 'Road', 'HoldingView.GetProvince.GetTradeMarket': 'TradeMarket',
                    'HoldingView.GetProvince.GetTitle': 'Title',
                    'HoldingView.GetProvince.GetCountyCapitalProvince.GetTradeMarket': 'TradeMarket'}

    def setUp(self):
        self.w = World()
        w = self.w
        view = w.view
        view.GetCountyTitle = Loose(GetNameNoTooltip='Earldom de Wight', GetKey='c_wight', GetHolder=w.player,
                                    CreateHerderForTitle=lambda who: 'herder')
        view.CanGoToNextCounty = True
        view.GetHolder = w.player
        view.GetDeJureLieges = [Loose(GetNameNoTooltip='Ducado de Wessex', HasHolder=True, GetHolder=Loose(GetUINameNoTooltip='Duque Eadwin'))]
        view.GetCountyModifiers = [Obj(GetName='Granja próspera', GetStaticModifier=Obj(GetDescWithEffects='+10% impuestos'),
                                       HasTooltipDataByTag=lambda tag: tag == 'single_modifier',
                                       GetSingleModifierTooltipData=Obj(GetDesc='+10% impuestos. Quedan 3 años'))]
        view.GetHoldingStatuses = [Obj(IsTerrainType=True, GetTerrainType=Obj(GetName='Colinas'), IsMAAOriginHere=False,
                                       IsMAATypeOriginHere=False, IsWinterLevel=False, IsEpidemic=False, IsLegend=False,
                                       IsTimedModifier=False)]
        view.GetCountyHoldings = w.baronies
        view.AccessCountyBreakdowns = Obj(
            AccessControl=lambda county: breakdown('+0,5', sub_value('Base', '+0,5')),
            AccessProsperityChange=lambda county: breakdown('+1', sub_value('Edificios', '+1', [sub_value('Mercado', '+1')])),
            AccessFertilityChange=lambda county: breakdown('+1', sub_value('Rebaño', '+1')),
            AccessOpinion=lambda county: breakdown('-5', sub_value('Impuestos', '-3'), sub_value('Religión', '-2')),
            AccessMonthlyOpinion=lambda county: breakdown('-0,5', sub_value('Tendencia base', '-0,5')),
            AccessBaseControl=lambda county: breakdown('90', sub_value('Base', '90')),
            AccessProvinceSizeBaseline=lambda province: breakdown('5', sub_value('Distritos', '5')),
            AccessProvinceSizeChange=lambda province: breakdown('+0,2', sub_value('Base', '+0,2')))
        view.GetProductionItems = []
        view.GetMarketNeeds = []
        view.GetHiddenMarketNeeds = []
        view.AccessPlagueResistanceBreakdown = breakdown('15', sub_value('Base', '15'))
        view.IsInFaction = False
        view.GetSupplyLimit = 4960
        view.GetSupplyLimitTooltip = 'Suministros'
        view.GetOccupiedInfo = ''
        view.GetGarrisonTooltip = 'Guarnición'
        view.GetCurrentGarrisonSize = 40
        view.IsBeingConstructed = False
        view.CanNewHoldingBeConstructed = True
        view.GetHoldingConstructionTooltip = 'Construir'
        view.GetHoldingUnderConstructionTooltip = lambda who: ''
        view.GetGUIResourceDistrict = view.GetGUITradePostDistrict = view.GetGUIDuchyCapitalDistrict = district('empty')
        view.GetGUISpecialDistrict = view.GetGUIEntrepotDistrict = district('empty')
        view.GetGUIGreatDistrict = district('ruined', 'Gran mezquita')
        view.HasGreatDistrictSlot = True
        self.opened = []
        env = environment((), self.opened, HoldingView=view, StringIsEmpty=lambda text: text == '',
                          ObjectsEqual=lambda a, b: a is b or a == b, IsValidCommand=lambda c: True, GetCommandDesc=lambda c: 'Arrasar',
                          CanRazeHoldings=lambda who: False, CreateCommandPopup=lambda c: None, GetDataModelSize=len,
                          PdxGuiTriggerAllAnimations=lambda name: None, HasViewHistory=True,
                          DataModelSkipFirst=lambda model, n: list(model)[number(n):],
                          Subtract_int32=lambda a, b: number(a) - number(b), Add_int32=lambda a, b: number(a) + number(b),
                          OpenFromViewHistory=lambda: self.w.log.append('back'), IsLandlessAdventurer=lambda who: False,
                          OpenTitleCustomizationWindow=lambda title: self.w.log.append('customize'),
                          LessThan_CFixedPoint=lambda a, b: number(a) < number(b), EqualTo_uint32=lambda a, b: a == b,
                          EqualTo_int32=lambda a, b: number(a) == number(b), Modulo_int32=lambda a, b: number(a) % number(b),
                          Abs_int32=lambda v: abs(number(v)), Divide_int32=lambda a, b: number(a) // number(b),
                          FixedPointToInt=lambda v: int(round(number(v), 6)),
                          Multiply_CFixedPoint=lambda a, b: number(a) * number(b), LessThan_int32=lambda a, b: number(a) < number(b),
                          GreaterThan_int32=lambda a, b: number(a) > number(b),
                          GetProvinceSizeLevelNameNoTooltip=lambda level: 'Aldea',
                          GetPopularOpinionLevelNameNoTooltip=lambda level: {4: 'Neutral', 3: 'Descontento'}[number(level)],
                          GetPopularOpinionModifierByLevel=lambda level: Obj(GetDescWithBulletPointEffects='Sin efectos'),
                          GetCountyControlLevelNameNoTooltip=lambda level: f'Nivel {number(level)}',
                          GetCountyControlModifierByLevel=lambda level: Obj(GetDescWithBulletPointEffects='-5 % de impuestos'),
                          GetProvinceSizeModifierByLevel=lambda level: Obj(GetDescWithBulletPointEffects='+10 % de levas.'),
                          DefaultOnCoatOfArmsClick=lambda ident: self.w.log.append(('title', ident)),
                          OpenGameViewData=lambda view, target: self.w.log.append((view, target)))
        env['GetPlayer'] = w.player
        self.h = harness(self, co, self.CONTEXTS, self.DATACONTEXTS, **env)
        with_toggle(self.h)
        self.h.e.values['aac_co_open'] = 'yes'

    def beat(self):
        """Un pulso de los widgets que anotan qué baronía está seleccionada (cada 0,05 s en el juego)."""
        for block, context in self.h.named('aac_co_sel_writer'):
            self.h.step(block, context)

    def read_category(self, count=30):
        """Arriba/Abajo hasta cambiar de categoría; devuelve lo leído."""
        lines = []
        for _ in range(count):
            lines.append(self.h.speak('_down'))
        return lines

    def test_opening_reads_the_county_and_its_relation(self):
        h = self.h
        h.claim()
        self.assertEqual(h.e.values['aac_campaign_focus'], 'county')
        self.assertEqual(h.speak(), 'Earldom de Wight, tu condado.')
        self.assertEqual(h.speak('_down'), 'Titular: Tú.')

    def test_home_and_end(self):
        """0.22.0: antes Inicio enfocaba la capital también desde la vista de condado."""
        h = self.h
        h.claim()
        h.publish()
        last = [h.speak('_down') for _ in range(14)][-1]
        self.assertEqual(h.speak('_home'), 'Earldom de Wight, tu condado.')
        self.assertEqual(h.speak('_end'), last)

    def test_every_category_reads_without_touching_missing_data(self):
        """Recorre todo con Av Pág y Abajo: una lectura a un dato ausente lanzaría AttributeError."""
        h = self.h
        h.claim()
        spoken = [h.speak()]
        for _ in range(6):
            for _ in range(14):
                spoken.append(h.speak('_down'))
            spoken.append(h.speak('zoom_in'))
        text = '\n'.join(s for s in spoken if s)
        # 0.9.0 (CK3 1.21): prosperidad en vez de desarrollo y distritos en vez de casillas de edificio.
        for expected in ('Titular: Tú', 'De iure: Ducado de Wessex', 'Control: Control absoluto', 'Prosperidad: 8. 3/10',
                         'Cultura: anglosajona', 'Rito: Rito romano', 'Granja próspera', 'Impuesto: 1,37',
                         'Terreno: Colinas', 'Distrito de la posesión: Castillo'):
            self.assertIn(expected, text)
        self.assertNotIn('None', text)

    def test_barony_keys_switch_the_selected_holding_and_report_the_edges(self):
        h = self.h
        h.claim()
        w = self.w
        h.speak()
        self.beat()
        h.press('_left')
        self.assertEqual(h.announce(), 'Primera baronía.')
        self.assertEqual(w.selected, 0)
        h.press('_right')
        h.hud_pulse()
        self.assertEqual((w.selected, w.log), (1, ['Newport']))
        self.assertEqual(h.e.values['aac_co_cat'], 'holding')
        self.assertEqual(h.e.values['aac_co_cursor'], 'barony')
        self.assertEqual(h.speak(), 'Posesión seleccionada. Newport, Tu posesión Ciudad. Intro: abrir el título del condado.')
        self.beat()
        h.press('_right')
        self.assertEqual(w.selected, 2)
        self.beat()
        h.press('_right')
        self.assertEqual(w.selected, 2)
        self.assertEqual(h.announce(), 'Última baronía.')
        h.press('_left')
        self.assertEqual(w.selected, 1)

    def test_moving_to_a_barony_without_holder_announces_it(self):
        """Prueba del jugador del 5 de diciembre de 2026: Derecha hasta Bangor (sin titular) no decía nada."""
        h = self.h
        h.claim()
        h.speak()
        self.beat()
        h.press('_right')
        h.hud_pulse()
        h.speak()
        self.beat()
        h.press('_right')
        h.hud_pulse()
        self.assertEqual(self.w.selected, 2)
        self.assertEqual(h.e.values['aac_co_cursor'], 'barony_free')
        self.assertEqual(h.speak(), 'Posesión seleccionada. Yarmouth, sin titular. Intro: abrir el título del condado.')

    def test_only_the_statuses_the_window_shows_are_read(self):
        """CK3 1.21 deja el terreno en GetHoldingStatuses sin mostrarlo: era un elemento mudo tras «Terreno»."""
        h = self.h
        legend = Obj(IsTerrainType=False, IsEpidemic=False, IsLegend=True, GetLegend=Obj(GetName='La espada del rey'))
        self.w.view.GetHoldingStatuses = self.w.view.GetHoldingStatuses + [legend]
        self.w.legends = [legend]
        h.claim()
        h.speak()
        self.beat()
        h.press('_right')
        h.hud_pulse()
        h.speak()
        spoken = [h.speak('_down') for _ in range(4)]
        self.assertEqual(spoken[:2], ['Terreno: Colinas.', 'Leyenda: La espada del rey.'])
        self.assertNotIn(None, spoken)

    def test_districts_follow_the_holding_and_open_with_enter(self):
        """Prueba del jugador del 5 de diciembre de 2026: tras «Posesión seleccionada», Av Pág no llegaba a construir."""
        h = self.h
        h.claim()
        h.speak()
        for _ in range(3):
            h.speak('zoom_in')
        spoken = h.speak('zoom_in')
        self.assertEqual(spoken, 'Distritos. Distrito de la posesión: Castillo, se puede construir o mejorar un edificio. Intro: abrir.')
        rows = [h.speak('_down') for _ in range(6)]
        self.assertEqual(rows, [
            'Gran edificio: Gran mezquita, en ruinas. Intro: abrir.',
            'Distrito 1: Granjas, en construcción, queda 3 meses. Ctrl+Intro: cancelar.',
            'Distrito 2: Mercado, en cola: 3 meses. Ctrl+Intro: cancelar.',
            'Distrito 3: Cantera, en ruinas. Intro: abrir.',
            'Distrito 4: casilla vacía, se puede construir un distrito. Intro: elegir un distrito.',
            'Distrito 5: casilla vacía, no disponible.'])
        h.press('confirm')
        self.assertEqual(h.announce(), 'Hace falta más prosperidad.')

    def read_districts(self, *items):
        """Lo que se oye al recorrer las casillas dadas, tras el distrito de la posesión y el gran edificio."""
        self.w.districts[0][1:] = items
        self.w.view.HasGreatDistrictSlot = False
        self.goto('holding_built', 'districts')
        first = self.h.speak()
        return [first, *(self.h.speak('_down') for _ in items)]

    def test_districts_say_their_additional_buildings_and_free_slots(self):
        """0.26.2 (pedido del jugador: «lo que se lee debe ser fiel a lo que se ve»): los cuadritos bajo cada casilla."""
        self.w.districts[0][0] = district('built', 'Castillo', buildings=2, free=1)
        spoken = self.read_districts(
            district('built', 'Granjas'), district('built', 'Ovejas', buildings=2), district('built', 'Aldeas', free=1),
            district('built', 'Mercado', buildings=3, free=2, IsRecommendedConstruction=True),
            district('building', 'Cantera', HasDistrict=True, free=1), district('queued', 'Puerto', HasDistrict=True, buildings=2),
            district('ruined', 'Molino', buildings=3))
        self.assertEqual(spoken, [
            'Distrito de la posesión: Castillo, 1 edificio adicional, 1 casilla libre. Intro: abrir.',
            'Distrito 1: Granjas. Intro: abrir.',
            'Distrito 2: Ovejas, 1 edificio adicional. Intro: abrir.',
            'Distrito 3: Aldeas, 1 casilla libre. Intro: abrir.',
            'Distrito 4: Mercado, 2 edificios adicionales, 2 casillas libres, recomendado. Intro: abrir.',
            'Distrito 5: Cantera, 1 casilla libre, en construcción, queda 3 meses. Ctrl+Intro: cancelar.',
            'Distrito 6: Puerto, 1 edificio adicional, en cola: 3 meses. Ctrl+Intro: cancelar.',
            'Distrito 7: Molino, 2 edificios adicionales, en ruinas. Intro: abrir.'])

    def test_only_the_holding_district_hides_its_slots_while_building(self):
        """La ventana cambia los cuadritos del castillo por la barra de la obra; los demás distritos los conservan."""
        self.w.districts[0][0] = district('built', 'Castillo', buildings=2, free=1, IsConstructingBuilding=True)
        spoken = self.read_districts(district('built', 'Granjas', buildings=2, free=1, IsConstructingBuilding=True))
        self.assertEqual(spoken, [
            'Distrito de la posesión: Castillo, construyendo un edificio. Intro: abrir.',
            'Distrito 1: Granjas, 1 edificio adicional, 1 casilla libre, construyendo un edificio. Intro: abrir.'])

    def test_breakdowns_unfold_with_enter_and_list_their_values(self):
        h = self.h
        h.claim()
        h.speak()
        h.speak('zoom_in')
        self.assertEqual(h.speak(), None)
        h.e.values['aac_co_cursor'] = 'control'
        h.e.values['aac_co_sig'] = ''
        h.press('confirm')
        self.assertEqual(h.announce(), 'Desglose desplegado.')
        self.assertEqual(h.speak('_down'), 'Control base, al que tiende: Nivel 8, 90.')
        self.assertEqual(h.speak('_down'), 'Base: 90.')
        self.assertEqual(h.speak('_down'), 'Cambio mensual: +0,5.')
        self.assertEqual(h.speak('_down'), 'Base: +0,5.')
        self.goto('control', 'stats')
        h.press('confirm')
        self.assertEqual(h.announce(), 'Desglose plegado.')

    def test_breakdown_reads_only_its_first_level(self):
        """0.26.1 (volcado ck3_20261231_101304): los subvalores de un subvalor se liberan al recalcularse; leerlos cierra CK3."""
        h = self.h
        h.claim()
        h.e.values['aac_campaign_focus'] = 'county'
        h.e.values['aac_co_ex_prosperity'] = 'true'
        h.e.values['aac_co_cat'] = 'stats'
        h.e.values['aac_co_cursor'] = 'prosperity'
        h.e.values['aac_co_sig'] = ''
        # «Edificios» tiene dentro «Mercado: +1», que no se recorre.
        self.assertEqual(h.speak('_down'), 'Edificios: +1.')
        # 0.9.0: en CK3 1.21 la prosperidad es el último de los tres datos; le sigue la cultura.
        # 0.16.4: la cultura pasó al Resumen; sin nada detrás, el cursor sigue en la última fila.
        self.assertEqual(h.speak('_down'), 'Edificios: +1.')
        self.assertEqual(h.speak('_up'), 'Prosperidad: 8. 3/10. Intro: plegar el desglose.')

    def test_stats_follow_the_window_order_opinion_control_prosperity(self):
        h = self.h
        self.goto('opinion', 'stats')
        self.assertEqual(h.speak(), 'Opinión popular: 11, tiende a -5. Intro: desplegar el desglose.')
        self.assertEqual(h.speak('_down'), 'Control: Control absoluto. Intro: desplegar el desglose.')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True), 'Control del condado: Nivel 9, Control absoluto 3/3. -5 % de impuestos')
        self.assertEqual(h.speak('_down'), 'Prosperidad: 8. 3/10. Intro: desplegar el desglose.')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True), 'Prosperidad actual: 8/100. 3/10. +4 % de impuestos')

    def test_winter_and_terrain_follow_the_barony_name(self):
        """0.9.0: en CK3 1.21 invierno y terreno son datos propios de la ventana, no estados de la posesión."""
        h = self.h
        self.w.winter = 2
        h.e.environment['Localize'] = lambda key: {'TERRAIN_NORMAL_WINTER': 'Invierno normal'}.get(key, key)
        self.goto('barony', 'holding')
        h.speak()
        self.assertEqual(h.speak('_down'), 'Invierno normal.')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True), 'Severidad invernal: Normal. -10 % de suministros')
        self.assertEqual(h.speak('_down'), 'Terreno: Colinas.')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True), 'Colinas. Defensa +2')

    def goto(self, key, category):
        h = self.h
        h.claim()
        h.e.values['aac_co_cat'] = category
        h.e.values['aac_co_cursor'] = key
        h.e.values['aac_co_sig'] = ''

    def test_phase_two_actions_use_enter_or_ctrl_enter_and_announce_themselves(self):
        h = self.h
        view = self.w.view
        # Capital del condado: Ctrl+Intro la traslada.
        view.CanSetCountyCapital = True
        self.goto('set_county_capital', 'holding')
        self.assertEqual(h.speak(), 'Se puede trasladar aquí la capital del condado. Ctrl+Intro: trasladarla.')
        h.press('_ctrl_return', IsCtrlDown=True)
        self.assertEqual(self.w.log, ['county capital'])
        self.assertEqual(h.announce(), 'Capital del condado trasladada.')
        # Baronía sin posesión: Intro abre la elección del tipo; en construcción, Ctrl+Intro cancela.
        self.w.selected = 2
        view.CanNewHoldingBeConstructed = True
        view.IsSelectingHoldingType = False
        self.goto('vacant', 'holding')
        self.assertIn('Intro: elegir el tipo', h.speak())
        h.press('confirm')
        self.assertEqual(self.w.log[-1], 'construct holding')

    def test_barony_rows_say_the_terrain(self):
        h = self.h
        h.claim()
        h.e.values['aac_co_cat'] = 'baronies'
        h.e.values['aac_co_cursor'] = 'barony_rows/0'
        h.e.values['aac_co_sig'] = ''
        spoken = [h.speak('_down') for _ in range(4)]
        text = '\n'.join(s for s in spoken if s)
        self.assertIn('terreno Colinas', text)

    def test_header_buttons_announce_themselves(self):
        h = self.h
        self.goto('goto', 'summary')
        self.assertEqual(h.speak(), 'Ir a la capital del condado en el mapa. Intro: centrar el mapa.')
        h.press('confirm')
        self.assertEqual(self.w.log, ['pan'])
        self.assertEqual(h.announce(), 'Mapa centrado en la capital del condado.')
        self.goto('next', 'summary')
        self.assertEqual(h.speak(), 'Ir a la siguiente posesión. Intro: ir.')
        h.press('confirm')
        self.assertEqual(self.w.log[-1], 'next')
        # OpenFromViewHistory es una función global sin paréntesis: el evaluador no la registra, solo se comprueba la lectura.
        self.goto('back', 'summary')
        self.assertEqual(h.speak(), 'Volver a la vista anterior. Intro: volver.')

    def holding_lines(self, count=40):
        self.goto('barony', 'holding')
        spoken = [self.h.speak()]
        spoken += [self.h.speak('_down') for _ in range(count)]
        return [line for line in spoken if line]

    def test_barony_name_opens_its_title_with_enter(self):
        """1.13.1: Intro sobre «Posesión seleccionada» hace el clic del escudo de la baronía (fallo conocido desde 0.9.0)."""
        h = self.h
        self.goto('barony', 'holding')
        self.assertEqual(h.speak(), 'Carisbrooke, Tu posesión Castillo, capital del condado. Intro: abrir el título del condado.')
        h.press('confirm')
        self.assertEqual(self.w.log, [('title', '')])

    def test_only_the_players_realm_capital_is_yours(self):
        """0.19.2, sesión 9e8092ff: la capital de Oriel, de otro gobernante, decía «capital de tu reino»."""
        self.w.realm_capital = True
        for holder, expected in ((None, 'capital de tu reino'), (Loose(GetUINameNoTooltip='Conde Domnall', IsLocalPlayer=False, IsOtherLiegeOrAbove=lambda who: False), 'capital del señorío')):
            self.w.holder = holder
            self.goto('barony', 'holding')
            self.assertEqual(self.h.speak(), f'Carisbrooke, Tu posesión Castillo, {expected}. Intro: abrir el título del condado.')

    def test_road_is_read_like_the_window(self):
        """1.13.1: el camino solo se lee con nivel o con un cambio en curso, como hbox_holding_road_indicator."""
        h = self.h
        self.assertFalse(any(line.startswith('Camino') for line in self.holding_lines()))
        self.w.road.GetTier = 1
        self.w.road.IsImproving = True
        self.goto('road', 'holding')
        self.assertEqual(h.speak(), 'Camino: Sendero, nivel 1 de 3, mejorando.')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True),
                         '+5 % de suministros. Rutas comerciales activas: 1. Mejorará en 2 años.')
        self.assertEqual(h.speak('_up'), 'Terreno: Colinas.')

    def test_settlement_size_and_market_follow_the_window(self):
        """1.13.1: tamaño del asentamiento con su desglose y botón del mercado (Intro abre la ventana del mercado)."""
        h = self.h
        lines = self.holding_lines()
        self.assertIn('Tamaño del asentamiento: Aldea, nivel 3 de 9. Tendencia mensual: +0,2. Intro: desplegar el desglose.', lines)
        self.assertIn('Mercado: Mercado de Wessex. Prioridad 1. Intro: ver el mercado.', lines)
        self.goto('size', 'holding')
        h.speak()
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True), '+10 % de levas. Progreso del tamaño: 4 de 6. Tamaño base: 5. Suministro de alimentos: 4 de 6')
        self.goto('market', 'holding')
        h.speak()
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True),
                         'Carisbrooke es la posesión número 1 en cubrir sus necesidades en Mercado de Wessex. Earldom de Wight '
                         'es el condado número 2 en ser atendido y, dentro de él, Carisbrooke es la posesión número 1.')
        h.press('confirm')
        self.assertEqual(self.w.log, [('trade_market_window', 'market')])
        # Sin mercado válido, el botón no está.
        self.w.market.IsValid = False
        self.assertFalse(any(line.startswith('Mercado') for line in self.holding_lines()))

    def test_production_and_market_needs_follow_the_prosperity(self):
        """1.13.1: producción, producción posible y necesidades sin cubrir, como en la cabecera de la ventana."""
        h = self.h
        view = self.w.view
        view.GetProductionItems = [Obj(GetTradeGoodType=Obj(GetName='Lana', GetNameNoTooltip='Lana'),
                                       GetProductionBreakdown=breakdown('+60', sub_value('Pastos', '+60')))]
        self.w.county.GetPotentialTradeGoodTypes = [Obj(GetName='Sal')]
        need = lambda name, unmet: Obj(IsCategory=False, GetTradeGoodType=Obj(GetName=name), GetTotalUnmet=unmet,
                                       GetHoldings=[1, 2], IsExploited=False)
        view.GetMarketNeeds = [need('Grano', 3)]
        view.GetHiddenMarketNeeds = [need('Pieles', 1)]
        self.goto('prosperity', 'stats')
        h.speak()
        spoken = [h.speak('_down') for _ in range(6)]
        self.assertEqual(spoken, ['Producción: Lana +60. Intro: desplegar el desglose.', 'Producción posible: Sal.',
                                  'Necesidades sin cubrir de tus posesiones en Mercado de Wessex: 1.',
                                  'Grano: faltan 3,0.', 'Y 1 más:', 'Pieles: faltan 1,0.'])
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True), 'Posesiones tuyas que lo necesitan: 2')

    def test_culture_rite_and_modifiers_follow_the_holder_in_the_summary(self):
        """0.16.4: petición del jugador; estaban al final de las estadísticas, tras la producción."""
        h = self.h
        self.w.county.GetRite.Self = 'insular'
        self.goto('holder', 'summary')
        h.speak()
        self.assertEqual(h.speak('_down'), 'Cultura: anglosajona.')
        self.assertIn('Herencia: germánica. Idioma: inglés antiguo', h.speak('_shift_v', IsShiftDown=True))
        self.assertEqual(h.speak('_down'), 'Rito: Rito romano, distinto del tuyo.')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True),
                         'Rito romano, rito de la fe cristiana. Rito principal. El rito de Roma.')
        self.assertEqual(h.speak('_down'), 'Granja próspera.')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True), '+10% impuestos. Quedan 3 años')
        self.assertTrue(h.speak('_down').startswith('De iure'))
        stats = {s.key for s in co.STATS}
        self.assertFalse(stats & {'culture', 'rite', 'modifiers_rows'})

    def test_modifier_without_a_tag_keeps_its_description(self):
        h = self.h
        self.w.view.GetCountyModifiers[0].HasTooltipDataByTag = lambda tag: False
        self.goto('modifiers_rows/0', 'summary')
        self.assertEqual(h.speak(), 'Granja próspera. 1 de 1.')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True), '+10% impuestos')

    def test_opinion_separates_the_current_value_from_its_baseline(self):
        """0.16.4: se decía la base (AccessOpinion) como opinión actual. Leinster: 11 en la ventana, +14 en la voz."""
        h = self.h
        self.goto('opinion', 'stats')
        h.speak()
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True),
                         'Opinión popular del condado hacia ti: Neutral, 11. Sin efectos')
        h.e.values['aac_co_ex_opinion'] = 'true'
        self.goto('opinion', 'stats')
        h.speak()
        self.assertEqual([h.speak('_down') for _ in range(5)],
                         ['Opinión base, a la que tiende: Descontento, -5.', 'Impuestos: -3.', 'Religión: -2.',
                          'Cambio mensual: -0,5.', 'Tendencia base: -0,5.'])
        self.w.county.GetCurrentOpinion = -5
        self.goto('opinion', 'stats')
        self.assertEqual(h.speak(), 'Opinión popular: -5. Intro: plegar el desglose.')

    def test_production_unfolds_the_focused_good(self):
        h = self.h
        good = lambda name: Obj(GetTradeGoodType=Obj(GetName=name, GetNameNoTooltip=name),
                                GetProductionBreakdown=breakdown('+60', sub_value('Pastos de ' + name, '+60')))
        self.w.view.GetProductionItems = [good('Lana'), good('Queso')]
        self.goto('production_rows/0', 'stats')
        h.speak()
        self.assertEqual(h.speak('confirm'), 'Desglose desplegado.')
        self.assertEqual(h.speak('_down'), 'Pastos de Lana: +60.')
        self.assertEqual(h.speak('_down'), 'Producción: Queso +60. Intro: desplegar el desglose.')

    def test_dejure_titles_open_their_view_with_enter(self):
        """0.6.7: Intro sobre un título de iure llama al clic del escudo nativo (DefaultOnCoatOfArmsClick)."""
        h = self.h
        self.w.view.GetDeJureLieges[0].GetID = 77
        self.h.e.environment['DefaultOnCoatOfArmsClick'] = lambda ident: self.w.log.append(('title', ident))
        self.goto('jure/0', 'summary')
        self.assertEqual(h.speak(), 'De iure: Ducado de Wessex. Intro: abrir el título. 1 de 1.')
        h.press('confirm')
        self.assertEqual(self.w.log, [('title', 77)])

    def test_next_county_is_refused_with_a_reason_when_unavailable(self):
        self.w.view.CanGoToNextCounty = False
        self.goto('next', 'summary')
        self.assertEqual(self.h.speak(), 'Ir a la siguiente posesión. No disponible: no hay otra posesión.')
        self.h.press('confirm')
        self.assertEqual(self.w.log, [])

    def test_terrain_status_follows_the_barony_name(self):
        h = self.h
        self.goto('barony', 'holding')
        h.speak()
        self.assertEqual(h.speak('_down'), 'Terreno: Colinas.')

    def test_faction_goes_to_the_factions_and_closes_the_view(self):
        h = self.h
        view = self.w.view
        view.IsInFaction = True
        view.GetFaction = Loose(GetName='Rebeldes')
        view.GetAllFactionNames = 'Rebeldes'
        self.goto('faction', 'stats')
        self.assertEqual(h.speak(), 'El condado apoya a la facción Rebeldes. Intro: ir a las facciones.')
        h.press('confirm')
        self.assertEqual(self.w.log, ['faction', 'close'])

    def test_audit(self):
        source = co.SHEET.announce_native((GAME / co.SOURCE).read_text(encoding='utf-8-sig'), GUI, BINDINGS)
        self.assertEqual(co.SHEET.audit(source, GUI, BINDINGS), [])

    def test_the_sheet_sits_over_the_main_tabs_and_under_the_character_sheet(self):
        layers = [(s.focus, s.layer) for s in campaign_sheets.SHEETS]
        order = [focus for focus, _ in layers]
        self.assertEqual(dict(layers)['county'], 'maintab')
        for later in ('realm', 'military', 'council', 'decisions'):
            self.assertLess(order.index('county'), order.index(later))
        self.assertEqual(dict(layers)['character'], 'sidebar')

    def test_member_names_exist_in_engine_or_native_gui(self):
        sheet = co.SHEET.window_widgets('x') + co.SHEET.hud_widgets('x')
        names = set(re.findall(r'\.(Get\w+|Is\w+|Has\w+|Can\w+|Calc\w+|Access\w+|Uses\w+|Potential\w+|OnClick|Self)\b', sheet))
        dumps = ROOT / 'runtime/probe/logs/data_types'
        known = ''.join(p.read_text(encoding='utf-8', errors='replace') for p in dumps.glob('*.txt')) if dumps.exists() else ''
        # 0.9.0: el volcado de data_types es de 1.20; la GUI de CK3 1.21 aporta los nombres nuevos (CanConstructAnyDistrict).
        known += ''.join(p.read_text(encoding='utf-8-sig', errors='replace') for p in (GAME / 'game/gui').rglob('*.gui'))
        # GetRemainingConstructionTime (DISTRICT_TT_CONSTRUCTING) solo aparece en la localización.
        known += ''.join(p.read_text(encoding='utf-8-sig', errors='replace')
                         for p in (GAME / 'game/localization/english').rglob('*.yml'))
        missing = sorted(n for n in names if not re.search(r'\b' + n + r'\b', known))
        self.assertEqual(missing, [])

    def test_no_district_name_is_read_for_empty_slots(self):
        """Los productores de una casilla vacía no nombran el distrito (no existe: leerlo cerraría el juego)."""
        for suffix, condition, text, detail in co.district_states('GUIDistrictItem', "'x'"):
            if suffix.startswith('empty'):
                self.assertNotIn('GetCurrentOrConstrucingDistrict', text + detail)

    def test_slot_counters_are_read_only_where_a_district_exists(self):
        """0.26.2: el juego solo pide los dos contadores con HasDistrict; Select_CString no cortocircuita."""
        reads = lambda text: 'GetNumberOfBuildings' in text or 'GetNumberOfFreeBuildingSlots' in text
        for holding in (False, True):
            for suffix, condition, text, detail in co.district_states('GUIDistrictItem', "'x'", holding):
                self.assertEqual(reads(text), suffix == 'built' or suffix.endswith('_slots'), suffix)
                self.assertFalse(reads(condition + detail), suffix)
                if suffix.endswith('_slots'):
                    self.assertTrue(condition.endswith(', GUIDistrictItem.HasDistrict)'), suffix)
        # Cada productor cuelga de un contenedor visible solo con su estado: sin él correría una vez al crearse la casilla.
        segments = [s for c in co.CATEGORIES if c.key == 'districts' for s in c.segments]
        self.assertTrue(segments)
        self.assertTrue(all(s.lazy for s in segments))
        widgets = co.SHEET.window_widgets('x')
        rows = next(s for s in segments if s.key == 'district_rows')
        for n, variant in enumerate(rows.variants):
            self.assertRegex(widgets, re.escape(f'name = aac_co_district_rows_v{n}_lazy size = {{ 1 1 }} alwaystransparent = yes') +
                             r'\s+' + re.escape(f'visible = "[{variant.condition}]"') +
                             rf'\s+widget = \{{ name = aac_co_district_rows_v{n}_publish ')

if __name__ == '__main__':
    unittest.main()
