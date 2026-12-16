"""Planificador de rutas comerciales (trade_route_planner_window, window_trade_route_planner.gui) con el motor de hojas
(0.10.3, AACTP1)."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'companion'), str(ROOT / 'tests')]
from build_mod import GAME  # noqa: E402
from gui_source import parse  # noqa: E402
from sheet_engine import key_bindings  # noqa: E402
from sheet_harness import Obj  # noqa: E402
from test_main_tab_sheets import environment, harness, player  # noqa: E402
import trade_planner_sheet as tp  # noqa: E402

P, D, G, C = 'TradeRoutePlanner', 'TradeRouteDraft', 'TradeGoodType', 'TradeGoodCategory'
CONTEXTS = {f'{P}.GetTradeMarketsOnRoute': 'TradeMarket', f'{D}.GetTradeGoods': G,
            f'{P}.GetRecommendedTradeGoodTypes': 'RecommendedGood', f'{P}.GetBestTrades': 'RecommendedGood', f'{P}.GetRecommendedNeeds': 'TradeMarketRealmNeed',
            'GetBasicNeedTradeGoodCategories': C, 'GetNonBasicNeedTradeGoodCategories': C, f'{C}.GetTradeGoodTypes': G,
            "DataModelFirst(GetBasicNeedTradeGoodCategories, '(int32)1')": C,
            'GetBasicTradeGoodsAloneInNeedCategory': G, 'GetNonBasicTradeGoodsAloneInNeedCategory': G,
            # CK3 1.21.2 (0.11.1): resultados de la ruta.
            f'{P}.GetRouteEffects': 'TradeRouteEffects', 'TradeRouteEffects.GetNeeds': 'TradeRouteNeed',
            **{f'TradeRouteEffects.{m}': 'TradeRouteEffectTarget'
               for m in ('GetOwnHoldings', 'GetCountyTargets', 'GetCharacterTargets', 'GetOtherHoldings')}}
RIGHT_CLICK = 'Clic derecho para abrir la ventana del mercado'
DATACONTEXTS = {'RecommendedGood.GetTradeGoodType': G, 'TradeMarketRealmNeed.GetTradeGoodType': G}
LOC = {'TRADE_MARKET_MISC_CATEGORY': 'Varios', 'TRADE_ROUTE_PLANNER_MORE_TRADABLE_GOODS': 'Otros bienes negociables',
       'TRADE_ROUTE_PLANNER_RECOMMENDED_NEEDS': 'Necesidades principales',
       'TRADE_ROUTE_PLANNER_ALL_TRADE_GOODS': 'Todos los bienes',
       'TRADE_ROUTE_PLANNER_NO_MARKETS_FOR_RECOMMENDATIONS': 'Añade un mercado para ver recomendaciones', 'CANNOT_CREATE_TRADE_ROUTE_TOO_LONG': 'La ruta es demasiado larga',
       'TRADE_MARKETS_MAPMODE_TT_PLANNER_RIGHT_CLICK': RIGHT_CLICK}


def good(name: str) -> Obj:
    return Obj(GetNameNoTooltip=name, GetName=name, PlaySelectSound=None)


def market(name: str, addable: bool = True) -> Obj:
    tip = f'Clic izquierdo para añadir\n{RIGHT_CLICK}' if addable else RIGHT_CLICK
    return Obj(GetNameNoTooltip=name, IsValid=True, GetMapModeClickTooltip=tip,
               GetMarketTooltip=f'Excedente de sal: 10. Dueño del mercado: duque de {name}')


def seat(where: Obj) -> Obj:
    """Sede de un mercado (GetTitleByKey(clave).GetProvince)."""
    return Obj(GetTradeMarket=where)


class Planner(Obj):
    """TradeRoutePlanner: paradas, bienes y bien elegido que cambian al llamarse (el harness aplica el efecto al momento)."""

    def __init__(self, test, **values):
        super().__init__(**values)
        self.__dict__['test'] = test

    def RouteContainsTradeMarket(self, where):
        return where in self.test.stops

    def AddRecommendedTradeToRoute(self, trade):
        self.test.log.append(('add_trade', trade.GetTradeGoodType.GetName))
        for where in (trade.GetBestBuyMarket, trade.GetBestSellMarket):
            if where not in self.test.stops:
                self.test.stops.append(where)

    def AddTradeMarketToRoute(self, where):
        self.test.log.append(('add', where.GetNameNoTooltip))
        if self.test.accepts:
            self.test.stops.append(where)

    def RemoveTradeMarketFromRoute(self, where):
        self.test.log.append(('remove', where.GetNameNoTooltip))
        self.test.stops.remove(where)

    @property
    def GetTradeMarketsOnRoute(self):
        return self.test.stops

    @property
    def HasEnoughTradeMarketsOnRoute(self):
        return len(self.test.stops) > 1

    def RouteContainsTradeGood(self, kind):
        return kind in self.test.goods

    def RemoveTradeGoodTypeFromRoute(self, kind):
        self.test.log.append(('remove_good', kind.GetName))

    def AddOrReplaceTradeGoodType(self, kind):
        self.test.log.append(('add_good', kind.GetName))

    def SetSelectedTradeGoodTypeReplacingCarriedGood(self, kind):
        self.test.selected = kind
        self.test.log.append(('select', kind.GetName))

    @property
    def GetSelectedTradeGoodType(self):
        return self.test.selected

    @property
    def CanAddSelectedTradeGoodTypeToRoute(self):
        return self.test.selected is not None and self.test.selected not in self.test.goods

    @property
    def AddSelectedTradeGoodTypeToRoute(self):
        self.test.log.append(('add_selected', self.test.selected.GetName))

    @property
    def ConfirmTradeRoute(self):
        self.test.log.append('confirm')

    @property
    def Close(self):
        self.test.log.append('close')


class TradePlannerSheetTests(unittest.TestCase):
    def setUp(self):
        self.log, self.accepts, self.selected = [], True, None
        self.home, self.bergen = market('Mercado de Uppsala'), market('Mercado de Bergen')
        self.stops = [self.bergen]
        salt, silk, wheat, rice = (good(n) for n in ('Sal', 'Seda', 'Trigo', 'Arroz'))
        self.salt, self.silk = salt, silk
        self.goods = [salt]
        cereals = Obj(GetName='Cereales', GetTradeGoodTypes=[wheat, rice])
        self.planner = Planner(
            self, IsInProfitMode=False, IsEditingTradeRoute=False, GetMaxTradeMarketsOnRoute=4,
            # CK3 1.21.2 (0.11.1): resultados de la ruta (solo con IsInNeedsMode; test_route_results los abre).
            IsInNeedsMode=False, ShouldShowNoRouteChangesMessage=False,
            GetNoRouteChangesMessage='Sin cambios', IsShowingRouteNeedsMode=False, IsShowingAllRouteNeeds=True, GetRouteEffects=[],
            GetCurrentRouteLengthBreakdown=Obj(GetFixedPointValue=12), GetMaxRouteLengthBreakdown=Obj(GetFixedPointValue=30),
            IsOverMaxRouteLength=False, GetTradeCapacityOnRoute=10, GetCurrentProfit=0,
            GetMaxTradeGoodsOnRoute=2, IsPrimaryGood=lambda kind: kind is salt, HasStartMarket=True,
            GetBestTrades=[Obj(GetTradeGoodType=silk, GetBestBuyMarket=self.bergen, GetBestSellMarket=self.home,
                               HasExtraStopMarket=False, IsExtraStopSell=False, GetExtraStopMarket=None, GetProfit=2.5),
                           Obj(GetTradeGoodType=salt, GetBestBuyMarket=self.bergen, GetBestSellMarket=self.home,
                               HasExtraStopMarket=True, IsExtraStopSell=True, GetExtraStopMarket=market('Mercado de Visby'),
                               GetProfit=1)],
            GetRecommendedTradeGoodTypes=[Obj(GetTradeGoodType=salt, GetProfit=1), Obj(GetTradeGoodType=silk, GetProfit=2.5)],
            GetRecommendedNeeds=[Obj(GetTradeGoodType=wheat, GetTotalUnmet=1.5)],
            CreateTradeRouteCommand=Obj(name='crear'), EditTradeRouteCommand=Obj(name='editar'))
        self.draft = Obj(ContainsChangesFromSource=False, GetTotalPurchased=3.25, GetTotalExpectedProfit=4,
                         GetTradeGoods=self.goods, GetExpectedProfitForGood=lambda kind: 4)
        self.visby = market('Mercado de Visby')
        self.riga = market('Mercado de Riga', addable=False)
        self.titles = {key: Obj(GetKey=key, GetProvince=seat(where))
                       for key, where in (('b_uppsala', self.home), ('b_bergen', self.bergen), ('b_visby', self.visby),
                                          ('b_riga', self.riga))}
        self.views = {'trade_route_planner'}
        me = player(GetCapitalLocation=Obj(GetTradeMarket=self.home, GetTitle=self.titles['b_uppsala']))
        env = environment((), [])
        self.asked = []
        env.update(GetPlayer=me, Localize=lambda key: LOC.get(key, key),
                   IsValidCommand=lambda command: self.asked.append(command.name) or self.valid, GetCommandDesc=lambda command: 'Faltan mercados en la ruta',
                   StringIsEmpty=lambda text: text == '', ObjectsEqual=lambda a, b: a is b,
                   GetBasicNeedTradeGoodCategories=[cereals], GetNonBasicNeedTradeGoodCategories=[],
                   GetBasicTradeGoodsAloneInNeedCategory=[salt], GetNonBasicTradeGoodsAloneInNeedCategory=[],
                   DataModelFirst=lambda model, count: list(model)[:int(str(count).replace('(int32)', ''))],
                   TradeRoute=Obj(GetOwner=Obj(IsValid=False)), GetTitleByKey=lambda key: self.titles[key],
                   IsGameViewOpen=lambda view: view in self.views)
        self.valid = False
        self.h = harness(self, tp, CONTEXTS, DATACONTEXTS, TradeRoutePlanner=self.planner, TradeRouteDraft=self.draft, **env)
        self.h.e.values['aac_tp_open'] = 'yes'
        self.h.window.children.extend(parse(tp.checker(tp.SHEET)).children)
        self.h.window.children.extend(parse(tp.command_guards()).children)

    def keep(self):
        """Un pulso del guardián del número de paradas."""
        for block, context in self.h.named('aac_tp_checker'):
            self.h.step(block, context)

    def verify(self):
        """La comprobación diferida (0,3 s después de Intro): se dispara con la comprobación pendiente."""
        for block, context in self.h.named('aac_tp_checker'):
            state = next(s for s in block.children if s.kind == 'state' and s.get('name') == 'aac_tp_verify')
            if self.h.evaluate(state.get('trigger_when'), **context):
                self.h.execute(state, **context)

    def commands(self):
        """Un pulso de los guardianes de los comandos: cada uno solo corre con su widget exterior visible."""
        for name in ('aac_tp_create_guard', 'aac_tp_edit_guard'):
            for outer, context in self.h.named(f'{name}_0_yes'):
                if self.h.evaluate(outer.get('visible'), **context):
                    for block, inner in self.h.named(f'{name}_tick'):
                        self.h.step(block, inner)

    def icon(self, key: str, where: Obj, banner: bool = True) -> None:
        """Un pulso de los dos ciclos del icono de mercado del mapa (contexto TradeMarket); el segundo solo con sus guardas."""
        context = {'TradeMarket': Obj(GetLocationTitle=self.titles[key], GetNameNoTooltip=where.GetNameNoTooltip,
                                      GetMapModeClickTooltip=where.GetMapModeClickTooltip),
                   'TradeMarketIcon': Obj(ShouldShowBanner=banner, IsOnDraftRoute=where in self.stops)}
        blocks = {b.get('name'): b for b in parse(tp.icon_widgets()).descendants() if b.get('name')}
        self.h.step(blocks['aac_tp_mk'], context)
        if all(self.h.evaluate(blocks[f'aac_tp_mk_take_{n}_yes'].get('visible'), **context) for n in (0, 1)):
            self.h.step(blocks['aac_tp_mk_take'], context)

    def read_names(self):
        for stage in ('_mark', '_reset', '_row', '_complete'):
            for block, context in self.h.live():
                for state in block.children:
                    if state.kind == 'state' and state.get('name') == tp.NAMES + stage:
                        self.h.execute(state, **context)

    def test_native_window_generates_and_cedes_confirm_and_close(self):
        gui = GAME / 'game/gui'
        bindings = key_bindings((gui / 'shortcuts.shortcuts').read_text(encoding='utf-8-sig'))
        source = (GAME / tp.SOURCE).read_text(encoding='utf-8-sig')
        self.assertEqual(tp.SHEET.audit(source, gui, bindings), [])
        generated = tp.SHEET.announce_native(tp.adapt_window(source, 'test'), gui, bindings)
        tree = parse(generated)
        self.assertIn('AACTP1', generated)
        root = next(b for b in tree.children if b.get('name') == tp.ROOT)
        self.assertEqual(len([b for b in root.children if b.get('name') == 'aac_tp_checker']), 1)
        # Los dos Confirmar y el Cerrar de una ruta sin cambios ceden Intro; el Descartar (solo Escape) no.
        guarded = [b for b in tree.descendants() if any(p.key == 'onclick' and p.value in (f'[{P}.ConfirmTradeRoute]', f'[{P}.Close]')
                                                        for p in b.properties) and not (b.get('name') or '').startswith('aac_')]
        self.assertEqual(sorted('aac_campaign_focus' in (b.get('enabled') or '') for b in guarded), [False, True, True, True])

    def test_route_rows_and_home_market_is_added_with_its_check(self):
        h = self.h
        h.claim()
        self.assertEqual(h.speak(), 'Ruta de distribución, nueva.')
        said = [h.speak('_down') for _ in range(3)]
        self.assertEqual(said, ['Paradas de mercado: 1 de 4. Faltan mercados.', 'Mercado de Bergen.', 'Mercado de tu capital: Mercado de Uppsala.'])
        self.keep()
        h.press('confirm')
        self.assertEqual(self.log, [('add', 'Mercado de Uppsala')])
        self.keep()   # con la comprobación pendiente, el guardián no actualiza el número de antes
        self.verify()
        self.assertEqual(h.announce(), 'Añadido: Mercado de Uppsala. Paradas: 2.')
        # El anuncio ya lo dijo: la fila no se relee sola; al volver a ella dice que está en la ruta.
        self.assertEqual(h.speak('_up'), 'Mercado de Uppsala, tu capital.')
        self.assertEqual(h.speak('_down'), 'Mercado de tu capital: Mercado de Uppsala, en la ruta.')
        h.press('confirm')
        self.assertEqual(h.announce(), 'Ya está en la ruta: Intro sobre su parada la quita.')
        self.assertEqual([h.speak('_up'), h.speak('_up')], ['Mercado de Uppsala, tu capital.', 'Mercado de Bergen.'])
        said = [h.speak('_down') for _ in range(5)]
        self.assertEqual(said[2:], ['Longitud de la ruta: 12 de 30.', 'Capacidad: 3,3 de 10,0.', 'Beneficio previsto: 4,0.'])
        self.assertEqual(h.speak('_end'), 'Beneficio previsto: 4,0.')

    def test_too_long_route_says_the_game_warning_after_the_length(self):
        self.planner.__dict__['IsOverMaxRouteLength'] = True
        h = self.h
        h.claim()
        h.speak()
        said = [h.speak('_down') for _ in range(6)]
        self.assertEqual(said[3:], ['Longitud de la ruta: 12 de 30.', 'La ruta es demasiado larga.', 'Capacidad: 3,3 de 10,0.'])

    def test_best_trades_add_their_markets_with_the_check(self):
        self.planner.__dict__['IsInProfitMode'] = True   # la categoría solo existe en rutas de beneficio
        h = self.h
        h.claim()
        h.speak()
        h.speak('zoom_in')   # mercados del mapa
        self.assertEqual(h.speak('zoom_in'), 'Mejores comercios. Comercios propuestos por el juego: 2.')
        self.assertEqual([h.speak('_down'), h.speak('_down')],
                         ['Seda. Compra en Mercado de Bergen, vende en Mercado de Uppsala. Beneficio previsto: 2,5.',
                          'Sal. Compra en Mercado de Bergen, vende en Mercado de Uppsala y Mercado de Visby. Beneficio previsto: 1,0.'])
        h.speak('_up')
        self.keep()
        h.press('confirm')
        self.assertEqual(self.log, [('add_trade', 'Seda')])
        self.verify()
        self.assertEqual(h.announce(), 'Añadido: Seda. Paradas: 2.')

    def test_distribution_route_has_no_best_trades(self):
        # Sesión 83b69be9: en una ruta de distribución la lista nativa llega vacía; Av Pág pasa de la ruta a los bienes.
        h = self.h
        h.claim()
        h.speak()
        h.speak('zoom_in')   # mercados del mapa
        self.assertEqual(h.speak('zoom_in'), 'Bienes. Bienes transportados: 1 de 2.')

    def test_route_results_by_market_and_needs_mode(self):
        # CK3 1.21.2 (0.11.1): en una ruta de distribución, tras los mercados del mapa, los resultados de la ruta
        # (GetRouteEffects): el modo, la casilla de tus posesiones y lo que cambia en cada mercado.
        needs = [Obj(IsCategory=False, GetGood=good('Grano'),
                     GetColumn=Obj(GetCoveredByDraft=2, GetUnmetNeed=5, IsMetByDraft=True, IsLostByDraft=False))]
        effects = Obj(GetMarket=self.bergen, GetMarketDescription='', HasEffects=True, HasNeeds=True, GetNeeds=needs,
                      GetOwnHoldings=[Obj(GetName='Granja', GetDescription='Prosperidad +1')],
                      GetCountyTargets=[], GetCharacterTargets=[], GetOtherHoldings=[])
        self.planner.__dict__.update(IsInNeedsMode=True, GetRouteEffects=[effects])
        self.stops.append(self.home)   # con menos de dos mercados se oye el aviso del juego
        h = self.h
        h.claim()
        h.speak()
        h.speak('zoom_in')   # mercados del mapa
        self.assertEqual(h.speak('zoom_in'), 'Resultados de la ruta. Mostrando: TRADE_ROUTE_PLANNER_DISTRIBUTION_RESULTS. Intro: cambiar.')
        self.assertEqual(h.speak('_down'), 'MARKET_WINDOW_PLAYER_HOLDINGS: sin marcar. Intro: cambiar.')
        self.assertEqual(h.speak('_down'), 'Mercado de Bergen. TRADE_ROUTE_PLANNER_EFFECTS_YOUR_HOLDINGS: 1.')
        self.assertEqual(h.speak('_down'), 'Granja: Prosperidad +1.')
        # Modo Necesidades: los efectos se ocultan y aparecen las necesidades que cubre la ruta.
        self.planner.__dict__['IsShowingRouteNeedsMode'] = True
        h.speak('_up')
        h.speak('_up')
        self.assertEqual(h.speak('_up'), 'Mostrando: TRADE_ROUTE_PLANNER_DISTRIBUTION_NEEDS. Intro: cambiar.')
        h.speak('_down')
        self.assertEqual(h.speak('_down'), 'Mercado de Bergen. Necesidades: 1.')
        self.assertEqual(h.speak('_down'), 'Grano: cubre 2,0 de 5,0, cubierta.')

    def test_best_trades_without_markets_say_what_the_game_says(self):
        self.planner.__dict__['IsInProfitMode'] = True   # la categoría solo existe en rutas de beneficio
        self.planner.__dict__.update(HasStartMarket=False, GetBestTrades=[])
        h = self.h
        h.claim()
        h.speak()
        h.speak('zoom_in')   # mercados del mapa
        self.assertEqual(h.speak('zoom_in'),
                         'Mejores comercios. Comercios propuestos por el juego: 0. Añade un mercado para ver recomendaciones.')
        self.assertEqual(h.speak('_down'), 'Comercios propuestos por el juego: 0. Añade un mercado para ver recomendaciones.')

    def test_map_icons_claim_one_slot_each_while_the_route_can_take_them(self):
        self.stops.clear()
        for _ in range(2):
            self.icon('b_bergen', self.bergen)
            self.icon('b_uppsala', self.home, banner=False)   # sesión 8a1fd8aa: sin estandarte, el juego no lo deja añadir
            self.icon('b_riga', self.riga)    # con estandarte, pero la indicación del juego es solo la del clic derecho
            self.icon('b_visby', self.visby)
        values = self.h.e.values
        self.assertEqual([values.get(tp.slot(n), '') for n in range(3)], ['b_bergen', 'b_visby', ''])
        self.assertEqual([values.get(tp.slot_name(n), '') for n in range(2)], ['Mercado de Bergen', 'Mercado de Visby'])
        self.assertEqual((values[tp.ALIVE], values[tp.BANNER], values.get(tp.FULL, '')), ('sí', 'sí', ''))
        # Al perder el estandarte deja su casilla; en la ruta la conserva aunque no lo tenga.
        self.icon('b_bergen', self.bergen, banner=False)
        self.assertEqual([values.get(tp.slot(n), '') for n in range(2)], ['', 'b_visby'])
        self.stops.append(self.visby)
        self.icon('b_visby', self.visby, banner=False)
        self.assertEqual(values.get(tp.slot(1), ''), 'b_visby')
        # Con el planificador cerrado no se apunta nada.
        self.views.clear()
        self.icon('b_bergen', self.bergen)
        self.assertEqual(values.get(tp.slot(0), ''), '')

    def test_map_market_is_added_with_its_check(self):
        h = self.h
        h.claim()
        h.speak()
        self.assertEqual(h.speak('zoom_in'), 'Mercados del mapa. Ningún mercado del mapa que la ruta pueda tomar. '
                                             'Iconos vivos: no, con estandarte: no.')
        for key, where in (('b_bergen', self.bergen), ('b_visby', self.visby)):
            self.icon(key, where)
        h.settle()
        self.assertEqual([h.speak('_home'), h.speak('_down')], ['Mercado de Bergen, en la ruta.', 'Mercado de Visby.'])
        # Sin la indicación de los clics: la ficha del mercado del modo de mapa.
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True), 'Excedente de sal: 10. Dueño del mercado: duque de Mercado de Visby')
        self.keep()
        h.press('confirm')
        self.assertEqual(self.log, [('add', 'Mercado de Visby')])
        self.verify()
        self.assertEqual(h.announce(), 'Añadido: Mercado de Visby. Paradas: 2.')
        h.press('confirm')
        self.assertEqual(h.announce(), 'Ya está en la ruta: Intro sobre su parada la quita.')

    def test_map_market_the_game_rejects_says_so(self):
        self.accepts = False
        h = self.h
        h.claim()
        self.icon('b_visby', self.visby)
        h.settle()
        h.speak()
        h.speak('zoom_in')
        self.keep()
        h.press('confirm')
        self.verify()
        self.assertEqual(h.announce(), 'No se ha añadido: Mercado de Visby. Paradas: 1.')

    def test_market_the_game_rejects_says_so(self):
        self.accepts = False
        h = self.h
        h.claim()
        h.speak()
        for _ in range(3):
            h.speak('_down')
        self.keep()
        h.press('confirm')
        self.verify()
        self.assertEqual(h.announce(), 'No se ha añadido: Mercado de Uppsala. Paradas: 1.')

    def test_removing_a_stop_is_checked(self):
        h = self.h
        h.claim()
        h.speak()
        h.speak('_down')
        h.speak('_down')
        self.keep()
        h.press('confirm')
        self.verify()
        self.assertEqual(h.announce(), 'Quitado: Mercado de Bergen. Paradas: 0.')

    def test_goods_carried_recommended_needs_and_all_goods(self):
        h = self.h
        h.claim()
        h.speak()
        h.speak('zoom_in')   # mercados del mapa
        self.assertEqual(h.speak('zoom_in'), 'Bienes. Bienes transportados: 1 de 2.')
        self.assertEqual(h.speak('_down'), 'Sal, principal. Beneficio previsto: 4,0.')
        h.press('confirm')
        self.assertEqual(h.announce(), 'Quitado: Sal.')
        # Sal ya va en la ruta: de los recomendados solo queda Seda.
        self.assertEqual([h.speak('_down'), h.speak('_down')], ['Otros bienes negociables.', 'Seda. Beneficio: 2,5.'])
        h.press('confirm')
        self.assertEqual(h.announce(), 'Añadido: Seda.')
        self.assertEqual([h.speak('_down'), h.speak('_down')], ['Necesidades principales.', 'Trigo: faltan 1,5.'])
        h.press('confirm')
        self.assertEqual(h.announce(), 'Elegido: Trigo.')
        h.settle()
        self.assertEqual(h.speak('_home'), 'Bienes transportados: 1 de 2.')
        self.assertEqual(h.speak('_down'), 'Sal, principal. Beneficio previsto: 4,0.')
        self.assertEqual(h.speak('_down'), 'Añadir el bien elegido: Trigo.')
        h.press('confirm')
        self.assertEqual(self.log[-1], ('add_selected', 'Trigo'))
        for _ in range(4):
            h.speak('_down')
        self.assertEqual(h.speak('_down'), 'Todos los bienes.')
        self.assertIsNone(h.speak('_down'))
        self.read_names()
        self.assertEqual(h.speak(), 'Cereales. Trigo, Arroz.')
        self.assertEqual(h.speak('_right'), 'Trigo, elegido.')
        self.assertIsNone(h.speak('_down'))
        self.read_names()
        self.assertEqual(h.speak(), 'Varios: Sal.')
        self.assertEqual(h.speak('_right'), 'Sal, en la ruta.')
        h.press('confirm')
        self.assertEqual(self.log[-1], ('select', 'Sal'))

    def test_confirm_with_ctrl_enter_and_close_without_changes(self):
        h = self.h
        h.claim()
        h.speak()
        self.commands()
        h.press('_ctrl_return', IsCtrlDown=True)
        self.assertEqual(h.announce(), 'No se puede crear. Faltan mercados en la ruta.')
        self.valid = True
        self.commands()
        h.press('_ctrl_return', IsCtrlDown=True)
        self.assertEqual(self.log, ['confirm'])
        # En una ruta nueva nunca se pregunta por el comando de editar (error.log de la 0.10.3: «Trying to edit an invalid
        # trade route» en cada fotograma).
        self.assertEqual(set(self.asked), {'crear'})
        self.planner.__dict__['IsEditingTradeRoute'] = True
        self.commands()
        h.press('_ctrl_return', IsCtrlDown=True)
        self.assertEqual(self.log, ['confirm', 'close'])
        h.press('close_window')
        self.assertEqual(self.log, ['confirm', 'close', 'close'])
        self.draft.__dict__['ContainsChangesFromSource'] = True
        self.commands()
        h.press('_ctrl_return', IsCtrlDown=True)
        self.assertEqual(self.log[-1], 'confirm')
        self.assertEqual(set(self.asked), {'crear', 'editar'})


if __name__ == '__main__':
    unittest.main()
