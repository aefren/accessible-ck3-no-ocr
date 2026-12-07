"""Hoja de Comercio 0.10.2 (F5 desde CK3 1.21, window_trade.gui), interacciones de mercado y sonda del planificador."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'companion'), str(ROOT / 'tests')]
from build_mod import GAME  # noqa: E402
from gui_source import parse  # noqa: E402
from sheet_harness import Obj  # noqa: E402
from test_main_tab_sheets import environment, harness, person, player  # noqa: E402
import trade_interaction_sheet as ti  # noqa: E402
import trade_sheet as tr  # noqa: E402
from sheet_engine import key_bindings  # noqa: E402
from test_interaction_sheets import interaction_window, option  # noqa: E402

CONTEXTS = {'TradeWindow.GetDistributionRoutes': 'TradeRouteItem', 'TradeWindow.GetProfitRoutes': 'TradeRouteItem',
            'TradeWindow.GetIssuedCommissionRoutes': 'TradeRouteItem', 'TradeWindow.GetCommissionedRoutes': 'TradeRouteItem',
            'TradeRoute.GetTradeGoods': 'TradeGoodType', 'TradeWindow.GetRelevantTradeMarkets': 'RelevantTradeMarket',
            'TradeMarket.GetRealmNeeds': 'TradeMarketRealmNeed', 'RelevantTradeMarket.GetHoldings': 'RelevantTradeMarketHolding',
            'TradeWindow.GetClientCharacterList.AccessCharacterList.GetList': 'CharacterListItem',
            'RelevantTradeMarketHolding.GetNeeds': 'TradeNeed'}
DATACONTEXTS = {'TradeRouteItem.GetTradeRoute': 'TradeRoute', 'RelevantTradeMarket.GetMarket': 'TradeMarket',
                'RelevantTradeMarketHolding.GetBarony': 'Title', 'CharacterListItem.GetCharacter': 'Character',
                'TradeNeed.GetGood': 'TradeGoodType', 'TradeNeed.GetCategory': 'TradeGoodCategory'}
LOC = {'TRADE_WINDOW_TRADE_ROUTES': 'Rutas comerciales', 'TRADE_WINDOW_TRADE_EXPERIENCE': 'Experiencia comercial',
       'TRADE_WINDOW_CLIENTS': 'Clientes', 'game_concept_distribution_routes': 'Rutas de distribución',
       'EDIT_TRADE_ROUTE_LABEL': 'Editar ruta', 'REMOVE_ROUTE_LABEL': 'Eliminar ruta',
       'TRADE_WINDOW_CREATE_ROUTE_BUTTON': 'Crear ruta', 'TRADE_WINDOW_CREATE_ROUTE_BUTTON_TT': 'Planifica una ruta nueva',
       'YOUR_TRADE_MARKETS_TITLE': 'Tus mercados', 'MARKET_WINDOW_PLAYER_HOLDINGS': 'Tus posesiones',
       'NO_DISTRIBUTION_ROUTES': 'No tienes rutas de distribución', 'TRADE_WINDOW_CLIENTS_EMPTY': 'Sin clientes'}


def good(name: str) -> Obj:
    return Obj(GetName=name)


SALT, WINE, SILK = good('Sal'), good('Vino'), good('Seda')


def route(name: str, sold: dict, suspended: bool = False) -> Obj:
    destroy = Obj(name=f'destruir {name}')
    return Obj(GetNameNoTooltip=name, IsSuspended=suspended, GetSuspendReasonDesc='sus caminos ya no conectan',
               IsCommissionRoute=False, GetTradeGoods=[SALT, WINE, SILK], DestroyTradeRouteCommand=destroy,
               GetSellAmountForGood=lambda kind: sold.get(kind.GetName, 0),
               HasAnyTransactionForGood=lambda kind: kind.GetName in sold)


class Window(Obj):
    """TradeWindow con sus acciones registradas (los onclick se leen como atributos o se llaman)."""

    def __init__(self, log: list, **values):
        super().__init__(**values)
        self.__dict__['log'] = log

    @property
    def PlanNewTradeRoute(self):
        self.log.append('plan')

    def EditTradeRoute(self, route):
        self.log.append(('edit', route.GetNameNoTooltip))


class Relevant(Obj):
    @property
    def ToggleExpanded(self):
        self.__dict__['IsExpanded'] = not self.IsExpanded


class TradeSheetTests(unittest.TestCase):
    def setUp(self):
        self.tab, self.log, self.opened, self.popups = 'routes', [], [], []
        roads = route('Ruta de la sal', {'Sal': 2.5, 'Vino': 1}, suspended=True)
        self.market = Obj(GetNameNoTooltip='Mercado de Uppsala', GetOwner=Obj(IsLocalPlayer=False),
                          GetTollLevelForCharacter=lambda who: Obj(GetName='Peaje normal'),
                          GetLocationTitle=Obj(GetNameNoTooltip='Uppsala'),
                          GetRealmNeeds=[Obj(IsCategory=False, GetTradeGoodType=SALT, GetTotalUnmet=1.25, GetHoldings=[1, 2],
                                             IsExploited=True)])
        needs = [Obj(IsCategory=False, GetGood=Obj(GetName='Pieles')), Obj(IsCategory=True, GetCategory=Obj(GetName='Comodidades')),
                 Obj(IsCategory=False, GetGood=Obj(GetName='Hierro'))]
        holding = Obj(GetMarketPriority=1, GetNeeds=needs,
                      GetBarony=Obj(GetNameNoTooltip='Sigtuna', GetProvince=Obj(GetName='Sigtuna')))
        second = Obj(GetMarketPriority=9, GetNeeds=[Obj(IsCategory=False, GetGood=Obj(GetName='Sal'))],
                     GetBarony=Obj(GetNameNoTooltip='Uppsala', GetProvince=Obj(GetName='Uppsala')))
        self.relevant = Relevant(GetMarket=self.market, GetHoldings=[holding, second], IsExpanded=False)
        clients = [Obj(GetCharacter=person('Ragnar', 7, GetActiveLawInGroupWithFlag=lambda flag: Obj(
            GetNameNoTooltip='Compañía pequeña', GetEffectDescription='Una ruta'),
            GetPlayerInteractionTooltip=lambda key: 'Encargar una ruta', IsPlayerInteractionShown=lambda key: True,
            IsPlayerInteractionValid=lambda key: True, OpenPlayerInteraction=lambda key: self.log.append(('interaction', key))))]
        self.window = Window(
            self.log, IsShowTradeRoutes=False, IsShowTradeExperience=False, IsShowClients=False,
            GetCharacter=Obj(GetCurrentDistributionRouteCount=1, GetMaxDistributionRouteCount=2, GetCurrentProfitRouteCount=0,
                             GetMaxProfitRouteCount=0, GetCurrentIssuedCommissionRouteCount=0,
                             GetCurrentCommissionRouteCount=0, GetMaxCommissionRouteCount=0),
            GetDistributionRoutes=[Obj(GetTradeRoute=roads, GetTimedModifiers=[1])], GetProfitRoutes=[],
            GetIssuedCommissionRoutes=[], GetCommissionedRoutes=[], CanPlanNewTradeRoute=True,
            GetPlanNewTradeRouteDisabledTooltip='', GetRelevantTradeMarkets=[self.relevant],
            GetClientCharacterList=Obj(AccessCharacterList=Obj(GetList=clients), GetTaxContribution=lambda item: 3.4))
        self.sync()
        me = player(IsLandedRuler=True, CanIssueCommissionRoutes=False, CanAcceptCommissionRoutes=False)
        env = environment(('trade_window',), self.opened)
        env.update(GetPlayer=me, Localize=lambda key: LOC.get(key, key), CanPlayerUseProfitMode=False,
                   IsValidCommand=lambda command: True, GetCommandDesc=lambda command: '',
                   CreateCommandPopup=lambda command: self.popups.append(command.name),
                   OpenGameViewData=lambda view, data: self.log.append((view, data.GetNameNoTooltip)),
                   MerchantHasCharterFromScopePatron=lambda merchant, patron: True)
        self.h = harness(self, tr, CONTEXTS, DATACONTEXTS, TradeWindow=self.window, **env)

    def sync(self):
        self.window.__dict__.update(IsShowTradeRoutes=self.tab == 'routes', IsShowTradeExperience=self.tab == 'experience',
                                    IsShowClients=self.tab == 'clients')

    def test_routes_in_native_order_with_goods_and_actions(self):
        h = self.h
        h.claim()
        self.assertEqual(h.speak(), 'Pestaña Rutas comerciales. Tus Rutas de distribución: 1 de 2. '
                                    'Ruta de la sal. Suspendida. Modificadores: 1. 1 de 1.')
        self.assertEqual(h.speak('_down'), 'Editar ruta.')
        h.press('confirm')
        self.assertEqual(self.log, [('edit', 'Ruta de la sal')])
        self.assertEqual(h.speak('_down'), 'Eliminar ruta.')
        h.press('confirm')
        self.assertEqual(self.popups, ['destruir Ruta de la sal'])
        self.assertEqual(h.speak('_down'), 'Sal: 2,5.')
        self.assertEqual(h.speak('_down'), 'Vino: 1,0.')
        self.assertEqual(h.speak('_down'), 'Crear ruta.')
        h.press('confirm')
        self.assertEqual(self.log[-1], 'plan')

    def read_needs(self):
        """Un pase de el lector de necesidades de la posesión enfocada (list_text): reinicio, cada necesidad y cierre."""
        names = {tr.NEEDS_READER}
        for stage in ('_mark', '_reset', '_row', '_complete'):
            for block, context in self.h.live():
                for state in block.children:
                    if state.kind == 'state' and (state.get('name') or '') in {n + stage for n in names}:
                        self.h.execute(state, **context)

    def mark_waiting(self) -> list:
        """Condiciones de las marcas visibles. trigger_when solo se dispara al pasar a cierto (sesión 11e8fbdf): una marca
        cuya condición sigue cierta tras escribirse no vuelve a dispararse al volver a esa posesión."""
        return [self.h.evaluate(state.get('trigger_when'), **context) for block, context in self.h.live()
                for state in block.children if state.kind == 'state' and state.get('name') == tr.NEEDS_READER + '_mark']

    def test_market_needs_and_holdings_fold(self):
        h = self.h
        h.claim()
        h.speak()
        self.assertEqual(h.speak('zoom_in'), 'Tus mercados. Mercado de Uppsala. Necesidades sin cubrir: 1. 1 de 1.')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True), 'Capital del mercado: Uppsala')
        self.assertEqual(h.speak('_down'), 'Ver el mercado.')
        h.press('confirm')
        self.assertEqual(self.log, [('trade_market_window', 'Mercado de Uppsala')])
        self.assertEqual(h.speak('_down'), 'Tus posesiones: 2, plegadas.')
        h.press('confirm')
        self.assertTrue(self.relevant.IsExpanded)
        self.assertEqual(h.speak('_down'), 'Sal: faltan 1,3.')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True), 'Posesiones tuyas que lo necesitan: 2. Lo explota un monopolio')
        self.assertEqual(h.speak('_down'), 'Tus posesiones, Mercado de Uppsala.')
        self.assertEqual(h.speak('_down'), None)   # los lectores de necesidades aún no han terminado
        self.read_needs()
        self.assertEqual(h.speak(), 'Prioridad 1: Sigtuna. Necesidades: Pieles, Comodidades, Hierro.')
        self.assertEqual(h.speak('_down'), None)
        self.read_needs()
        self.assertEqual(h.speak(), 'Prioridad 9: Uppsala. Necesidades: Sal.')
        self.assertEqual(self.mark_waiting(), [False])
        # Volver a una posesión ya leída: su marca vuelve a ser cierta y el lector la lee de nuevo.
        self.assertEqual(h.speak('_up'), None)
        self.assertEqual(self.mark_waiting(), [True])
        self.read_needs()
        self.assertEqual(self.mark_waiting(), [False])
        self.assertEqual(h.speak(), 'Prioridad 1: Sigtuna. Necesidades: Pieles, Comodidades, Hierro.')

    def test_clients_tab_with_charter_tribute_and_commission(self):
        h = self.h
        self.tab = 'clients'
        self.sync()
        h.claim()
        self.assertEqual(h.speak(), 'Pestaña Clientes. TRADE_WINDOW_CLIENTS_SORTED_BY_COMPANY_SIZE.')
        self.assertEqual(h.speak('_down'), 'Ragnar. Compañía pequeña, con carta. Tributo: +3,4.')
        h.press('confirm')
        self.assertEqual(self.opened, [7])
        h.press('_ctrl_return', IsCtrlDown=True)
        self.assertEqual(self.log, [('interaction', 'commission_trade_route_interaction')])


    def test_client_decision_opens_its_detail(self):
        shown = Obj(IsShownForPlayer=True, GetTitleForPlayer='Invitar a mercaderes', IsPossibleForPlayer=False,
                    GetDescriptionForPlayer='Atrae mercaderes a tu corte')
        hidden = Obj(IsShownForPlayer=False, GetTitleForPlayer='', IsPossibleForPlayer=False, GetDescriptionForPlayer='')
        self.h.e.environment['GetDecisionWithKey'] = lambda key: shown if key == 'invite_merchants_decision' else hidden
        self.h.datacontexts.update({f"GetDecisionWithKey('{k}')": 'Decision' for k in
                                    ('invite_merchants_decision', 'gdp_sponsor_merchant_company_decision')})
        self.window.__dict__['OnDecisionClick'] = lambda decision: self.log.append(('decision', decision.GetTitleForPlayer))
        self.tab = 'clients'
        self.sync()
        h = self.h
        h.claim()
        self.assertEqual(h.speak(), 'Pestaña Clientes. Invitar a mercaderes, no disponible.')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True), 'Atrae mercaderes a tu corte')
        h.press('confirm')
        self.assertEqual(self.log, [('decision', 'Invitar a mercaderes')])


class MarketWindow(Obj):
    """TradeMarketInteractionWindow: un mercado elegible y la elección de bien (encargar una ruta comercial)."""

    def __init__(self, test, log: list, **values):
        super().__init__(**values)
        self.__dict__.update(test=test, log=log)

    @property
    def HasSelectedTradeMarket(self):
        return self.test.market is not None

    @property
    def GetSelectedTradeMarket(self):
        return self.test.market

    def IsTradeMarketSelected(self, market):
        return market is self.test.market

    def SelectTradeMarket(self, market):
        self.test.market = market
        self.log.append(('market', market.GetNameNoTooltip))

    @property
    def CanSendOffer(self):
        return self.test.good is not None

    @property
    def Send(self):
        self.log.append('commission')


class TradeInteractionTests(unittest.TestCase):
    """Encargar una ruta comercial (sesión fc6c6dde: la ventana no decía nada)."""

    def setUp(self):
        self.log, self.picked, self.tab, self.market, self.good = [], True, 'accept', None, None
        wheat, rice, salt, silk, spices = (good(n) for n in ('Trigo', 'Arroz', 'Sal', 'Seda', 'Especias'))
        cereals = Obj(GetName='Cereales', GetTradeGoodTypesCount=2, GetTradeGoodTypes=[wheat, rice])
        alone = Obj(GetName='Sal', GetTradeGoodTypesCount=1, GetTradeGoodTypes=[salt])
        luxury = Obj(GetName='Lujo', GetTradeGoodTypesCount=2, GetTradeGoodTypes=[silk, spices])
        balances = {'Trigo': -2.5, 'Arroz': 0.04, 'Seda': 1.2}
        bohemia = Obj(GetNameNoTooltip='Mercado de Bohemia',
                      HasTradeBalanceForGood=lambda kind: kind.GetName in balances,
                      GetBalanceForGood=lambda kind: balances.get(kind.GetName, 0),
                      GetNeedForCategory=lambda kind: {'Cereales': 4, 'Lujo': 0}.get(kind.GetName, 0),
                      GetUnfulfilledNeedForCategory=lambda kind: {'Cereales': 2.25}.get(kind.GetName, 0))
        self.bohemia = bohemia
        me, merchant = person('Harold', 1, IsLocalPlayer=True, IsPlayer=True), person('Nemoj', 2, IsPlayer=False)
        self.chosen = merchant
        hook = option('Usar un anzuelo fuerte', self.log)
        test = self

        class Interaction(type(interaction_window(self, me, merchant, [], [], self.log))):
            @property
            def HasSelectedTradeGoodType(self):
                return test.good is not None

            @property
            def GetSelectedTradeGoodType(self):
                return test.good

            def SetSelectedTradeGoodType(self, kind):
                test.good = kind
                test.log.append(('good', kind.GetName))

        base = interaction_window(self, me, merchant, [], [hook], self.log, name='Encargar una ruta comercial')
        interaction = Interaction(**{k: v for k, v in base.__dict__.items() if k != 'Self'})
        interaction.__dict__.update(UsesTradeGoodTypeTarget=True, HasSelectedTradeGoodCategoryType=False)
        window = MarketWindow(self, self.log, GetAvailableTradeMarkets=[bohemia], HasTradeMarkets=True,
                              CanPickTradeGoodType=lambda kind: kind.GetName != 'Especias',
                              GetTradeGoodTypePickBlockers=lambda kind: 'Tu mercado no puede comerciar con Especias'
                              if kind.GetName == 'Especias' else '',
                              GetCanSendDescription='Elige un bien comercial', IsMonopolyInteraction=False,
                              IsRequestTollInteraction=False, IsGrantTollInteraction=False, IsCompleteMonopoly=False,
                              IsTollLevelInteractionValid=False)
        env = environment((), [])
        env.update(Localize=lambda key: {'CHARACTER_INTERACTION_SELECT_TRADE_MARKET_LABEL': 'Elige un mercado',
                                         'CHARACTER_INTERACTION_SELECT_TRADE_GOOD_INFO': 'Elige un bien para ver los efectos',
                                         'TRADE_MARKET_MISC_CATEGORY': 'Varios',
                                         'INTERACTION_COST': 'Coste:'}.get(key, key),
                   GetBasicNeedTradeGoodCategories=[cereals, alone], GetNonBasicNeedTradeGoodCategories=[luxury],
                   GetBasicTradeGoodsAloneInNeedCategory=[salt], GetNonBasicTradeGoodsAloneInNeedCategory=[],
                   ObjectsEqual=lambda a, b: a is b, DataModelFirst=lambda model, count: list(model)[:int(str(count).replace('(int32)', ''))])
        contexts = {f'{ti.W}.GetAvailableTradeMarkets': 'TradeMarket', 'GetBasicNeedTradeGoodCategories': 'TradeGoodCategory',
                    'GetNonBasicNeedTradeGoodCategories': 'TradeGoodCategory', 'TradeGoodCategory.GetTradeGoodTypes': 'TradeGoodType',
                    "DataModelFirst(GetBasicNeedTradeGoodCategories, '(int32)1')": 'TradeGoodCategory',
                    'GetBasicTradeGoodsAloneInNeedCategory': 'TradeGoodType',
                    'GetNonBasicTradeGoodsAloneInNeedCategory': 'TradeGoodType', f'{ti.I}.GetOptionItems': 'OptionItem',
                    f'{ti.I}.GetEffectsDescription.GetDisplayedEffects.GetMainEffect.GetOtherEffects': 'InteractionOtherEffect'}
        self.h = harness(self, ti, contexts, {f'{ti.I}.GetSelectedTradeGoodType': 'TradeGoodType'},
                         TradeMarketInteractionWindow=window, CharacterInteractionConfirmationWindow=interaction, **env)
        self.h.e.values['aac_tk_open'] = 'yes'

    def test_native_window_generates_and_cedes_its_send_button(self):
        gui = GAME / 'game/gui'
        bindings = key_bindings((gui / 'shortcuts.shortcuts').read_text(encoding='utf-8-sig'))
        source = (GAME / ti.SOURCE).read_text(encoding='utf-8-sig')
        self.assertEqual(ti.SHEET.audit(source, gui, bindings), [])
        generated = ti.SHEET.announce_native(ti.adapt_window(source, 'test'), gui, bindings)
        parse(generated)
        self.assertIn('AACTK1', generated)
        self.assertEqual(generated.count('IsRevokeTollInteraction'), source.count('IsRevokeTollInteraction'))
        ti.check_templates((GAME / ti.TEMPLATES_SOURCE).read_text(encoding='utf-8-sig'))
        self.assertEqual(ti.SHEET.confirm[0].action, 'TradeMarketInteractionWindow.Send')
        self.assertEqual(ti.SHEET.ceded, ('[TradeMarketInteractionWindow.Send]',))

    def read_names(self):
        """Un pase del lector de nombres de la línea enfocada (list_text): marca, reinicio, cada bien y cierre."""
        for stage in ('_mark', '_reset', '_row', '_complete'):
            for block, context in self.h.live():
                for state in block.children:
                    if state.kind == 'state' and state.get('name') == ti.NAMES + stage:
                        self.h.execute(state, **context)

    def line(self, shortcut: str | None = None, **modifiers):
        """Lo que se dice al llegar a una línea de categoría: nada hasta que el lector lee sus bienes."""
        self.assertIsNone(self.h.speak(shortcut, **modifiers))
        self.read_names()
        return self.h.speak()

    def test_choose_market_and_good_then_commission(self):
        h = self.h
        h.claim()
        heading = 'Encargar una ruta comercial, a Nemoj.'
        self.assertEqual(h.speak(), heading)
        h.press('_ctrl_return', IsCtrlDown=True)
        self.assertEqual(h.announce(), 'Elige un bien comercial.')
        self.assertEqual([h.speak('_down') for _ in range(2)], ['Elige un mercado.', 'Mercado de Bohemia.'])
        h.press('confirm')
        self.assertEqual(h.announce(), 'Elegido: Mercado de Bohemia.')
        h.settle()
        # Prueba del jugador: cada categoría y sus bienes en una sola línea; Derecha e Izquierda recorren los bienes.
        cereals = 'Cereales: faltan 2,3. Trigo, Arroz.'
        self.assertEqual(self.line('_down'), cereals)
        self.assertEqual([h.speak('_right') for _ in range(3)], ['Trigo: -2,5.', 'Arroz. Cubierto.', 'Arroz. Cubierto.'])
        self.assertEqual([h.speak('_left') for _ in range(2)], ['Trigo: -2,5.', cereals])
        self.assertEqual(h.speak('_left'), cereals)
        # Las categorías de un solo bien (Sal) van en Varios, como en la ventana: Abajo pasa de Cereales a Lujo.
        luxury = 'Lujo. Seda, Especias.'
        self.assertEqual(self.line('_down'), luxury)
        self.assertEqual(h.speak('_right'), 'Seda: +1,2.')
        h.press('confirm')
        self.assertEqual(h.announce(), 'Elegido: Seda.')
        self.assertIn('character_interaction_change_trade_good', h.e.values)
        h.settle()
        self.assertEqual(h.speak('_right'), 'Especias. No disponible.')
        h.press('confirm')
        self.assertEqual(h.announce(), 'Tu mercado no puede comerciar con Especias.')
        self.assertEqual(self.log, [('market', 'Mercado de Bohemia'), ('good', 'Seda')])
        # Desde un bien, Abajo y Arriba cambian de línea.
        self.assertEqual(self.line('_down'), 'Varios: Sal.')
        self.assertEqual(h.speak('_right'), 'Sal.')
        self.assertEqual(self.line('_up'), luxury)
        self.assertEqual(self.line('_up'), cereals)
        self.assertEqual(self.line('_down'), luxury)
        self.assertEqual(self.line('_down'), 'Varios: Sal.')
        said = [h.speak('_down') for _ in range(10)]
        self.assertEqual(said[:2], ['Bien comercial: Seda.', 'Usar un anzuelo fuerte, desactivada.'])
        self.assertIn('Sobre ti: +10 de prestigio.', said)
        send = 'Encargar una ruta comercial: Ctrl+Intro.'
        self.assertEqual(said[-3:], ['Coste: 50 de oro.', send, send])
        # Inicio y Fin: principio y final de la ventana, desde un dato, una fila de mercado, una línea o un bien.
        self.assertEqual(h.speak('_home'), heading)
        self.assertEqual(h.speak('_end'), send)
        self.assertEqual([h.speak('_home'), h.speak('_down'), h.speak('_down')], [heading, 'Elige un mercado.', 'Mercado de Bohemia, elegido.'])
        self.assertEqual(h.speak('_end'), send)
        h.speak('_home')
        h.speak('_down')
        h.speak('_down')
        self.assertEqual(self.line('_down'), cereals)
        self.assertEqual(h.speak('_end'), send)
        h.speak('_home')
        for _ in range(2):
            h.speak('_down')
        # La última línea leída se dice al momento: el lector conserva sus bienes.
        self.assertEqual(h.speak('_down'), cereals)
        self.assertEqual(h.speak('_right'), 'Trigo: -2,5.')
        self.assertEqual(h.speak('_home'), heading)
        h.press('_ctrl_return', IsCtrlDown=True)
        self.assertEqual(self.log[-1], 'commission')
        self.assertNotIn(('send',), self.log)


class PlannerProbeTests(unittest.TestCase):
    def test_probe_is_inert_and_references_the_three_functions(self):
        native = (GAME / tr.PLANNER_SOURCE).read_text(encoding='utf-8-sig')
        adapted = tr.adapt_planner(native)
        self.assertEqual(adapted.count('aac_trade_probe'), 4)
        for function in ('AddTradeMarketToRoute', 'RemoveTradeMarketFromRoute', 'RouteContainsTradeMarket'):
            self.assertIn(f'TradeRoutePlanner.{function}( {tr.HOME} )', adapted)
        probe = next(b for b in parse(adapted).children if b.get('name') == tr.PLANNER_ROOT)
        holder = [b for b in probe.children if b.get('name') == 'aac_trade_probe']
        self.assertEqual(len(holder), 1)
        self.assertEqual(holder[0].get('visible'), 'no')
        for button in holder[0].children:
            if button.kind == 'button':
                self.assertEqual(button.get('enabled'), 'no')


if __name__ == '__main__':
    unittest.main()
