"""Planificador de rutas comerciales (trade_route_planner_window, window_trade_route_planner.gui) con el motor de hojas
(0.10.3, AACTP1).

Pedido del jugador (8 de diciembre de 2026): «hay que continuar con la vista de view market y el planificador». Se abre
con «Crear ruta» y «Editar ruta» de F5 (TradeWindow.PlanNewTradeRoute / EditTradeRoute). Cambia el modo de la interfaz
(sesión fc6c6dde): gui_mode. No tiene _show/_hide propios: latido en la ventana y vigilante en el HUD, como pretendientes.

Categorías (Re Pág/Av Pág):
- la ruta: tipo (distribución o beneficio, nueva o en edición), paradas de mercado con su máximo, cada parada (Intro la
  quita), el mercado de tu capital (Intro lo añade), longitud (y el aviso si es demasiado larga), capacidad y beneficio;
- los mejores comercios que propone el juego (GetBestTrades): bien, mercados de compra y venta y beneficio; Intro añade sus
  mercados (AddRecommendedTradeToRoute) con la misma comprobación que la capital;
- los bienes: los transportados con su beneficio (Intro lo quita), «Añadir el bien elegido» (Intro), los bienes
  recomendados de la ruta (Intro lo añade o reemplaza), las necesidades principales (Intro elige el bien) y todos los
  bienes, una línea por categoría (Derecha e Izquierda; Intro elige).
Ctrl+Intro confirma (crear la ruta o confirmar los cambios; sin cambios, cerrar) con las condiciones del juego; los botones
nativos ceden Intro y Alt+C. Escape descarta (nativo); sin cambios en una ruta existente, cierra (botón de la hoja).

Añadir y quitar mercados se comprueba solo (docs/diseno-mercado-planificador-2026-12-08.md): un pulso guarda el número de
paradas mientras no hay comprobación pendiente; Intro anota la comprobación y 0,3 s después se dice si cambió.

Mercados del mapa (0.10.3): los iconos de mercado del mapa (map_icon_layer.gui) apuntan su mercado en casillas (clave del
título de su sede y nombre); la categoría «Mercados del mapa» las lee e Intro llama a AddTradeMarketToRoute con el mercado
de GetTitleByKey(clave).GetProvince, sin ratón, con la misma comprobación que la capital.
"""
from __future__ import annotations

from pathlib import Path

import campaign_sheets
import domicile_guard
import list_text
import main_tab_sheet
from gui_expr import ONE, YES, ZERO, any_of, decimal, num, tick, whole
from gui_source import apply_edits, parse
from sheet_engine import Act, Category, NestedRows, Rows, Scalar, Sheet, Variant, sheet_options
from shortcut_diagnostics import get, join, set_value

SPEC = campaign_sheets.spec('trade_planner')
SOURCE = 'game/gui/window_trade_route_planner.gui'
ROOT = 'trade_route_planner_window'
POPUP = 'confirm_trade_route_confirmation_popup'
NOTICES = ('', 'open', 'category', 'native', 'nativekey')
P = 'TradeRoutePlanner'
D = 'TradeRouteDraft'
M = 'TradeMarket'
G = 'TradeGoodType'
HOME = 'GetPlayer.GetCapitalLocation.GetTradeMarket'
EDITING = f'{P}.IsEditingTradeRoute'
CHANGED = f'{D}.ContainsChangesFromSource'

# --- comprobación de añadir y quitar ---
STOPS_MODEL = f'{P}.GetTradeMarketsOnRoute'
STOPS = f'GetDataModelSize({STOPS_MODEL})'
BEFORE = 'aac_tp_before'
CHECK = 'aac_tp_check'
NAME = 'aac_tp_name'
PENDING = f'Not(StringIsEmpty({get(CHECK)}))'
MAP = f"GetVariableSystem.HasValue('{CHECK}', 'map')"


def stop_act(action: str, kind: str, name: str, enabled: str = YES, reason: str = "''") -> Act:
    """Intro sobre un mercado: la acción nativa y la comprobación diferida (el modelo cambia después del onclick)."""
    return Act(action, enabled=enabled, reason=reason, reread=False,
               then=(f"GetVariableSystem.Set('{NAME}', {name})", f"GetVariableSystem.Set('{CHECK}', '{kind}')"))


def checker(sheet: Sheet) -> str:
    """En la ventana: guarda el número de paradas sin comprobación pendiente y, con ella, lo compara 0,3 s después."""
    keep = set_value(BEFORE, f"Select_CString({PENDING}, {get(BEFORE)}, {num(STOPS)})")
    same = f'EqualTo_string({num(STOPS)}, {get(BEFORE)})'
    added = f"Select_CString({same}, Concatenate('No se ha añadido: ', {get(NAME)}), Concatenate('Añadido: ', {get(NAME)}))"
    removed = f"Select_CString({same}, Concatenate('No se ha quitado: ', {get(NAME)}), Concatenate('Quitado: ', {get(NAME)}))"
    result = (f"Select_CString(GetVariableSystem.HasValue('{CHECK}', 'add'), {added}, "
              f"Select_CString(GetVariableSystem.HasValue('{CHECK}', 'remove'), {removed}, {sheet.g('said')}))")
    tail = join(["'. Paradas: '", num(STOPS)])
    said = f"Select_CString({PENDING}, Concatenate({result}, {tail}), {sheet.g('said')})"
    return f'''widget = {{ name = aac_tp_checker size = {{ 1 1 }} alwaystransparent = yes
        {tick('aac_tp_keep', keep, '0.1')}
        state = {{ name = aac_tp_verify trigger_when = "[And({PENDING}, Not({MAP}))]" duration = 0.3
            {set_value(sheet.v('said'), said)}
            {set_value(CHECK, "''")}
        }}
    }}
    button = {{ name = aac_tp_escape size = {{ 1 1 }} alpha = 0 shortcut = close_window
        enabled = "[And({sheet.live}, And({EDITING}, Not({CHANGED})))]"
        onclick = "[{P}.Close]"
    }}'''


