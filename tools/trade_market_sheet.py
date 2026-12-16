"""Ventana de un mercado (trade_market_window, window_trade_market.gui) con el motor de hojas (0.10.3, AACTM1).

Pedido del jugador (8 de diciembre de 2026): «hay que continuar con la vista de view market y el planificador». Se abre
con Intro sobre «Ver el mercado» de F5, desde los mercados de una ruta, desde el planificador y desde el mapa
(OpenGameViewData('trade_market_window', …)); la hoja se abre con IsGameViewOpen('trade_market_window'). No cambia el modo
de la interfaz: en la sesión 589608d3 el emisor siguió hablando con la ventana abierta (docs/diseno-mercado-planificador-
2026-12-08.md).

Categorías (Re Pág/Av Pág):
- el mercado: dueño (Intro abre su ficha), capital, prosperidad media, peaje y, si el mercado es tuyo, los niveles de peaje
  (Intro elige uno, como las flechas de la subventana) y «Cambiar la política de peaje» (Intro abre la confirmación del
  juego; Intro y Alt+C del botón nativo se ceden); puestos comerciales y rutas de distribución y de beneficio con su dueño;
- los bienes: una línea por categoría con lo que le falta (balance negativo), si tus posesiones lo necesitan, el monopolio y
  los nombres de sus bienes (lector list_text, como en encargar una ruta); Derecha e Izquierda recorren los bienes con su
  balance e Intro elige uno (TradeMarketWindow.SetSelectedTradeGoodType, como el clic);
- las tres pestañas del bien elegido (Ctrl+1…3 nativas): Necesidades (tus posesiones que lo necesitan, por prioridad),
  Compran y Venden (los dueños de rutas de beneficio con lo que comerciaron; Intro abre su ficha). Cada pestaña empieza por
  el bien con su superávit o déficit y sus precios.
"""
from __future__ import annotations

from pathlib import Path

import campaign_sheets
import list_text
import main_tab_sheet
from gui_expr import ONE, ZERO, decimal, num, whole
from sheet_engine import Act, Category, NestedRows, Rows, Scalar, Sheet, Tab, Variant, sheet_options
from shortcut_diagnostics import get, join, set_value

SPEC = campaign_sheets.spec('trade_market')
SOURCE = 'game/gui/window_trade_market.gui'
ROOT = 'trade_market_window'
NOTICES = ('', 'open', 'category', 'tab', 'native', 'nativekey')
W = 'TradeMarketWindow'
M = 'TradeMarket'
OWNER = f'{M}.GetOwner'
MINE = f'{OWNER}.IsLocalPlayer'
SELECTED = f'{W}.HasSelectedTradeGoodType'
TOLL_COMMAND = f'{W}.ChangeTollLevelCommand'
TOLL_POPUP = f'CreateCommandPopup( {TOLL_COMMAND} )'


def balance(value: str) -> str:
    """Balance con signo y un decimal, como el formato nativo de la ventana."""
    return join([f"Select_CString(LessThan_CFixedPoint({value}, '(CFixedPoint)0'), '', '+')", decimal(value)])


def percent(rate: str) -> str:
    """Una fracción como porcentaje entero (formato nativo |%0)."""
    return join([whole(f"Multiply_CFixedPoint({rate}, '(CFixedPoint)100')"), "'%'"])


# --- el mercado (hbox_trade_market_header y la cabecera de la ventana) ---
# 1.13.1 (prueba del jugador): GetShortUIName ya da «tú» para el jugador y la hoja decía «tú (tú)»; el nombre es el de
# MARKET_TT_MARKET_OWNER (GetNameNoTooltip), como el comandante de army_sheet.
OWNER_TEXT = join(["'Dueño del mercado: '", 'Character.GetNameNoTooltip', "Select_CString(Character.IsLocalPlayer, ' (tú)', '')"])
CAPITAL = join(["'Capital del mercado: '", 'Holding.GetName'])
PROSPERITY = join(["'Prosperidad media: '", whole(f'{M}.GetAvgProsperity')])
TOLL_TEXT = join(["'Peaje: '", 'TollLevel.GetName',
                  f"Select_CString({MINE}, Concatenate('. Ingresos de peaje: ', {decimal(f'{W}.GetLastTollIncome')}), '')"])
