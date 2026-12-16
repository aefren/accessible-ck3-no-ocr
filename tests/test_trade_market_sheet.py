"""Ventana de un mercado (trade_market_window, window_trade_market.gui) con el motor de hojas (0.10.3, AACTM1)."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'companion'), str(ROOT / 'tests')]
from build_mod import GAME  # noqa: E402
from gui_source import parse  # noqa: E402
from sheet_engine import key_bindings  # noqa: E402
from sheet_harness import Obj  # noqa: E402
from test_main_tab_sheets import environment, harness, person  # noqa: E402
import trade_market_sheet as tm  # noqa: E402

W, M, G, C = 'TradeMarketWindow', 'TradeMarket', 'TradeGoodType', 'TradeGoodCategory'
CONTEXTS = {'GetAllTollLevels': 'TollLevel', f'{W}.GetDistributionRoutes': 'TradeRouteItem',
            f'{W}.GetProfitRoutes': 'TradeRouteItem', 'GetBasicNeedTradeGoodCategories': C,
            'GetNonBasicNeedTradeGoodCategories': C, f'{C}.GetTradeGoodTypes': G,
            "DataModelFirst(GetBasicNeedTradeGoodCategories, '(int32)1')": C,
            'GetBasicTradeGoodsAloneInNeedCategory': G, 'GetNonBasicTradeGoodsAloneInNeedCategory': G,
            'TradeNeedsList.GetHoldings': 'TradeNeedsHolding',
            f'{W}.GetActiveSideMerchants': 'TradeMarketMerchant'}
DATACONTEXTS = {f'{M}.GetOwner': 'Character', f'{M}.GetLocationTitle.GetProvince.GetHolding': 'Holding',
                f'{M}.GetTollLevelForCharacter( GetPlayer )': 'TollLevel', 'TradeRouteItem.GetTradeRoute': 'TradeRoute',
                f'{W}.GetSelectedTradeGoodType': G, 'TradeMarketMerchant.GetMerchant': 'Character'}
LOC = {'CHANGE_TOLL_LEVEL_BUTTON': 'Cambiar la política de peaje', 'TRADE_MARKET_MISC_CATEGORY': 'Varios',
       'MARKET_WINDOW_GOOD_NEEDS_TITLE': 'Necesidades', 'MARKET_WINDOW_GOOD_BUYERS_TITLE': 'Compran',
       'MARKET_WINDOW_GOOD_SELLERS_TITLE': 'Venden', 'MARKET_WINDOW_SELECT_GOOD': 'Elige un bien',
       'TRADE_GOOD_NOT_IN_MARKET': 'No se comercia en este mercado', 'MARKET_WINDOW_PLAYER_HOLDINGS': 'Tus posesiones',
       'MARKET_WINDOW_NO_TRADERS_BUYING': 'Nadie lo compra', 'MARKET_WINDOW_NO_TRADERS_SELLING': 'Nadie lo vende'}


def good(name: str) -> Obj:
    return Obj(GetNameNoTooltip=name, GetName=name, PlaySelectSound=None)


def toll(name: str, index: int, route_rate: float, market_rate: float) -> Obj:
    return Obj(GetName=name, GetDatabaseIndex=index, GetRouteOwnerTollRate=route_rate, GetMarketOwnerTollRate=market_rate)


def holding(name: str, priority: int, shown: bool = True, collapsed: int = 0) -> Obj:
    return Obj(GetDisplayName=name, GetMarketPriority=priority, IsShown=shown, StandsInForCollapsedBaronies=bool(collapsed),
               GetCollapsedBaroniesCount=collapsed)


class MarketWindow(Obj):
    """TradeMarketWindow con el bien y el peaje elegidos, que cambian al llamarse como en la ventana nativa."""

    def __init__(self, test, **values):
        super().__init__(**values)
        self.__dict__['test'] = test

    @property
    def HasSelectedTradeGoodType(self):
        return self.test.good is not None

    @property
    def GetSelectedTradeGoodType(self):
        return self.test.good

    def SetSelectedTradeGoodType(self, kind):
        self.test.choose(kind)
        self.test.log.append(('good', kind.GetName))

    @property
    def GetSelectedTollIndex(self):
        return self.test.toll

    def SetSelectedTollIndex(self, index):
        self.test.toll = index
        self.test.log.append(('toll', index))

    @property
    def ToggleNeedsListScope(self):
        self.test.log.append('scope')

    @property
    def IsShowingNeeds(self):
        return self.test.tab == 'needs'

    @property
    def IsShowingBuyers(self):
        return self.test.tab == 'buyers'

    @property
    def IsShowingSellers(self):
        return self.test.tab == 'sellers'


class TradeMarketSheetTests(unittest.TestCase):
    def setUp(self):
        self.log, self.popups, self.opened, self.good, self.toll, self.tab = [], [], [], None, 1, 'needs'
        wheat, rice, salt, silk, spices = (good(n) for n in ('Trigo', 'Arroz', 'Sal', 'Seda', 'Especias'))
        self.wheat, self.silk = wheat, silk
        cereals = Obj(GetName='Cereales', GetTradeGoodTypes=[wheat, rice])
        alone = Obj(GetName='Sal', GetTradeGoodTypes=[salt])
        luxury = Obj(GetName='Lujo', GetTradeGoodTypes=[silk, spices])
        balances = {'Trigo': -2.5, 'Arroz': 0.5, 'Sal': 3, 'Seda': 1.25}
        low, normal = toll('Peaje bajo', 0, 0.05, 0.03), toll('Peaje normal', 1, 0.1, 0.07)
        me = person('Harold', 1, IsLocalPlayer=True, GetShortUIName='tú', GetNameNoTooltip='Harold')
        self.trader = person('Nemoj', 2, GetUINameNotMeNoTooltip='Nemoj')
        roads = Obj(GetNameNoTooltip='Ruta del ámbar', GetOwner=Obj(GetShortUIName='Nemoj'))
        self.market = Obj(
            GetNameNoTooltip='Mercado de Uppsala', GetOwner=me,
            GetLocationTitle=Obj(GetProvince=Obj(GetHolding=Obj(GetName='Castillo de Uppsala'))), GetAvgProsperity=42,
            GetTollLevelForCharacter=lambda who: normal, GetTollLevel=normal, GetCurrentTradePostCount=2,
            GetMaxTradePostCount=5, GetDistributionRouteCount=1, GetProfitRouteCount=0,
            HasTradeBalanceForGood=lambda kind: kind.GetName in balances,
            GoodIsUnderMonopoly=lambda kind: kind.GetName == 'Seda', GetCategoryMonopoly=lambda kind: Obj(IsValid=False),
            PlayerHasHoldingsInMarket=True, GetBuyPriceForGood=lambda kind, who: 1.5, GetSellPriceForGood=lambda kind, who: 1.2)
        self.window = MarketWindow(
            self, GetLastTollIncome=2.5, GetPredictedTollIncome=lambda level: {0: 1.0, 1: 2.5}[level.GetDatabaseIndex],
            ChangeTollLevelCommand=Obj(name='peaje'), GetDistributionRoutes=[Obj(GetTradeRoute=roads)], GetProfitRoutes=[],
            GetDisplayBalanceForGood=lambda kind: balances.get(kind.GetName, 0),
            GetDisplayBalanceForCategory=lambda kind: {'Cereales': -2}.get(kind.GetName, 1),
            HasPlayerUnmetNeedsForGood=lambda kind: kind.GetName == 'Trigo',
            HasPlayerUnmetNeedsForCategory=lambda kind: kind.GetName == 'Cereales',
            ShowsSurplusFlowForGood=lambda kind: balances.get(kind.GetName, 0) > 0,
            GetSurplusFlowForGood=lambda kind: 4, GetDeficitFlowForGood=lambda kind: 3, HasSellingSide=False, HasBuyingSide=True,
            GetActiveSideMerchants=[Obj(GetMerchant=self.trader, GetSelectedGoodTradeAmount=3.5)])
        self.needs = Obj(ShouldShowNoNeedMessage=False, DoesMarketNeedGood=False, IsShowingWholeMarket=False,
                         ShouldShowHoldings=True, GetHoldings=[
                             holding('Sigtuna', 1), holding('Birka', 4, shown=False), holding('', 0, shown=False, collapsed=3)])
        env = environment(('trade_market_window',), self.opened)
        env.update(Localize=lambda key: LOC.get(key, key), GetAllTollLevels=[low, normal],
                   IsValidCommand=lambda command: True, GetCommandDesc=lambda command: '',
                   CreateCommandPopup=lambda command: self.popups.append(command.name),
                   GetBasicNeedTradeGoodCategories=[cereals, alone], GetNonBasicNeedTradeGoodCategories=[luxury],
                   GetBasicTradeGoodsAloneInNeedCategory=[salt], GetNonBasicTradeGoodsAloneInNeedCategory=[],
                   ObjectsEqual=lambda a, b: a is b, PdxGuiTriggerAllAnimations=lambda name: None, TradeNeedsList=self.needs,
                   SelectLocalization=lambda condition, yes, no: LOC.get(yes if condition else no, yes if condition else no),
                   DataModelFirst=lambda model, count: list(model)[:int(str(count).replace('(int32)', ''))])
        self.h = harness(self, tm, CONTEXTS, DATACONTEXTS, TradeMarketWindow=self.window, TradeMarket=self.market, **env)

    def choose(self, kind):
        """El bien elegido es también el TradeGoodType de la raíz (datacontext GetSelectedTradeGoodType)."""
        self.good = kind
        self.h.e.environment['TradeGoodType'] = kind

    def read_names(self):
        """Un pase del lector de nombres de la línea enfocada (list_text): marca, reinicio, cada bien y cierre."""
        for stage in ('_mark', '_reset', '_row', '_complete'):
            for block, context in self.h.live():
                for state in block.children:
                    if state.kind == 'state' and state.get('name') == tm.NAMES + stage:
                        self.h.execute(state, **context)

    def line(self, shortcut: str | None = None, **modifiers):
        """Lo que se dice al llegar a una línea de categoría: nada hasta que el lector lee sus bienes."""
        self.assertIsNone(self.h.speak(shortcut, **modifiers))
        self.read_names()
        return self.h.speak()

    def test_native_window_generates_and_cedes_the_toll_button(self):
        gui = GAME / 'game/gui'
        bindings = key_bindings((gui / 'shortcuts.shortcuts').read_text(encoding='utf-8-sig'))
        source = (GAME / tm.SOURCE).read_text(encoding='utf-8-sig')
        self.assertEqual(tm.SHEET.audit(source, gui, bindings), [])
        generated = tm.SHEET.announce_native(tm.adapt_window(source, 'test'), gui, bindings)
        parse(generated)
        self.assertIn('AACTM1', generated)
        self.assertEqual(tm.SHEET.ceded, (f'[{tm.TOLL_POPUP}]',))

    def test_market_rows_and_toll_choice(self):
        h = self.h
        h.claim()
        owner = 'Dueño del mercado: Harold (tú).'
        self.assertEqual(h.speak(), owner)
        h.press('confirm')
        self.assertEqual(self.opened, [1])
        said = [h.speak('_down') for _ in range(4)]
        self.assertEqual(said, ['Capital del mercado: Castillo de Uppsala.', 'Prosperidad media: 42.',
                                'Peaje: Peaje normal. Ingresos de peaje: 2,5.',
                                'Peaje bajo. Paga el dueño de la ruta: 5%. Recibe el dueño del mercado: 3%. Ingresos previstos: 1,0.'])
        # Intro elige el nivel, como las flechas de la subventana nativa; el comando del botón lo confirma.
        h.press('confirm')
        self.assertEqual(h.announce(), 'Elegido: Peaje bajo.')
        self.assertEqual(self.log, [('toll', 0)])
        self.assertEqual(h.speak('_down'), 'Peaje normal, actual. Paga el dueño de la ruta: 10%. Recibe el dueño del mercado: 7%. '
                                           'Ingresos previstos: 2,5.')
        self.assertEqual(h.speak('_down'), 'Cambiar la política de peaje.')
        h.press('confirm')
        self.assertEqual(self.popups, ['peaje'])
        said = [h.speak('_down') for _ in range(5)]
        self.assertEqual(said, ['Puestos comerciales: 2 de 5.', 'Rutas de distribución: 1.', 'Ruta del ámbar. Nemoj.',
                                'Rutas de beneficio: 0.', 'Rutas de beneficio: 0.'])
        self.assertEqual(h.speak('_home'), owner)
        self.assertEqual(h.speak('_end'), 'Rutas de beneficio: 0.')

    def test_foreign_market_hides_the_tolls(self):
        self.market.__dict__['GetOwner'] = person('Nemoj', 2, GetShortUIName='duque Nemoj', GetNameNoTooltip='Nemoj')
        h = self.h
        h.claim()
        self.assertEqual(h.speak(), 'Dueño del mercado: Nemoj.')
        h.speak('_down')
        h.speak('_down')
        self.assertEqual(h.speak('_down'), 'Peaje: Peaje normal.')
        self.assertEqual(h.speak('_down'), 'Puestos comerciales: 2 de 5.')

    def test_goods_lines_and_selection(self):
        h = self.h
        h.claim()
        h.speak()
        cereals = 'Cereales: -2,0. Lo necesitan tus posesiones. Trigo, Arroz.'
        self.assertEqual(self.line('zoom_in'), f'Bienes comerciales. {cereals}')
        self.assertEqual([h.speak('_right') for _ in range(3)],
                         ['Trigo: -2,5. Lo necesitan tus posesiones.', 'Arroz: +0,5.', 'Arroz: +0,5.'])
        h.press('confirm')
        self.assertEqual(h.announce(), 'Elegido: Arroz.')
        self.assertEqual(self.log, [('good', 'Arroz')])
        self.assertEqual(self.line('_down'), 'Varios: Sal.')
        luxury = 'Lujo. Seda, Especias.'
        self.assertEqual(self.line('_down'), luxury)
        # El grupo Varios vacío del final no existe: Abajo desde la última línea se queda en ella.
        self.assertEqual(h.speak('_down'), luxury)
        self.assertEqual([h.speak('_right'), h.speak('_right')], ['Seda: +1,3. Monopolio.', 'Especias.'])
        self.assertEqual([h.speak('_left'), h.speak('_left')], ['Seda: +1,3. Monopolio.', luxury])
        self.assertEqual(self.line('_home'), cereals)
        self.assertEqual(self.line('_end'), luxury)

    def test_needs_tab_reads_the_chosen_good_and_the_native_holdings_list(self):
        h = self.h
        self.choose(self.wheat)
        h.claim()
        h.speak()
        self.read_names()
        self.assertIsNone(h.speak('zoom_in'))
        self.assertEqual(h.speak('zoom_in'), 'Necesidades. Trigo. Déficit: 3.')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True), 'Precio de compra: 1,5. Precio de venta: 1,2')
        # La posesión oculta (Birka, sin la necesidad) no se dice: la representa la fila de las agrupadas.
        self.assertEqual([h.speak('_down') for _ in range(3)],
                         ['Tus posesiones, activado.', 'Prioridad 1: Sigtuna.', '3 posesiones sin necesidades.'])
        h.speak('_up')
        h.speak('_up')
        h.press('confirm')
        self.assertEqual(self.log, ['scope'])

    def test_needs_tab_says_why_there_is_no_list(self):
        # Los mensajes nativos leen TradeNeedsList dentro de la localización (Localize no usa el contexto): se arman aquí.
        self.needs.__dict__.update(ShouldShowNoNeedMessage=True, DoesMarketNeedGood=True)
        h = self.h
        self.choose(self.wheat)
        h.claim()
        h.speak()
        self.read_names()
        h.speak('zoom_in')
        self.assertEqual(h.speak('zoom_in'), 'Necesidades. Trigo. Déficit: 3. Ninguna de tus posesiones lo necesita en este mercado.')
        self.needs.__dict__['DoesMarketNeedGood'] = False
        self.assertEqual(h.speak('_up'), 'Trigo. Déficit: 3. Este mercado no lo necesita.')

    def test_disabled_tabs_say_the_game_reason(self):
        # Prueba de la 0.10.3: Ctrl+2 quedaba mudo con la pestaña Compran deshabilitada (el bien no tiene excedente).
        h = self.h
        h.claim()
        h.speak()
        h.press('tab_2')
        self.assertEqual(h.announce(), 'Elige un bien.')
        self.choose(self.wheat)
        self.window.__dict__['HasBuyingSide'] = False
        h.press('tab_2')
        self.assertEqual(h.announce(), 'No hay excedente de Trigo que comprar.')
        h.press('tab_3')
        self.assertEqual(h.announce(), 'No hay necesidades de Trigo: no se puede vender.')
        # Con las pestañas habilitadas la tecla es solo del botón nativo.
        self.window.__dict__.update(HasBuyingSide=True, HasSellingSide=True)
        keys = {'IsAltDown': False, 'IsCtrlDown': False, 'IsShiftDown': False}
        self.assertEqual([b.get('name') for b, c in h.live() if b.kind == 'button'
                          and any(x.key == 'shortcut' and x.value in ('tab_2', 'tab_3') for x in b.properties)
                          and h.evaluate(b.get('enabled'), **c, **keys)], [])

    def test_buyers_tab_and_no_good_chosen(self):
        h = self.h
        self.tab = 'buyers'
        h.claim()
        h.speak()
        self.read_names()
        h.speak('zoom_in')
        self.assertEqual(h.speak('zoom_in'), 'Compran. Elige un bien.')
        self.assertEqual(h.speak('_down'), 'Elige un bien.')

    def test_buyers_tab_lists_the_merchants_of_the_chosen_good(self):
        h = self.h
        self.tab = 'buyers'
        self.choose(self.silk)
        h.claim()
        h.speak()
        self.read_names()
        h.speak('zoom_in')
        self.assertEqual(h.speak('zoom_in'), 'Compran. Seda. Superávit: 4.')
        self.assertEqual(h.speak('_down'), 'Nemoj: 3,5.')
        h.press('confirm')
        self.assertEqual(self.opened, [2])


if __name__ == '__main__':
    unittest.main()