# --- la ruta ---
KIND = join([f"Select_CString({P}.IsInProfitMode, 'Ruta de beneficio', 'Ruta de distribución')",
             f"Select_CString({EDITING}, Select_CString({CHANGED}, ', editando, con cambios', ', editando, sin cambios'), "
             "', nueva')"])
STOPS_TEXT = join(["'Paradas de mercado: '", num(STOPS), "' de '", num(f'{P}.GetMaxTradeMarketsOnRoute'),
                   f"Select_CString({P}.HasEnoughTradeMarketsOnRoute, '', '. Faltan mercados')"])
STOP_TEXT = join([f'{M}.GetNameNoTooltip', f"Select_CString(ObjectsEqual({M}.Self, {HOME}), ', tu capital', '')"])
STOP_ROWS = Rows('stops', STOPS_MODEL, STOP_TEXT,
                 action=stop_act(f'{P}.RemoveTradeMarketFromRoute( {M}.Self )', 'remove', f'{M}.GetNameNoTooltip'))
ON_ROUTE = f'{P}.RouteContainsTradeMarket( {HOME} )'
HOME_TEXT = join(["'Mercado de tu capital: '", f'{HOME}.GetNameNoTooltip', f"Select_CString({ON_ROUTE}, ', en la ruta', '')"])
HOME_ROW = Scalar('home', HOME_TEXT, f'{HOME}.IsValid', lazy=True,
                  action=stop_act(f'{P}.AddTradeMarketToRoute( {HOME} )', 'add', f'{HOME}.GetNameNoTooltip',
                                  enabled=f'Not({ON_ROUTE})', reason="'Ya está en la ruta: Intro sobre su parada la quita'"))
# Prueba de la 0.10.3: la fila de la longitud no llegó a emitirse, sin error en error.log, con GetCurrentRouteLength y
# GetMaxTradeRouteLength, que la GUI nativa solo usa dentro de la localización (|V0), de tipo desconocido. Se leen los
# desgloses nativos (ValueBreakdown.GetFixedPointValue, CFixedPoint) y el aviso va en su propia fila.
LENGTH = join(["'Longitud de la ruta: '", whole(f'{P}.GetCurrentRouteLengthBreakdown.GetFixedPointValue'), "' de '",
               whole(f'{P}.GetMaxRouteLengthBreakdown.GetFixedPointValue')])
TOO_LONG = Scalar('too_long', "Localize('CANNOT_CREATE_TRADE_ROUTE_TOO_LONG')", f'{P}.IsOverMaxRouteLength')
CAPACITY = join(["'Capacidad: '", decimal(f'{D}.GetTotalPurchased'), "' de '", decimal(f'{P}.GetTradeCapacityOnRoute')])
PROFIT = join(["'Beneficio previsto: '", decimal(f'{D}.GetTotalExpectedProfit')])
CURRENT = join(["'Beneficio actual: '", decimal(f'{P}.GetCurrentProfit')])
# Las sondas de candidatos de la 0.10.3 se retiraron tras la prueba del jugador: GetTradeMarkets y
# GetPlayer.GetTradeMarketDomainItems no existen (pdx_data_factory en error.log); GetRouteNeedsMarkets da los mercados de
# la ruta con necesidades (0 sin paradas, 1 con la capital), no candidatos.
ROUTE_ROWS = (
    Scalar('kind', KIND), Scalar('stops_count', STOPS_TEXT), STOP_ROWS, HOME_ROW,
    Scalar('length', LENGTH), TOO_LONG, Scalar('capacity', CAPACITY),
    Scalar('current_profit', CURRENT, 'TradeRoute.GetOwner.IsValid'),
    Scalar('profit', PROFIT, f'Or({EDITING}, Not(TradeRoute.GetOwner.IsValid))'),
)

# --- los mejores comercios (0.10.3, tras la primera prueba) ---
# Sin ratón solo se podía añadir la capital, y una ruta necesita dos mercados. La única lista nativa de pares de mercados es
# GetBestTrades (RecommendedGood): la ventana la enseña en modo depuración y en rutas de beneficio (vbox_best_trades, «Best
# trades in range»), y su clic AddRecommendedTradeToRoute añade el mercado de compra y el de venta. Fuera de depuración el
# juego la usa también (hbox_potential_trade_goods: solo elige el bien). Decisión del jugador (8 de diciembre de 2026,
# «Si. Adelante.»): probarla en su ruta de distribución; la comprobación de paradas dice si el juego aceptó los mercados.
# Prueba (sesión 83b69be9): en una ruta de distribución la lista llega vacía y HasStartMarket sigue falso con la capital en
# la ruta (es el mercado de partida de las rutas de beneficio). La categoría solo existe en rutas de beneficio, como el
# panel nativo (IsInProfitMode).
TRADE = 'RecommendedGood'
BEST = f'{P}.GetBestTrades'
TRADES_COUNT = Scalar('trades_count', join([
    "'Comercios propuestos por el juego: '", num(f'GetDataModelSize({BEST})'),
    f"Select_CString({P}.HasStartMarket, '', Concatenate('. ', Localize('TRADE_ROUTE_PLANNER_NO_MARKETS_FOR_RECOMMENDATIONS')))"]))