# Subventana de peajes (market_subwindow 'tolls'): las flechas cambian GetSelectedTollIndex y el botón confirma con el comando.
TOLL = 'TollLevel'
TOLL_ROW = join([f'{TOLL}.GetName',
                 f"Select_CString(ObjectsEqual({TOLL}.Self, {M}.GetTollLevel), ', actual', '')",
                 f"Select_CString(EqualTo_int32({TOLL}.GetDatabaseIndex, {W}.GetSelectedTollIndex), ', elegido', '')",
                 "'. Paga el dueño de la ruta: '", percent(f'{TOLL}.GetRouteOwnerTollRate'),
                 "'. Recibe el dueño del mercado: '", percent(f'{TOLL}.GetMarketOwnerTollRate'),
                 "'. Ingresos previstos: '", decimal(f'{W}.GetPredictedTollIncome( {TOLL}.Self )')])
TOLLS = Rows('tolls', 'GetAllTollLevels', TOLL_ROW, available=MINE,
             action=Act(f'{W}.SetSelectedTollIndex( {TOLL}.GetDatabaseIndex )', said=join(["'Elegido: '", f'{TOLL}.GetName'])))
CHANGE_TOLL = Scalar('change_toll', "Localize('CHANGE_TOLL_LEVEL_BUTTON')", MINE,
                     action=Act(TOLL_POPUP, enabled=f'IsValidCommand( {TOLL_COMMAND} )', reason=f'GetCommandDesc( {TOLL_COMMAND} )',
                                reread=False))
POSTS = join(["'Puestos comerciales: '", num(f'{M}.GetCurrentTradePostCount'), "' de '", num(f'{M}.GetMaxTradePostCount')])
ROUTE = join(['TradeRoute.GetNameNoTooltip', "'. '", 'TradeRoute.GetOwner.GetShortUIName'])
DISTRIBUTION_COUNT = join(["'Rutas de distribución: '", num(f'{M}.GetDistributionRouteCount')])
PROFIT_COUNT = join(["'Rutas de beneficio: '", num(f'{M}.GetProfitRouteCount')])
MARKET_ROWS = (
    Scalar('owner', OWNER_TEXT, f'{OWNER}.IsValid', person=OWNER, lazy=True, context=OWNER),
    # Sin condición, como TRADE_MARKET_CAPITAL_LABEL en la cabecera nativa (HasTradeMarketCapital es de Title, no de TradeMarket).
    Scalar('capital', CAPITAL, lazy=True, context=f'{M}.GetLocationTitle.GetProvince.GetHolding'),
    Scalar('prosperity', PROSPERITY),
    Scalar('toll', TOLL_TEXT, context=f'{M}.GetTollLevelForCharacter( GetPlayer )', lazy=True),
    TOLLS, CHANGE_TOLL,
    Scalar('posts', POSTS),
    Scalar('distribution_count', DISTRIBUTION_COUNT),
    Rows('distribution_routes', f'{W}.GetDistributionRoutes', ROUTE, context='TradeRouteItem.GetTradeRoute'),
    Scalar('profit_count', PROFIT_COUNT),
    Rows('profit_routes', f'{W}.GetProfitRoutes', ROUTE, context='TradeRouteItem.GetTradeRoute'),
)

# --- los bienes (vbox market_balances_tutorial_uses_this: hbox_trade_market_need_category y button_trade_market_good) ---
GOOD = 'TradeGoodType'
CATEGORY = 'TradeGoodCategory'
HAS_BALANCE = f'{M}.HasTradeBalanceForGood( {GOOD}.Self )'
GOOD_TAIL = join([f"Select_CString(ObjectsEqual({GOOD}.Self, {W}.GetSelectedTradeGoodType), ', elegido', '')",
                  f"Select_CString({W}.HasPlayerUnmetNeedsForGood( {GOOD}.Self ), '. Lo necesitan tus posesiones', '')",
                  f"Select_CString({M}.GoodIsUnderMonopoly( {GOOD}.Self ), '. Monopolio', '')"])
PICK = Act(f'{W}.SetSelectedTradeGoodType( {GOOD}.Self )',
           then=(f'{GOOD}.PlaySelectSound', "PdxGuiTriggerAllAnimations('market_window_refresh')"),
           said=join(["'Elegido: '", f'{GOOD}.GetNameNoTooltip']))
# Un productor por caso: el balance solo se lee con balance en el mercado (Select_CString no cortocircuita).
GOOD_VARIANTS = (
    Variant(HAS_BALANCE, join([f'{GOOD}.GetNameNoTooltip', "': '", balance(f'{W}.GetDisplayBalanceForGood( {GOOD}.Self )'), GOOD_TAIL]),
            action=PICK),
    Variant(f'Not({HAS_BALANCE})', join([f'{GOOD}.GetNameNoTooltip', GOOD_TAIL]), "Localize('TRADE_GOOD_NOT_IN_MARKET')", PICK),
)
CATEGORY_BALANCE = f'{W}.GetDisplayBalanceForCategory( {CATEGORY}.Self )'
CATEGORY_TEXT = join([f'{CATEGORY}.GetName',
                      f"Select_CString(LessThan_CFixedPoint({CATEGORY_BALANCE}, '(CFixedPoint)0'), "
                      f"Concatenate(': ', {balance(CATEGORY_BALANCE)}), '')",
                      f"Select_CString({W}.HasPlayerUnmetNeedsForCategory( {CATEGORY}.Self ), '. Lo necesitan tus posesiones', '')",
                      f"Select_CString({M}.GetCategoryMonopoly( {CATEGORY}.Self ).IsValid, '. Monopolio', '')"])
SEVERAL = f'NotEqualTo_int32(GetDataModelSize({CATEGORY}.GetTradeGoodTypes), {ONE})'

# Una línea por categoría, como en encargar una ruta (0.10.2): el lector es común y solo lee la línea enfocada; la marca
# escribe el dueño enfocado con «aún no marcado» (la condición del lector no puede usar el INDEX del padre).
NAMES = 'aac_tm_gn'
NAMES_FOCUS = f'{NAMES}_focus'
NAME_COLUMNS = (list_text.Column('names', f'{GOOD}.GetNameNoTooltip'),)


def goods_line(owner: str, model: str) -> tuple:
    def unfolded(sheet: Sheet, focused: str) -> str:
        pending = f"And({focused}, Not(EqualTo_string({get(NAMES_FOCUS)}, {owner})))"
        mark = set_value(NAMES_FOCUS, f"Select_CString({pending}, {owner}, {get(NAMES_FOCUS)})")
        gate = f"And({sheet.live}, EqualTo_string({get(NAMES_FOCUS)}, {owner}))"
        return (f'state = {{ name = {NAMES}_mark trigger_on_create = yes trigger_when = "[{pending}]" duration = 0.01 {mark} }}'
                + chr(10) + list_text.reader(NAMES, model, owner, gate, NAME_COLUMNS))
    return unfolded, list_text.settled(NAMES, owner), list_text.value(NAMES, owner, 'names', "''", "'Bienes sin leer'")


CATEGORY_OWNER = join([get('aac_generation'), "'/'", f'{M}.GetNameNoTooltip', "'/'", f'{CATEGORY}.GetName'])
CATEGORY_READER, CATEGORY_READ, CATEGORY_NAMES = goods_line(CATEGORY_OWNER, f'{CATEGORY}.GetTradeGoodTypes')


def good_groups(key: str, model: str) -> NestedRows:
    return NestedRows(key, model, join([CATEGORY_TEXT, "'. '", CATEGORY_NAMES]), f'{CATEGORY}.GetTradeGoodTypes',
                      child_variants=GOOD_VARIANTS, visible=SEVERAL, lazy=True, child_lazy=True, numbered=False, inline=True,
                      focused_unfolded=CATEGORY_READER, ready=CATEGORY_READ)