TRADE_GOOD = f'{TRADE}.GetTradeGoodType.GetNameNoTooltip'
BUY = f'{TRADE}.GetBestBuyMarket.GetNameNoTooltip'
SELL = f'{TRADE}.GetBestSellMarket.GetNameNoTooltip'
EXTRA = f'{TRADE}.GetExtraStopMarket.GetNameNoTooltip'
PROFIT_TAIL = ["'. Beneficio previsto: '", decimal(f'{TRADE}.GetProfit')]
ADD_TRADE = stop_act(f'{P}.AddRecommendedTradeToRoute( {TRADE}.Self )', 'add', TRADE_GOOD)
# Variantes (BEST_TRADES_TOOLTIP_PAIR, …_EXTRA_SELL, …_EXTRA_BUY): el mercado de la parada extra solo existe con ella.
TRADES = Rows('best_trades', BEST, "''", variants=(
    Variant(f'Not({TRADE}.HasExtraStopMarket)',
            join([TRADE_GOOD, "'. Compra en '", BUY, "', vende en '", SELL, *PROFIT_TAIL]), action=ADD_TRADE),
    Variant(f'And({TRADE}.HasExtraStopMarket, {TRADE}.IsExtraStopSell)',
            join([TRADE_GOOD, "'. Compra en '", BUY, "', vende en '", SELL, "' y '", EXTRA, *PROFIT_TAIL]), action=ADD_TRADE),
    Variant(f'And({TRADE}.HasExtraStopMarket, Not({TRADE}.IsExtraStopSell))',
            join([TRADE_GOOD, "'. Compra en '", BUY, "' y '", EXTRA, "', vende en '", SELL, *PROFIT_TAIL]), action=ADD_TRADE)))
TRADE_ROWS = (TRADES_COUNT, TRADES)

# --- los mercados del mapa ---
# Sesión 83b69be9: en una ruta de distribución no hay otra vía para un segundo mercado (GetBestTrades llega vacía, los
# iconos del mapa no tienen función de añadir). El jugador autorizó un clic de mapa sintético (8 de diciembre de 2026,
# «eSi. Autorizo.»). Prueba (sesión ef742488): la lista se llenó con nueve mercados, la cámara se movió y la compañera hizo
# el clic, pero el juego no añadió ninguno. El clic ya no hace falta: con la clave de la sede guardada, el mercado es
# GetTitleByKey(clave).GetProvince.GetTradeMarket y AddTradeMarketToRoute lo recibe como con la capital, sin ratón.
SLOTS = 12
MK = 'aac_tp_mk_'
PLANNING = "IsGameViewOpen('trade_route_planner')"   # la condición que usan los iconos nativos
ME, ME_NAME, KNOWN = MK + 'me', MK + 'me_name', MK + 'known'
ALIVE, BANNER, FULL = MK + 'alive', MK + 'banner', MK + 'full'
HOME_KEY = 'GetPlayer.GetCapitalLocation.GetTitle.GetKey'


def slot(n: int) -> str:
    return f'{MK}k{n}'


def slot_name(n: int) -> str:
    return f'{MK}n{n}'


def market_of(key: str) -> str:
    """Mercado de una clave de título guardada; Select_CString no cortocircuita: GetTitleByKey recibe siempre una clave
    válida (la de la capital si la casilla está vacía), como la sonda de acantonamiento."""
    return f"GetTitleByKey(Select_CString(StringIsEmpty({key}), {HOME_KEY}, {key})).GetProvince.GetTradeMarket"


def contains(key: str) -> str:
    return f'{P}.RouteContainsTradeMarket( {market_of(key)} )'


RIGHT_CLICK_ONLY = "Localize('TRADE_MARKETS_MAPMODE_TT_PLANNER_RIGHT_CLICK')"
TIP = MK + 'tip'


def icon_widgets() -> str:
    """Dentro de cada icono de mercado (contexto TradeMarket), con el planificador abierto: los mercados que la ruta puede
    tomar ocupan la primera casilla libre (si no están ya) y la dejan al dejar de poder.

    Prueba de la sesión 8a1fd8aa: sin filtro, las 12 casillas se llenaron con mercados que el juego no deja añadir y Moravia,
    el único válido, no entró. Sesión siguiente (22:29): con ShouldShowBanner se añadió Moravia y se creó la ruta, pero
    también tenían estandarte Nyitran, Lesser Polish, Silesian, Upper Silesian, Greater Polish, Kuyavian y Austrian, que el
    juego rechaza. Lo que los distingue es la indicación del clic del modo de mapa (GetMapModeClickTooltip): en los que no se
    pueden tomar es solo TRADE_MARKETS_MAPMODE_TT_PLANNER_RIGHT_CLICK («Right-click to open the Trade Market window»); en los
    que sí, lleva además …_PLANNER_ADD, y en los de la ruta, …_PLANNER_REMOVE. Un mercado vale si está en la ruta o si su
    indicación no es solo la del clic derecho (si el texto no coincidiera nunca, la lista quedaría como con el estandarte).

    Dos widgets: el primero, con el planificador abierto, deja la casilla sin estandarte; el segundo solo existe con
    estandarte o en la ruta (domicile_guard: la indicación se calcula solo para esos) y decide con ella. Variables temporales
    (las sentencias de un estado se ejecutan en orden) evitan repetir la búsqueda. Cada sentencia comprueba su condición.
    Todo cuelga de un widget de tamaño 0: la raíz es un flowcontainer vertical anclado por abajo y cualquier hijo con tamaño
    movería el estandarte."""
    live = PLANNING
    me = get(ME)
    on_route = 'TradeMarketIcon.IsOnDraftRoute'
    shown = f'Or(TradeMarketIcon.ShouldShowBanner, {on_route})'
    whoami = set_value(ME, f'Select_CString({live}, TradeMarket.GetLocationTitle.GetKey, {me})')
    # 1. Sin estandarte ni ruta: fuera de la lista.
    leave = [whoami]
    for n in range(SLOTS):
        drop = f'And({live}, And(Not({shown}), EqualTo_string({get(slot(n))}, {me})))'
        leave.append(set_value(slot(n), f"Select_CString({drop}, '', {get(slot(n))})"))
    leave += [set_value(ALIVE, f"Select_CString({live}, 'sí', {get(ALIVE)})"),
              set_value(BANNER, f"Select_CString(And({live}, TradeMarketIcon.ShouldShowBanner), 'sí', {get(BANNER)})")]
    # 2. Con estandarte o en la ruta: la indicación del juego decide.
    able = f"And({live}, And({shown}, Or({on_route}, Not(EqualTo_string({get(TIP)}, {RIGHT_CLICK_ONLY})))))"
    take = [whoami,
            set_value(ME_NAME, f'Select_CString({live}, TradeMarket.GetNameNoTooltip, {get(ME_NAME)})'),
            set_value(TIP, f'Select_CString(And({live}, {shown}), TradeMarket.GetMapModeClickTooltip, {get(TIP)})'),
            set_value(KNOWN, f"Select_CString({any_of([f'EqualTo_string({get(slot(n))}, {me})' for n in range(SLOTS)])}, "
                             "'yes', '')")]
    known = f"GetVariableSystem.HasValue('{KNOWN}', 'yes')"
    for n in range(SLOTS):
        free = f'StringIsEmpty({get(slot(n))})'
        take += [set_value(slot(n), f'Select_CString(And({able}, And({free}, Not({known}))), {me}, {get(slot(n))})'),
                 set_value(KNOWN, f"Select_CString(EqualTo_string({get(slot(n))}, {me}), 'yes', {get(KNOWN)})")]
    for n in range(SLOTS):
        mine = f'And({live}, EqualTo_string({get(slot(n))}, {me}))'
        take += [set_value(slot(n), f"Select_CString(And({mine}, Not({able})), '', {get(slot(n))})"),
                 set_value(slot_name(n), f'Select_CString({mine}, {get(ME_NAME)}, {get(slot_name(n))})')]
    take.append(set_value(FULL, f"Select_CString(And({able}, Not({known})), 'sí', {get(FULL)})"))
    taking = domicile_guard.guarded('aac_tp_mk_take', (live, shown), f'''widget = {{ name = aac_tp_mk_take size = {{ 0 0 }} alwaystransparent = yes
            {tick('aac_tp_mk_take', chr(10).join(take), '0.3')}
        }}''')
    return f'''widget = {{ name = aac_tp_mk_all size = {{ 0 0 }} alwaystransparent = yes
        widget = {{ name = aac_tp_mk size = {{ 0 0 }} alwaystransparent = yes
            visible = "[{live}]"
            {tick('aac_tp_mk', chr(10).join(leave), '0.3')}
        }}
        {taking.replace('size = { 1 1 }', 'size = { 0 0 }')}
    }}'''


ICON_ROOT = 'trade_market_map_icon'
ICON_MARKERS = ('datacontext = "[TradeMarketIcon.GetTradeMarket]"', "Not( IsGameViewOpen( 'trade_route_planner' ) )")


def adapt_icons(source: str) -> str:
    roots = [b for b in parse(source).children if b.get('name') == f'"{ICON_ROOT}"' or b.get('name') == ICON_ROOT]
    missing = [m for m in ICON_MARKERS if m not in source]
    if len(roots) != 1 or missing:
        raise ValueError(f'Icono de mercado del mapa no reconocido: {missing}')
    return apply_edits(source, [(roots[0].closing, roots[0].closing, '\n' + icon_widgets() + '\n')])


def map_act(n: int) -> Act:
    key = get(slot(n))
    return stop_act(f'{P}.AddTradeMarketToRoute( {market_of(key)} )', 'add', get(slot_name(n)), enabled=f'Not({contains(key)})',
                    reason="'Ya está en la ruta: Intro sobre su parada la quita'")