def misc_goods(key: str, model: str) -> NestedRows:
    reader, read, names = goods_line(join([get('aac_generation'), "'/'", f'{M}.GetNameNoTooltip', f"'/{key}'"]), model)
    return NestedRows(key, f"DataModelFirst(GetBasicNeedTradeGoodCategories, {ONE})",
                      join(["Localize('TRADE_MARKET_MISC_CATEGORY')", "': '", names]), model, child_variants=GOOD_VARIANTS,
                      # available y no visible: un grupo vacío al final de la categoría (Varios de las no básicas) dejaba a
                      # Abajo desde la última línea en «Ninguno» (se pasaba a un segmento presente sin filas visibles).
                      available=f'GreaterThan_int32(GetDataModelSize({model}), {ZERO})', lazy=True, child_lazy=True,
                      numbered=False, inline=True, focused_unfolded=reader, ready=read)


GOOD_ROWS = (
    good_groups('basic_goods', 'GetBasicNeedTradeGoodCategories'),
    misc_goods('misc_basic', 'GetBasicTradeGoodsAloneInNeedCategory'),
    good_groups('other_goods', 'GetNonBasicNeedTradeGoodCategories'),
    misc_goods('misc_other', 'GetNonBasicTradeGoodsAloneInNeedCategory'),
)

# --- el bien elegido y sus pestañas (vbox de main_content con TradeMarketWindow.HasSelectedTradeGoodType) ---
SURPLUS = f'{W}.ShowsSurplusFlowForGood( {GOOD}.Self )'
FLOW = (f"Select_CString({SURPLUS}, Concatenate('. Superávit: ', {whole(f'{W}.GetSurplusFlowForGood( {GOOD}.Self )')}), "
        f"Concatenate('. Déficit: ', {whole(f'{W}.GetDeficitFlowForGood( {GOOD}.Self )')}))")
PRICES = join(["'Precio de compra: '", decimal(f'{M}.GetBuyPriceForGood( {GOOD}.Self, GetPlayer )'),
               "'. Precio de venta: '", decimal(f'{M}.GetSellPriceForGood( {GOOD}.Self, GetPlayer )')])
TRADED = f'Or({HAS_BALANCE}, {W}.HasSellingSide)'
GOOD_HEADING = join([f'{GOOD}.GetNameNoTooltip', f"Select_CString({TRADED}, {FLOW}, '')"])
SELECT_GOOD = "Localize('MARKET_WINDOW_SELECT_GOOD')"


def heading(key: str, tail: str = "''") -> tuple[Scalar, Scalar]:
    """El bien elegido al principio de cada pestaña: su nombre, el flujo y, si se comercia aquí, los precios. Todo lo que
    lee TradeGoodType va en esta fila, que solo existe con un bien elegido: sin él, el contexto de la raíz es nulo."""
    return (Scalar(f'{key}_good', join([GOOD_HEADING, tail]), SELECTED, detail=f"Select_CString({TRADED}, {PRICES}, '')",
                   context=f'{W}.GetSelectedTradeGoodType', lazy=True),
            Scalar(f'{key}_none', SELECT_GOOD, f'Not({SELECTED})'))


# Pestaña Necesidades (vbox_market_holding_needs de shared/trade_needs.gui): la lista nativa TradeNeedsList, contexto de
# la raíz que existe siempre. No se usa GetPlayerUnmetNeedsForGood( TradeGoodType.Self ): el resolutor de la primera fila
# evalúa el tamaño de cada modelo en la raíz, también sin bien elegido (TradeGoodType nulo).
NEEDS = 'TradeNeedsList'
HOLDING = 'TradeNeedsHolding'
# Los mensajes nativos (TRADE_NEEDS_NO_NEED_…, TRADE_NEEDS_HOLDINGS_WITHOUT_NEED) leen TradeNeedsList y TradeNeedsHolding:
# Localize no usa el contexto del widget («Data error in loc string» en la prueba de la 0.10.3) y se arman aquí.
NO_NEED = (f"Select_CString({NEEDS}.ShouldShowNoNeedMessage, Select_CString({NEEDS}.DoesMarketNeedGood, "
           "'. Ninguna de tus posesiones lo necesita en este mercado', '. Este mercado no lo necesita'), '')")