def map_row(n: int) -> Scalar:
    key = get(slot(n))
    market = market_of(key)
    text = join([get(slot_name(n)), f"Select_CString(ObjectsEqual({market}.Self, {HOME}), ', tu capital', '')",
                 f"Select_CString({contains(key)}, ', en la ruta', '')"])
    # Mayús+V: la ficha que el juego enseña sobre el mercado en el mapa (TRADE_GOODS_MAPMODE_TOOLTIP: nombre y
    # GetMarketTooltip), sin la indicación de clic izquierdo y derecho (petición del jugador: «es una mala indicación»).
    return Scalar(f'mk{n}', text, f'Not(StringIsEmpty({key}))', detail=f'{market}.GetMarketTooltip', action=map_act(n))


MAP_ROWS = (
    Scalar('mk_none', join(["'Ningún mercado del mapa que la ruta pueda tomar. Iconos vivos: '",
                            f"Select_CString(StringIsEmpty({get(ALIVE)}), 'no', {get(ALIVE)})", "', con estandarte: '",
                            f"Select_CString(StringIsEmpty({get(BANNER)}), 'no', {get(BANNER)})"]),
           'Not(' + any_of([f'Not(StringIsEmpty({get(slot(n))}))' for n in range(SLOTS)]) + ')'),
    *(map_row(n) for n in range(SLOTS)),
    Scalar('mk_full', "'Hay más mercados en el mapa de los que caben en esta lista'",
           f"GetVariableSystem.HasValue('{FULL}', 'sí')"),
)


# --- los bienes ---
GOODS_COUNT = join(["'Bienes transportados: '", num(f'GetDataModelSize({D}.GetTradeGoods)'), "' de '",
                    num(f'{P}.GetMaxTradeGoodsOnRoute')])
CARRIED_TEXT = join([f'{G}.GetNameNoTooltip', f"Select_CString({P}.IsPrimaryGood( {G}.Self ), ', principal', '')",
                     "'. Beneficio previsto: '", decimal(f'{D}.GetExpectedProfitForGood( {G}.Self )')])
CARRIED = Rows('carried', f'{D}.GetTradeGoods', CARRIED_TEXT,
               action=Act(f'{P}.RemoveTradeGoodTypeFromRoute( {G}.Self )', said=join(["'Quitado: '", f'{G}.GetNameNoTooltip'])))
SELECTED = f'{P}.GetSelectedTradeGoodType'
ADD_SELECTED = Scalar('add_selected', join(["'Añadir el bien elegido: '", f'{SELECTED}.GetNameNoTooltip']),
                      f'{P}.CanAddSelectedTradeGoodTypeToRoute', lazy=True,
                      action=Act(f'{P}.AddSelectedTradeGoodTypeToRoute', said=join(["'Añadido: '", f'{SELECTED}.GetNameNoTooltip'])))
SELECT = Act(f'{P}.SetSelectedTradeGoodTypeReplacingCarriedGood( {G}.Self )', then=(f'{G}.PlaySelectSound',),
             said=join(["'Elegido: '", f'{G}.GetNameNoTooltip']))
RECOMMENDED = 'RecommendedGood'
RECOMMENDED_TEXT = join([f'{G}.GetNameNoTooltip', "'. Beneficio: '", decimal(f'{RECOMMENDED}.GetProfit')])
RECOMMENDED_ROWS = NestedRows('recommended', f'{P}.GetRecommendedTradeGoodTypes', RECOMMENDED_TEXT, None,
                              context=f'{RECOMMENDED}.GetTradeGoodType', numbered=False, lazy=True,
                              visible=f'Not({P}.RouteContainsTradeGood( {G}.Self ))',
                              action=Act(f'{P}.AddOrReplaceTradeGoodType( {G}.Self )', then=(f'{G}.PlaySelectSound',),
                                         said=join(["'Añadido: '", f'{G}.GetNameNoTooltip'])))
NEED = 'TradeMarketRealmNeed'
NEED_TEXT = join([f'{G}.GetNameNoTooltip', "': faltan '", decimal(f'{NEED}.GetTotalUnmet')])
NEEDS = Rows('needs', f'{P}.GetRecommendedNeeds', NEED_TEXT, context=f'{NEED}.GetTradeGoodType', action=SELECT)

# Todos los bienes: una línea por categoría con sus nombres, como en encargar una ruta y en el mercado (0.10.2).
CATEGORY = 'TradeGoodCategory'
NAMES = 'aac_tp_gn'
NAMES_FOCUS = f'{NAMES}_focus'
NAME_COLUMNS = (list_text.Column('names', f'{G}.GetNameNoTooltip'),)
GOOD_TEXT = join([f'{G}.GetNameNoTooltip', f"Select_CString(ObjectsEqual({G}.Self, {SELECTED}), ', elegido', '')",
                  f"Select_CString({P}.RouteContainsTradeGood( {G}.Self ), ', en la ruta', '')"])


def goods_line(owner: str, model: str) -> tuple:
    def unfolded(sheet: Sheet, focused: str) -> str:
        pending = f"And({focused}, Not(EqualTo_string({get(NAMES_FOCUS)}, {owner})))"
        mark = set_value(NAMES_FOCUS, f"Select_CString({pending}, {owner}, {get(NAMES_FOCUS)})")
        gate = f"And({sheet.live}, EqualTo_string({get(NAMES_FOCUS)}, {owner}))"
        return (f'state = {{ name = {NAMES}_mark trigger_on_create = yes trigger_when = "[{pending}]" duration = 0.01 {mark} }}'
                + chr(10) + list_text.reader(NAMES, model, owner, gate, NAME_COLUMNS))
    return unfolded, list_text.settled(NAMES, owner), list_text.value(NAMES, owner, 'names', "''", "'Bienes sin leer'")