SCOPE = Scalar('needs_scope', join(["Localize('MARKET_WINDOW_PLAYER_HOLDINGS')",
                                    f"Select_CString(Not({NEEDS}.IsShowingWholeMarket), ', activado', ', desactivado')"]),
               f'And({SELECTED}, {M}.PlayerHasHoldingsInMarket)', action=Act(f'{W}.ToggleNeedsListScope'))
COLLAPSED = f'{HOLDING}.GetCollapsedBaroniesCount'
HOLDING_TEXT = join([f"Select_CString({HOLDING}.StandsInForCollapsedBaronies, Select_CString(EqualTo_int32({COLLAPSED}, {ONE}), "
                     f"Localize('TRADE_NEEDS_HOLDING_WITHOUT_NEED'), Concatenate({num(COLLAPSED)}, ' posesiones sin necesidades')), "
                     f"Concatenate(Concatenate('Prioridad ', {num(f'{HOLDING}.GetMarketPriority')}), "
                     f"Concatenate(': ', {HOLDING}.GetDisplayName)))"])
HOLDINGS = NestedRows('needs_holdings', f'{NEEDS}.GetHoldings', HOLDING_TEXT, None,
                      visible=f'Or({HOLDING}.StandsInForCollapsedBaronies, {HOLDING}.IsShown)', numbered=False, lazy=True,
                      available=f'And({SELECTED}, And({NEEDS}.ShouldShowHoldings, Not({NEEDS}.ShouldShowNoNeedMessage)))')
NEEDS_ROWS = (*heading('needs', NO_NEED), SCOPE, HOLDINGS)
MERCHANTS = f'{W}.GetActiveSideMerchants'
MERCHANT_TEXT = join(['Character.GetUINameNotMeNoTooltip', "': '", decimal('TradeMarketMerchant.GetSelectedGoodTradeAmount')])
HAS_MERCHANTS = f'GreaterThan_int32(GetDataModelSize({MERCHANTS}), {ZERO})'


def side(key: str, empty: str) -> tuple:
    return (*heading(key),
            Rows(f'{key}_merchants', MERCHANTS, MERCHANT_TEXT, context='TradeMarketMerchant.GetMerchant', person=True,
                 available=SELECTED),
            Scalar(f'{key}_empty', f"Localize('{empty}')", f'And({SELECTED}, Not({HAS_MERCHANTS}))'))


TABS = (
    Tab('needs', f'{W}.IsShowingNeeds', "Localize('MARKET_WINDOW_GOOD_NEEDS_TITLE')"),
    Tab('buyers', f'{W}.IsShowingBuyers', "Localize('MARKET_WINDOW_GOOD_BUYERS_TITLE')"),
    Tab('sellers', f'{W}.IsShowingSellers', "Localize('MARKET_WINDOW_GOOD_SELLERS_TITLE')"),
)
CATEGORIES = (
    Category('market', f'{M}.GetNameNoTooltip', MARKET_ROWS, edges=True),
    Category('goods', "'Bienes comerciales'", GOOD_ROWS, edges=True),
    Category('needs', TABS[0].label, NEEDS_ROWS, tab='needs'),
    Category('buyers', TABS[1].label, side('buyers', 'MARKET_WINDOW_NO_TRADERS_BUYING'), tab='buyers'),
    Category('sellers', TABS[2].label, side('sellers', 'MARKET_WINDOW_NO_TRADERS_SELLING'), tab='sellers'),
)
GOOD_NAME = f'{W}.GetSelectedTradeGoodType.GetNameNoTooltip'
# Las pestañas Compran y Venden están deshabilitadas sin excedente o sin necesidades del bien (enabled = HasBuyingSide /
# HasSellingSide) y sin bien elegido no se ven: Ctrl+2 quedaba mudo en la prueba de la 0.10.3. La hoja dice el motivo del
# tooltip nativo (MARKET_WINDOW_GOOD_BUYERS_NONE_TT / …SELLERS_NONE_TT, armado aquí por la misma razón que NO_NEED).
REFUSED_TABS = (
    ('buyers_off', 'tab_2', f'And({SELECTED}, Not({W}.HasBuyingSide))', join(["'No hay excedente de '", GOOD_NAME, "' que comprar'"])),
    ('sellers_off', 'tab_3', f'And({SELECTED}, Not({W}.HasSellingSide))',
     join(["'No hay necesidades de '", GOOD_NAME, "': no se puede vender'"])),
    *((f'tab_{n}_none', f'tab_{n}', f'Not({SELECTED})', SELECT_GOOD) for n in (1, 2, 3)),
)


class TradeMarketSheet(Sheet):
    def extra_keys(self) -> str:
        return ''.join(self.button(f'{self.p}{name}', shortcut, f'And({self.keys_live}, {condition})', [(self.v('said'), said)])
                       for name, shortcut, condition, said in REFUSED_TABS)


SHEET = TradeMarketSheet(
    **sheet_options(SPEC), root=W, root_widget='aac_trade_market_sheet', identity=f'{M}.GetNameNoTooltip',
    categories=CATEGORIES, tabs=TABS, fixed_count=2, notices=NOTICES, ceded=(f'[{TOLL_POPUP}]',),
    shared_keys=('tab_1', 'tab_2', 'tab_3'))
VARIABLES = SHEET.variables() + list_text.names(NAMES, NAME_COLUMNS) + (NAMES_FOCUS,)
MARKERS = (f'datacontext = "[{W}.GetMarket]"', f'down = "[{W}.IsShowingNeeds]"', f'down = "[{W}.IsShowingBuyers]"',
           f'down = "[{W}.IsShowingSellers]"', f'onclick = "[{W}.SetSelectedTradeGoodType( {GOOD}.Self )]"',
           f'onclick = "[{TOLL_POPUP}]"', f'enabled = "[IsValidCommand( {TOLL_COMMAND} )]"', 'datamodel = "[GetAllTollLevels]"',
           f'onclick = "[{W}.SetSelectedTollIndex( Add_int32( {W}.GetSelectedTollIndex, \'(int32)1\' ) )]"',
           f'datamodel = "[{W}.GetDistributionRoutes]"', f'datamodel = "[{W}.GetProfitRoutes]"',
           f'datamodel = "[{MERCHANTS}]"', 'datacontext = "[TradeMarketMerchant.GetMerchant]"',
           f'datamodel = "[{W}.GetPlayerUnmetNeedsForGood( {GOOD}.Self )]"',
           f'text = "[GetColoredValueString( {W}.GetDisplayBalanceForGood( {GOOD}.Self ), \'trade\', \'(int32)0\' )]"',
           'datamodel = "[GetBasicTradeGoodsAloneInNeedCategory]"', 'datamodel = "[GetNonBasicTradeGoodsAloneInNeedCategory]"')


def adapt_window(source: str, session: str) -> str:
    return main_tab_sheet.adapt_root(source, SHEET, ROOT, MARKERS, session)


def build(game: Path, hud: str, session: str, bindings: dict[str, str]) -> tuple[str, dict[str, str]]:
    return main_tab_sheet.build(SHEET, SOURCE, adapt_window, game, hud, session, bindings)


def contract() -> dict[str, object]:
    return main_tab_sheet.contract(SPEC, SHEET, tab_source=f'{W}.IsShowing…', shortcuts={
        'tabs': 'Ctrl+1…3 (nativos): Necesidades, Compran y Venden del bien elegido',
        'open': 'Intro (dueño y comerciantes: ficha; nivel de peaje: elegirlo; bien: elegirlo; cambiar el peaje: confirmación del juego)',
        'goods': 'Derecha e Izquierda: bienes de la línea de una categoría', 'close': 'Escape (nativo)'})