CATEGORY_READER, CATEGORY_READ, CATEGORY_NAMES = goods_line(
    join([get('aac_generation'), "'/'", f'{CATEGORY}.GetName']), f'{CATEGORY}.GetTradeGoodTypes')
SEVERAL = f'NotEqualTo_int32(GetDataModelSize({CATEGORY}.GetTradeGoodTypes), {ONE})'


def good_groups(key: str, model: str) -> NestedRows:
    return NestedRows(key, model, join([f'{CATEGORY}.GetName', "'. '", CATEGORY_NAMES]), f'{CATEGORY}.GetTradeGoodTypes',
                      child_text=GOOD_TEXT, child_action=SELECT, visible=SEVERAL, lazy=True, numbered=False, inline=True,
                      focused_unfolded=CATEGORY_READER, ready=CATEGORY_READ)


def misc_goods(key: str, model: str) -> NestedRows:
    reader, read, names = goods_line(join([get('aac_generation'), f"'/{key}'"]), model)
    return NestedRows(key, f"DataModelFirst(GetBasicNeedTradeGoodCategories, {ONE})",
                      join(["Localize('TRADE_MARKET_MISC_CATEGORY')", "': '", names]), model, child_text=GOOD_TEXT,
                      child_action=SELECT, available=f'GreaterThan_int32(GetDataModelSize({model}), {ZERO})', lazy=True,
                      numbered=False, inline=True, focused_unfolded=reader, ready=read)


GOOD_ROWS = (
    Scalar('goods_count', GOODS_COUNT), CARRIED, ADD_SELECTED,
    Scalar('recommended_title', "Localize('TRADE_ROUTE_PLANNER_MORE_TRADABLE_GOODS')",
           f'GreaterThan_int32(GetDataModelSize({P}.GetRecommendedTradeGoodTypes), {ZERO})'),
    RECOMMENDED_ROWS,
    Scalar('needs_title', "Localize('TRADE_ROUTE_PLANNER_RECOMMENDED_NEEDS')",
           f'GreaterThan_int32(GetDataModelSize({P}.GetRecommendedNeeds), {ZERO})'),
    NEEDS,
    Scalar('all_title', "Localize('TRADE_ROUTE_PLANNER_ALL_TRADE_GOODS')"),
    good_groups('basic_goods', 'GetBasicNeedTradeGoodCategories'),
    good_groups('other_goods', 'GetNonBasicNeedTradeGoodCategories'),
    misc_goods('misc_basic', 'GetBasicTradeGoodsAloneInNeedCategory'),
    misc_goods('misc_other', 'GetNonBasicTradeGoodsAloneInNeedCategory'),
)

# --- resultados de la ruta (1.21.2: vbox_route_needs_summary, solo en rutas de distribución, IsInNeedsMode) ---
# El juego rehízo el panel: por cada mercado de la ruta (GetRouteEffects, TradeRouteEffects) enseña los efectos que
# cambia la ruta (modo Resultados: tus posesiones, condados, todo el mercado, personajes y posesiones de otros) o las
# necesidades que cubre (modo Necesidades: bien o categoría, cubierto por la ruta / sin cubrir). Un botón cambia de modo
# (ToggleShowRouteNeedsMode) y una casilla limita a tus posesiones (ToggleShowAllRouteNeeds).
ENOUGH = f'{P}.HasEnoughTradeMarketsOnRoute'
NO_CHANGES = f'{P}.ShouldShowNoRouteChangesMessage'
SHOWING_NEEDS = f'{P}.IsShowingRouteNeedsMode'
IMPACT = f'And({ENOUGH}, Not({NO_CHANGES}))'
ROUTE_EFFECTS = f'{P}.GetRouteEffects'
RE = 'TradeRouteEffects'
TARGET = 'TradeRouteEffectTarget'
MARKET_NAME = f'{RE}.GetMarket.GetNameNoTooltip'
TARGET_TEXT = join([f'{TARGET}.GetName', "': '", f'{TARGET}.GetDescription'])
ALL_MARKET = f"Select_CString(StringIsEmpty({RE}.GetMarketDescription), '', Concatenate('. Todo el mercado: ', {RE}.GetMarketDescription))"
MODE_TEXT = join(["'Mostrando: '", f"Select_CString({SHOWING_NEEDS}, Localize('TRADE_ROUTE_PLANNER_DISTRIBUTION_NEEDS'), "
                                   "Localize('TRADE_ROUTE_PLANNER_DISTRIBUTION_RESULTS'))", "'. Intro: cambiar'"])
OWN_ONLY = f'Not({P}.IsShowingAllRouteNeeds)'
OWN_TEXT = join(["Localize('MARKET_WINDOW_PLAYER_HOLDINGS')", f"Select_CString({OWN_ONLY}, ': marcado', ': sin marcar')",
                 "'. Intro: cambiar'"])


def effect_section(key: str, label: str, model: str, first: bool = False) -> NestedRows:
    """Un apartado de efectos (vbox_trade_route_effects_section) de cada mercado: el mercado y lo que cambia."""
    head = [MARKET_NAME, ALL_MARKET] if first else [MARKET_NAME]
    return NestedRows(key, ROUTE_EFFECTS, join([*head, "'. '", label, "': '", num(f'GetDataModelSize({RE}.{model})')]),
                      f'{RE}.{model}', TARGET_TEXT, available=IMPACT, numbered=False,
                      visible=f'And(Not({SHOWING_NEEDS}), {RE}.HasEffects)' if first else
                      f'And(Not({SHOWING_NEEDS}), GreaterThan_int32(GetDataModelSize({RE}.{model}), {ZERO}))')


ROUTE_NEED = 'TradeRouteNeed'
COLUMN = f'{ROUTE_NEED}.GetColumn'
COVERED = join(["': cubre '", decimal(f'{COLUMN}.GetCoveredByDraft'), "' de '", decimal(f'{COLUMN}.GetUnmetNeed'),
                f"Select_CString({COLUMN}.IsMetByDraft, ', cubierta', '')",
                f"Select_CString({COLUMN}.IsLostByDraft, ', la ruta la pierde', '')"])
NEED_VARIANTS = (Variant(f'Not({ROUTE_NEED}.IsCategory)', join([f'{ROUTE_NEED}.GetGood.GetName', COVERED])),
                 Variant(f'{ROUTE_NEED}.IsCategory', join([f'{ROUTE_NEED}.GetCategory.GetName', COVERED])))
RESULT_ROWS = (
    Scalar('not_two', "Localize('TRADE_ROUTE_PLANNER_DISTRIBUTION_NOT_TWO_MARKETS')", f'Not({ENOUGH})'),
    Scalar('no_changes', f'{P}.GetNoRouteChangesMessage', f'And({ENOUGH}, {NO_CHANGES})'),
    Scalar('results_mode', MODE_TEXT, IMPACT,
           f"SelectLocalization({SHOWING_NEEDS}, 'TRADE_ROUTE_PLANNER_DISTRIBUTION_NEEDS_TT', 'TRADE_ROUTE_PLANNER_DISTRIBUTION_RESULTS_TT')",
           action=Act(f'{P}.ToggleShowRouteNeedsMode',
                      said=join(["'Mostrando: '", f"Select_CString({SHOWING_NEEDS}, Localize('TRADE_ROUTE_PLANNER_DISTRIBUTION_RESULTS'), "
                                                  "Localize('TRADE_ROUTE_PLANNER_DISTRIBUTION_NEEDS'))"]))),
    Scalar('own_only', OWN_TEXT, ENOUGH, "Localize('TRADE_ROUTE_PLANNER_ROUTE_NEEDS_YOUR_HOLDINGS_TT')",
           action=Act(f'{P}.ToggleShowAllRouteNeeds',
                      said=join(["Localize('MARKET_WINDOW_PLAYER_HOLDINGS')",
                                 f"Select_CString({OWN_ONLY}, ': sin marcar', ': marcado')"]))),
    effect_section('fx_own', "Localize('TRADE_ROUTE_PLANNER_EFFECTS_YOUR_HOLDINGS')", 'GetOwnHoldings', first=True),
    effect_section('fx_counties', "'Condados'", 'GetCountyTargets'),
    effect_section('fx_characters', "'Personajes'", 'GetCharacterTargets'),
    effect_section('fx_others', "Localize('TRADE_ROUTE_PLANNER_EFFECTS_OTHER_HOLDINGS')", 'GetOtherHoldings'),
    NestedRows('route_needs', ROUTE_EFFECTS, join([MARKET_NAME, "'. Necesidades: '", num(f'GetDataModelSize({RE}.GetNeeds)')]),
               f'{RE}.GetNeeds', child_variants=NEED_VARIANTS, child_lazy=True, available=IMPACT, numbered=False,
               visible=f'And({SHOWING_NEEDS}, {RE}.HasNeeds)'),
)

CREATE = f'{P}.CreateTradeRouteCommand'
EDIT = f'{P}.EditTradeRouteCommand'
# Prueba de la 0.10.3: IsValidCommand( EditTradeRouteCommand ) en el enabled de Ctrl+Intro, evaluado en cada fotograma
# también en una ruta nueva (And no cortocircuita), dejó ~130 «Trying to edit an invalid trade route» por segundo en
# error.log. Cada comando se evalúa solo en su caso (el botón nativo de editar solo se ve editando): command_guards.
CREATE_OK = 'aac_tp_create_ok'
EDIT_OK = 'aac_tp_edit_ok'


def command_guards() -> str:
    widgets = ''
    for name, guard, variable, command in (('aac_tp_create_guard', f'Not({EDITING})', CREATE_OK, CREATE),
                                           ('aac_tp_edit_guard', EDITING, EDIT_OK, EDIT)):
        statements = set_value(variable, f"Select_CString(IsValidCommand( {command} ), 'yes', '')")
        widgets += domicile_guard.guarded(name, (guard,), f'''widget = {{ name = {name}_tick size = {{ 1 1 }} alwaystransparent = yes
            {tick(name, statements, '0.1')}
        }}''')
    return widgets


CONFIRM = (
    Act(f'{P}.ConfirmTradeRoute', enabled=f"And(Not({EDITING}), GetVariableSystem.HasValue('{CREATE_OK}', 'yes'))",
        reason=join(["'No se puede crear. '", f'GetCommandDesc( {CREATE} )']), reread=False),
    Act(f'{P}.ConfirmTradeRoute', enabled=f"And(And({EDITING}, {CHANGED}), GetVariableSystem.HasValue('{EDIT_OK}', 'yes'))",
        reread=False),
    Act(f'{P}.Close', enabled=f'And({EDITING}, Not({CHANGED}))', reread=False),
)
CATEGORIES = (
    Category('route', "'Ruta comercial'", ROUTE_ROWS, edges=True),
    Category('map', "'Mercados del mapa'", MAP_ROWS, edges=True),
    Category('trades', "'Mejores comercios'", TRADE_ROWS, available=f'{P}.IsInProfitMode', edges=True),
    Category('results', "'Resultados de la ruta'", RESULT_ROWS, available=f'{P}.IsInNeedsMode', edges=True),
    Category('goods', "'Bienes'", GOOD_ROWS, edges=True),
)
SHEET = Sheet(
    **sheet_options(SPEC), root=P, root_widget='aac_trade_planner_sheet', identity="'planner'",
    categories=CATEGORIES, tabs=(), fixed_count=2, notices=NOTICES, confirm=CONFIRM, foreign_roots=(POPUP,),
    ceded=(f'[{P}.ConfirmTradeRoute]', (f'[{P}.Close]', 'text', 'CLOSE_LABEL')))
VARIABLES = (SHEET.variables() + list_text.names(NAMES, NAME_COLUMNS) + (NAMES_FOCUS, BEFORE, CHECK, NAME, CREATE_OK, EDIT_OK)
             + tuple(slot(n) for n in range(SLOTS)) + tuple(slot_name(n) for n in range(SLOTS))
             + (ME, ME_NAME, KNOWN, ALIVE, BANNER, FULL, TIP))
MARKERS = (f'datacontext = "[{P}.GetTradeRouteDraft]"', f'onclick = "[{P}.ClearTradeMarkets]"',
           'text = "TRADE_ROUTE_PLANNER_MARKET_STOP_HINT"', f'onclick = "[{P}.ConfirmTradeRoute]"', f'onclick = "[{P}.Close]"',
           f'enabled = "[IsValidCommand( {CREATE} )]"', f'enabled = "[IsValidCommand( {EDIT} )]"', 'text = "CLOSE_LABEL"',
           f'datamodel = "[{D}.GetTradeGoods]"', f'onrightclick = "[{P}.RemoveTradeGoodTypeFromRoute( {G}.Self )]"',
           f'onclick = "[{P}.AddSelectedTradeGoodTypeToRoute]"', f'onclick = "[{P}.AddOrReplaceTradeGoodType( {G}.Self )]"',
           f'datamodel = "[{P}.GetRecommendedNeeds]"', f'datacontext = "[{NEED}.GetTradeGoodType]"',
           f'name = "{POPUP}"',
           # 1.21.2: resultados de la ruta.
           f'datamodel = "[{ROUTE_EFFECTS}]"', f'onclick = "[{P}.ToggleShowRouteNeedsMode]"',
           f'onclick = "[{P}.ToggleShowAllRouteNeeds]"', f'datamodel = "[{RE}.GetNeeds]"',
           f'datamodel = "[{RE}.GetOwnHoldings]"', f'datamodel = "[{RE}.GetCountyTargets]"',
           f'datamodel = "[{RE}.GetCharacterTargets]"', f'datamodel = "[{RE}.GetOtherHoldings]"',
           f'text = "[{RE}.GetMarketDescription]"', f'text = "[{P}.GetNoRouteChangesMessage]"',
           f'datacontext = "[{ROUTE_NEED}.GetColumn]"', f'visible = "[{P}.IsInNeedsMode]"')


def adapt_window(source: str, session: str) -> str:
    """Latido, hoja y comprobación al final de la raíz: la ventana no tiene _show/_hide propios."""
    block = main_tab_sheet.root_block(source, ROOT)
    for marker in MARKERS:
        if marker not in source:
            raise ValueError(f'Estructura nativa de {ROOT} no reconocida: {marker}')
    SHEET.check_shortcuts(parse(source))
    return apply_edits(source, [(block.closing, block.closing, '\n' + main_tab_sheet.beat(SHEET) + '\n' + checker(SHEET) + '\n' + command_guards()
                                 + '\n' + SHEET.window_widgets(session))])


def build(game: Path, hud: str, session: str, bindings: dict[str, str]) -> tuple[str, dict[str, str]]:
    import map_icons
    hud, windows = main_tab_sheet.build(SHEET, SOURCE, adapt_window, game, hud, session, bindings, beating=True, fresh=True)
    windows[map_icons.RELATIVE] = map_icons.adapt(game)
    return hud, windows


def contract() -> dict[str, object]:
    return main_tab_sheet.contract(SPEC, SHEET, tab_source=None, shortcuts={
        'open': 'Intro (quitar una parada o un bien, añadir tu capital, un mercado del mapa, los mercados de un comercio o un bien recomendado, elegir un bien)',
        'goods': 'Derecha e Izquierda: bienes de la línea de una categoría',
        'confirm': 'Ctrl+Intro (crear la ruta o confirmar los cambios; los botones nativos ceden Intro)',
        'close': 'Escape (nativo: descartar)'})
