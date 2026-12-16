"""Comercio (F5, trade_window) navegable con el motor común de hojas (0.10.2).

Pedido del jugador (7 de diciembre de 2026): «Empieza con la hoja F5 y la prueba de la fase 0» del diseño
(docs/diseno-comercio-2026-12-07.md). Desde CK3 1.21, F5 abre Comercio y la Corte pasó a F6.

Perspectiva de gobernante (la de la captura del jugador), en el orden de window_trade.gui:
- pestaña Rutas comerciales (Ctrl+1): las rutas de distribución (o las de beneficio, para un mercader) con su número y
  máximo, cada ruta con sus bienes (iconos con cantidad en la ventana; solo los que tienen transacciones) y las acciones
  «Cambiar» (abre el planificador, aún sin lectura) y «Quitar» (la confirmación del juego, ya leída); «Crear ruta»
  (Intro: TradeWindow.PlanNewTradeRoute; el botón nativo hereda Intro y Alt+C y se cede); las rutas encargadas; tus
  mercados con su peaje si son tuyos, cada necesidad sin cubrir (los iconos de la cabecera, todos, también los del
  «+»), «Ver el mercado» (ventana aún sin lectura) y «Tus posesiones» (pliega y despliega como la flecha nativa). Las
  posesiones desplegadas van al final de la categoría, agrupadas por mercado (una lista anidada tiene dos niveles);
- pestaña Experiencia comercial (Ctrl+2, solo mercaderes): lectura pendiente;
- pestaña Mercaderes clientes (Ctrl+3): las decisiones de invitar y patrocinar (Intro abre su detalle), cada cliente
  con el tamaño de su compañía, su carta y su tributo; Intro abre su ficha, Mayús+Intro su menú de interacciones y
  Ctrl+Intro «Encargar una ruta comercial» (su ventana la lee trade_interaction_sheet).

Sin leer todavía: estadísticas y competidores del mercader, desglose del máximo de rutas y modificadores de cada ruta
(solo su número). Las necesidades de cada posesión se leen por nombre con un lector secuencial (list_text) que cuelga
de la posesión enfocada.

0.10.3: el planificador de rutas y la ventana del mercado tienen hoja propia (trade_planner_sheet, trade_market_sheet);
la sonda inerte de la fase 0 (0.10.2) confirmó que AddTradeMarketToRoute y sus parejas compilan con un TradeMarket.
"""
from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import campaign_sheets
import list_text
import main_tab_sheet
from gui_expr import balance, decimal, has_items, num, size
from sheet_engine import Act, Category, NestedRows, RowAction, Rows, Scalar, Sheet, Tab, Variant, pending, sheet_options
from shortcut_diagnostics import get, join, set_value

SPEC = campaign_sheets.spec('trade')
SOURCE = 'game/gui/window_trade.gui'
ROOT = 'trade_window'
NOTICES = ('', 'category', 'tab', 'native', 'nativekey')
W = 'TradeWindow'
C = f'{W}.GetCharacter'
PROFIT = 'CanPlayerUseProfitMode'
TABS = (
    Tab('routes', f'{W}.IsShowTradeRoutes', "Localize('TRADE_WINDOW_TRADE_ROUTES')"),
    Tab('experience', f'{W}.IsShowTradeExperience', "Localize('TRADE_WINDOW_TRADE_EXPERIENCE')"),
    Tab('clients', f'{W}.IsShowClients', "Localize('TRADE_WINDOW_CLIENTS')"),
)

# --- Rutas (widget_distribution_trade_route_item, widget_profit_trade_route_item, widget_commission_trade_route_item) ---
R = 'TradeRoute'
GOODS = f'{R}.GetTradeGoods'
MODIFIERS = 'TradeRouteItem.GetTimedModifiers'
DESTROY = f'{R}.DestroyTradeRouteCommand'
ROUTE_TEXT = join([f'{R}.GetNameNoTooltip', f"Select_CString({R}.IsSuspended, '. Suspendida', '')",
                   f"Select_CString({has_items(MODIFIERS)}, Concatenate('. Modificadores: ', {num(size(MODIFIERS))}), '')"])
PROFIT_TEXT = join([ROUTE_TEXT, "'. Beneficio del último mes: '", balance(f'{R}.GetGoldEarnedLastTick')])
# TRADE_ROUTE_TOOLTIP_SUSPENDED: el motivo de la suspensión.
ROUTE_DETAIL = f"Select_CString({R}.IsSuspended, {R}.GetSuspendReasonDesc, '')"
# trade_route_goods_list: icono del bien con la cantidad vendida, solo si la ruta comercia con él.
GOOD_TEXT = join(['TradeGoodType.GetName', "': '", decimal(f'{R}.GetSellAmountForGood(TradeGoodType.Self)')])
GOOD_SHOWN = f'{R}.HasAnyTransactionForGood(TradeGoodType.Self)'
EDIT = RowAction('edit', join(["Localize('EDIT_TRADE_ROUTE_LABEL')", f"Select_CString({R}.IsCommissionRoute, ', no disponible', '')"]),
                 intro=Act(f'{W}.EditTradeRoute(TradeRouteItem.GetTradeRoute)', enabled=f'Not({R}.IsCommissionRoute)',
                           reason="Localize('CANNOT_EDIT_CONTRACT_TRADE_ROUTE')", reread=False),
                 detail="Localize('EDIT_TRADE_ROUTE_TT')")
REMOVE = RowAction('remove', "Localize('REMOVE_ROUTE_LABEL')",
                   intro=Act(f'CreateCommandPopup({DESTROY})', enabled=f'IsValidCommand({DESTROY})',
                             reason=f'GetCommandDesc({DESTROY})', reread=False),
                   visible=f'IsValidCommand({DESTROY})')


# 1.21.2: cambiar y quitar una ruta de distribución, y crear una ruta, solo se ven si el jugador puede planificar rutas
# (CanPlayerPlanTradeRoutes: falso con las rutas de distribución automáticas). Las de beneficio no cambian.
PLAN = 'CanPlayerPlanTradeRoutes'
DIST_EDIT = replace(EDIT, visible=PLAN)
DIST_REMOVE = replace(REMOVE, visible=f'And({PLAN}, IsValidCommand({DESTROY}))')


def routes(key: str, model: str, text: str, available: str, actions: tuple[RowAction, ...]) -> NestedRows:
    return NestedRows(key, model, text, GOODS, GOOD_TEXT, detail=ROUTE_DETAIL, context='TradeRouteItem.GetTradeRoute',
                      child_visible=GOOD_SHOWN, available=available, actions=actions)


DISTRIBUTION = routes('distribution_routes', f'{W}.GetDistributionRoutes', ROUTE_TEXT, f'Not({PROFIT})', (DIST_EDIT, DIST_REMOVE))
PROFIT_ROUTES = routes('profit_routes', f'{W}.GetProfitRoutes', PROFIT_TEXT, PROFIT, (EDIT, REMOVE))
NO_ROUTES = Scalar('no_routes', f"Select_CString({PROFIT}, Localize('NO_PROFIT_ROUTES'), Localize('NO_DISTRIBUTION_ROUTES'))",
                   f'Or(And(Not({PROFIT}), Not({has_items(f"{W}.GetDistributionRoutes")})), '
                   f'And({PROFIT}, Not({has_items(f"{W}.GetProfitRoutes")})))')
CREATE = Scalar('create_route', join(["Localize('TRADE_WINDOW_CREATE_ROUTE_BUTTON')",
                                      f"Select_CString({W}.CanPlanNewTradeRoute, '', ', no disponible')"]), PLAN,
                detail=f"Select_CString({W}.CanPlanNewTradeRoute, Localize('TRADE_WINDOW_CREATE_ROUTE_BUTTON_TT'), "
                       f"{W}.GetPlanNewTradeRouteDisabledTooltip)",
                action=Act(f'{W}.PlanNewTradeRoute', enabled=f'{W}.CanPlanNewTradeRoute',
                           reason=f'{W}.GetPlanNewTradeRouteDisabledTooltip', reread=False))


# --- Rutas automáticas (1.21.2, button_toggle_distribution_route_automation junto al título de las rutas) ---
# El módulo 'distribution_routes' de la IA compañera crea y actualiza las rutas de distribución cada mes
# (TRADE_WINDOW_AUTOMATE_DISTRIBUTION_ROUTES_TT_DESC). Se ve sin el modo de beneficio o con el módulo ya activo.
AUTO_COMMAND = "GetToggleCompanionAIModuleCommand('distribution_routes')"
AUTO_ON = "GetPlayer.HasCompanionAIModule('distribution_routes')"
AUTO_NAME = "Localize('TRADE_WINDOW_AUTOMATE_DISTRIBUTION_ROUTES')"
AUTOMATION = Scalar(
    'route_automation',
    join([AUTO_NAME, f"Select_CString({AUTO_ON}, ': activadas', ': desactivadas')",
          f"Select_CString(IsValidCommand({AUTO_COMMAND}), '. Intro: cambiar', Concatenate('. No disponible: ', GetCommandDesc({AUTO_COMMAND})))"]),
    f'Or(Not({PROFIT}), {AUTO_ON})', "Localize('TRADE_WINDOW_AUTOMATE_DISTRIBUTION_ROUTES_TT')",
    # Se anuncia el estado al que pasa: el juego aplica el comando después del onclick (como los ejércitos automáticos).
    action=Act(f'PostCommand( {AUTO_COMMAND} )', enabled=f'IsValidCommand({AUTO_COMMAND})',
               reason=f'GetCommandDesc({AUTO_COMMAND})',
               said=join([AUTO_NAME, f"Select_CString({AUTO_ON}, ': desactivadas', ': activadas')"])))


def count_label(concept: str, getter: str, maximum: bool = True) -> str:
    """YOUR_*_ROUTES_TITLE usan TradeWindow.GetCharacter (contexto): «Tus Rutas de distribución: 0 de 1»."""
    parts = ["'Tus '", f"Localize('{concept}')", "': '", num(f'{C}.GetCurrent{getter}')]
    return join(parts + (["' de '", num(f'{C}.GetMax{getter}')] if maximum else []))


ROUTES_LABEL = (f"Select_CString({PROFIT}, {count_label('game_concept_profit_routes', 'ProfitRouteCount')}, "
                f"{count_label('game_concept_distribution_routes', 'DistributionRouteCount')})")

# --- Rutas encargadas (YOUR_ISSUED_COMMISSION_ROUTES_TITLE) y por encargo (YOUR_COMMISSION_ROUTES_TITLE, mercader) ---
ISSUE, ACCEPT = 'GetPlayer.CanIssueCommissionRoutes', 'GetPlayer.CanAcceptCommissionRoutes'
# 1.21.2: el juego solo dice cuándo termina el contrato dentro de su periodo de penalización.
COMMISSION_TEXT = join([ROUTE_TEXT, f"Select_CString({R}.IsCommissionWithinPenaltyPeriod, "
                                    f"Concatenate('. Termina en ', {R}.GetCommissionTimeRemaining), '')"])
MERCHANT = RowAction('merchant', join(["'Mercader: '", f'{R}.GetOwner.GetUINameNoTooltip']), person=f'{R}.GetOwner')
PATRON = RowAction('patron', join(["'Patrón: '", f'{R}.GetCommissioner.GetUINameNoTooltip']), person=f'{R}.GetCommissioner')
ISSUED = routes('issued_routes', f'{W}.GetIssuedCommissionRoutes', COMMISSION_TEXT, ISSUE, (MERCHANT, REMOVE))
ACCEPTED = routes('commissioned_routes', f'{W}.GetCommissionedRoutes', COMMISSION_TEXT, ACCEPT, (PATRON, REMOVE))
COMMISSIONS_LABEL = (f"Select_CString({ISSUE}, {count_label('game_concept_commissioned_routes', 'IssuedCommissionRouteCount', False)}, "
                     f"{count_label('game_concept_commission_routes', 'CommissionRouteCount')})")
COMMISSIONS_EMPTY = (f"Select_CString({ISSUE}, Localize('NO_COMMISSION_ROUTES_RULER_PERSPECTIVE'), "
                     f"Localize('NO_COMMISSION_ROUTES_MERCHANT_PERSPECTIVE'))")

# --- Tus mercados (vbox_relevant_trade_market_item y button_trade_market_group_header) ---
M = 'TradeMarket'
NEEDS = f'{M}.GetRealmNeeds'
HOLDINGS = 'RelevantTradeMarket.GetHoldings'
EXPANDED = 'RelevantTradeMarket.IsExpanded'
# El icono de peaje solo se ve en tus mercados (TradeMarket.GetOwner.IsLocalPlayer).
MARKET_TEXT = join([f'{M}.GetNameNoTooltip',
                    f"Select_CString({M}.GetOwner.IsLocalPlayer, Concatenate('. Peaje: ', {M}.GetTollLevelForCharacter(GetPlayer).GetName), '')",
                    f"Select_CString({has_items(NEEDS)}, Concatenate('. Necesidades sin cubrir: ', {num(size(NEEDS))}), "
                    "'. Sin necesidades sin cubrir')"])
MARKET_DETAIL = join(["'Capital del mercado: '", f'{M}.GetLocationTitle.GetNameNoTooltip'])
NEED = 'TradeMarketRealmNeed'
# widget_market_need_holdings_tooltip: el bien o la categoría, lo que falta, tus posesiones que lo necesitan y si un
# monopolio lo explota. Un bien y una categoría son variantes: Select_CString no cortocircuita.
NEED_REST = join(["': faltan '", decimal(f'{NEED}.GetTotalUnmet')])
NEED_DETAIL = join(["'Posesiones tuyas que lo necesitan: '", num(size(f'{NEED}.GetHoldings')),
                    f"Select_CString({NEED}.IsExploited, '. Lo explota un monopolio', '')"])
NEED_VARIANTS = (Variant(f'Not({NEED}.IsCategory)', join([f'{NEED}.GetTradeGoodType.GetName', NEED_REST]), NEED_DETAIL),
                 Variant(f'{NEED}.IsCategory', join([f'{NEED}.GetCategory.GetName', NEED_REST]), NEED_DETAIL))
OPEN_MARKET = RowAction('open_market', "'Ver el mercado'",
                        intro=Act(f"OpenGameViewData('trade_market_window', {M}.Self)", reread=False))  # 0.10.3: la lee trade_market_sheet
# MARKET_WINDOW_PLAYER_HOLDINGS con su flecha (RelevantTradeMarket.ToggleExpanded); se relee con el nuevo estado.
FOLD = RowAction('holdings', join(["Localize('MARKET_WINDOW_PLAYER_HOLDINGS')", "': '", num(size(HOLDINGS)),
                                   f"Select_CString({EXPANDED}, ', desplegadas', ', plegadas')"]),
                 intro=Act('RelevantTradeMarket.ToggleExpanded'))
MARKETS = NestedRows('market_list', f'{W}.GetRelevantTradeMarkets', MARKET_TEXT, NEEDS, detail=MARKET_DETAIL,
                     context='RelevantTradeMarket.GetMarket', child_variants=NEED_VARIANTS, child_lazy=True,
                     actions=(OPEN_MARKET, FOLD))
HOLDING = 'RelevantTradeMarketHolding'
# Cada posesión: prioridad en el mercado (HOLDING_MARKET_PRIORITY_TT), provincia y sus necesidades: el juego muestra un icono
# por cada una (TradeNeed, bien o categoría). 0.10.2, a petición del jugador: sus nombres, que se acumulan con list_text solo
# para la posesión enfocada. Bienes y categorías van en dos lectores: GetGood y GetCategory solo existen en su tipo.
HOLDING_NEEDS = f'{HOLDING}.GetNeeds'
NEEDS_READER = 'aac_tr_hn'
HOLDING_OWNER = join([get('aac_generation'), "'/'", 'Title.GetNameNoTooltip', "'/'", num(size(HOLDING_NEEDS))])
NEED_COLUMNS = (list_text.Column('names', "''"),)
# Como los iconos nativos: el bien con datacontext TradeNeed.GetGood y la categoría con TradeNeed.GetCategory, cada uno
# en su contenedor (list_text.Kind): leer GetGood en una categoría daría errores en cada lectura.
NEED_KINDS = (list_text.Kind('Not(TradeNeed.IsCategory)', 'TradeNeed.GetGood', ('TradeGoodType.GetName',)),
              list_text.Kind('TradeNeed.IsCategory', 'TradeNeed.GetCategory', ('TradeGoodCategory.GetName',)))
NEED_NAMES = list_text.value(NEEDS_READER, HOLDING_OWNER, 'names', num(size(HOLDING_NEEDS)), num(size(HOLDING_NEEDS)))
HOLDING_HEAD = join(["'Prioridad '", num(f'{HOLDING}.GetMarketPriority'), "': '", 'Title.GetProvince.GetName'])
# «Prioridad 1: Praha. Necesidades: Pieles, Comodidades». Si el lector falla o no da nombres, el número, como antes.
HOLDING_TEXT = join([HOLDING_HEAD, "'. Necesidades: '", NEED_NAMES])
HOLDING_VARIANTS = (Variant(list_text.settled(NEEDS_READER, HOLDING_OWNER), HOLDING_TEXT),)


NEEDS_FOCUS = f'{NEEDS_READER}_focus'


def holding_readers(sheet: Sheet, focused: str) -> str:
    """El lector de necesidades, dentro de la posesión enfocada.

    `focused` usa el índice de la posesión, que dentro de cada necesidad es el de la necesidad (list_text no admite el
    índice del padre): una marca copia la identidad de la posesión enfocada y el lector se abre con ella.

    Sesión 11e8fbdf: la marca se disparaba con «posesión enfocada», que siempre es cierto mientras su contenedor se ve
    (el contenedor se oculta al irse el foco antes de que la condición cambie). trigger_when solo se dispara en un cambio
    a cierto: al volver a una posesión ya leída, o al reabrir F5, no se disparaba y la posesión callaba. Ahora la
    condición incluye «aún no marcada», que pasa a falso en cuanto la marca se escribe.
    """
    pending = f"And({focused}, Not(EqualTo_string({get(NEEDS_FOCUS)}, {HOLDING_OWNER})))"
    mark = set_value(NEEDS_FOCUS, f"Select_CString({pending}, {HOLDING_OWNER}, {get(NEEDS_FOCUS)})")
    gate = f"And({sheet.live}, EqualTo_string({get(NEEDS_FOCUS)}, {HOLDING_OWNER}))"
    return (f'state = {{ name = {NEEDS_READER}_mark trigger_on_create = yes trigger_when = "[{pending}]" duration = 0.01 {mark} }}' + chr(10) +
            list_text.reader(NEEDS_READER, HOLDING_NEEDS, HOLDING_OWNER, gate, NEED_COLUMNS, kinds=NEED_KINDS))


HOLDING_GROUPS = NestedRows('market_holdings', f'{W}.GetRelevantTradeMarkets',
                            join(["Localize('MARKET_WINDOW_PLAYER_HOLDINGS')", "', '", f'{M}.GetNameNoTooltip']),
                            HOLDINGS, context='RelevantTradeMarket.GetMarket', child_context=f'{HOLDING}.GetBarony',
                            child_variants=HOLDING_VARIANTS, child_unfolded=holding_readers,
                            visible=EXPANDED, lazy=True, numbered=False)

# --- Mercaderes clientes ---
CLIENTS = f'{W}.GetClientCharacterList.AccessCharacterList.GetList'


def decision(key: str) -> Scalar:
    """button_decision_entry de la pestaña: visible si el juego muestra la decisión; Intro abre su detalle."""
    found = f"GetDecisionWithKey('{key}')"
    return Scalar(key, join(['Decision.GetTitleForPlayer', "Select_CString(Decision.IsPossibleForPlayer, '', ', no disponible')"]),
                  f'{found}.IsShownForPlayer', 'Decision.GetDescriptionForPlayer',
                  action=Act(f'{W}.OnDecisionClick(Decision.Self)', reread=False), context=found)


DECISIONS = (decision('invite_merchants_decision'), decision('gdp_sponsor_merchant_company_decision'))
SORTED = Scalar('clients_sorted', "Localize('TRADE_WINDOW_CLIENTS_SORTED_BY_COMPANY_SIZE')", has_items(CLIENTS))
COMMISSION = 'commission_trade_route_interaction'
# hbox_trade_client_list_item: nombre, tamaño de la compañía (ley con la marca company_size), la carta concedida o no
# (MerchantHasCharterFromScopePatron) y el tributo que paga (ClientCharacterList.GetTaxContribution, formato |=1).
CLIENT_TEXT = join(['Character.GetUINameNoTooltip', "'. '", "Character.GetActiveLawInGroupWithFlag('company_size').GetNameNoTooltip",
                    "Select_CString(MerchantHasCharterFromScopePatron(Character, GetPlayer), ', con carta', ', sin carta')",
                    "'. Tributo: '", balance(f'{W}.GetClientCharacterList.GetTaxContribution(CharacterListItem.Self)')])
CLIENT_DETAIL = join(["Character.GetActiveLawInGroupWithFlag('company_size').GetEffectDescription", "'. '",
                      "Character.GetPlayerInteractionTooltip('commission_trade_route_interaction')"])
CLIENT_ROWS = Rows('clients', CLIENTS, CLIENT_TEXT, CLIENT_DETAIL, 'CharacterListItem.GetCharacter', True,
                   ctrl=(Act(f"Character.OpenPlayerInteraction('{COMMISSION}')",
                             enabled=f"And(Character.IsPlayerInteractionShown('{COMMISSION}'), Character.IsPlayerInteractionValid('{COMMISSION}'))",
                             reason=f"Character.GetPlayerInteractionTooltip('{COMMISSION}')", reread=False),))
NO_CLIENTS = Scalar('no_clients', "Localize('TRADE_WINDOW_CLIENTS_EMPTY')", f'Not({has_items(CLIENTS)})')

CATEGORIES = (
    Category('routes', ROUTES_LABEL, (AUTOMATION, DISTRIBUTION, PROFIT_ROUTES, NO_ROUTES, CREATE), tab='routes'),
    Category('commissions', COMMISSIONS_LABEL, (ISSUED, ACCEPTED), available=f'Or({ISSUE}, {ACCEPT})', empty=COMMISSIONS_EMPTY,
             tab='routes'),
    Category('markets', "Localize('YOUR_TRADE_MARKETS_TITLE')", (MARKETS, HOLDING_GROUPS), available='GetPlayer.IsLandedRuler',
             empty="Localize('TRADE_WINDOW_NO_RELEVANT_TRADE_MARKETS')", tab='routes'),
    pending(TABS[1]),
    Category('clients_tab', TABS[2].label, (*DECISIONS, SORTED, CLIENT_ROWS, NO_CLIENTS), tab='clients'),
)
# Las dos subventanas del mercader (lista de comerciantes y competidores) tienen su botón de cerrar con Intro: son otras
# ventanas, solo con el modo de beneficio, y quedan fuera de la hoja.
SHEET = Sheet(
    **sheet_options(SPEC), root=W, root_widget='aac_trade_sheet', identity='UIntToString(GetPlayer.GetID)',
    categories=CATEGORIES, tabs=TABS, fixed_count=0, notices=NOTICES, ceded=(f'[{W}.PlanNewTradeRoute]',),
    foreign_roots=('trader_character_list_window', 'competitors_leaderboard_window'))
VARIABLES = SHEET.variables() + list_text.names(NEEDS_READER, NEED_COLUMNS) + (NEEDS_FOCUS,)
MARKERS = (f'down = "[{W}.IsShowTradeRoutes]"', f'down = "[{W}.IsShowTradeExperience]"', f'down = "[{W}.IsShowClients]"',
           f'datamodel = "[{W}.GetDistributionRoutes]"', f'datamodel = "[{W}.GetProfitRoutes]"',
           f'datamodel = "[{W}.GetCommissionedRoutes]"', f'datamodel = "[{W}.GetIssuedCommissionRoutes]"',
           f'datamodel = "[{W}.GetRelevantTradeMarkets]"', 'datacontext = "[RelevantTradeMarket.GetMarket]"',
           'datamodel = "[RelevantTradeMarket.GetHoldings]"', 'onclick = "[RelevantTradeMarket.ToggleExpanded]"',
           'datacontext = "[RelevantTradeMarketHolding.GetBarony]"', f'onclick = "[{W}.PlanNewTradeRoute]"',
           f'enabled = "[{W}.CanPlanNewTradeRoute]"', f'onclick = "[{W}.EditTradeRoute( TradeRouteItem.GetTradeRoute )]"',
           f'onclick = "[CreateCommandPopup( {DESTROY} )]"', f'datacontext = "[{W}.GetClientCharacterList]"',
           'datacontext = "[ClientCharacterList.AccessCharacterList]"', "GetActiveLawInGroupWithFlag('company_size')",
           'MerchantHasCharterFromScopePatron( Character, GetPlayer )', f'name = "{COMMISSION}"',
           "datacontext = \"[GetDecisionWithKey( 'invite_merchants_decision' )]\"",
           "datacontext = \"[GetDecisionWithKey( 'gdp_sponsor_merchant_company_decision' )]\"",
           f'onclick = "[{W}.OnDecisionClick( Decision.Self )]"',
           # 1.21.2: rutas automáticas y acciones que solo se ven si el jugador puede planificar rutas.
           f'onclick = "[PostCommand( {AUTO_COMMAND} )]"', f'visible = "[Or( Not( {PROFIT} ), {AUTO_ON} )]"',
           f'visible = "[{PLAN}]"', 'visible = "[TradeRoute.IsCommissionWithinPenaltyPeriod]"')
# Lo que la hoja repite de shared/trade_needs.gui (cabecera del mercado, no adaptada).
NEEDS_SOURCE = 'game/gui/shared/trade_needs.gui'
NEEDS_MARKERS = (f'datamodel = "[{NEEDS}]"', f'datacontext = "[{M}.GetTollLevelForCharacter( GetPlayer )]"',
                 f'visible = "[{M}.GetOwner.IsLocalPlayer]"', f'visible = "[Not( {NEED}.IsCategory )]"',
                 f'datacontext = "[{NEED}.GetTradeGoodType]"', f'datacontext = "[{NEED}.GetCategory]"')


def adapt_window(source: str, session: str) -> str:
    return main_tab_sheet.adapt_root(source, SHEET, ROOT, MARKERS, session)


def check_needs(source: str) -> None:
    for marker in NEEDS_MARKERS:
        if marker not in source:
            raise ValueError(f'Estructura nativa de la cabecera del mercado no reconocida: {marker}')


def build(game: Path, hud: str, session: str, bindings: dict[str, str]) -> tuple[str, dict[str, str]]:
    check_needs((game / NEEDS_SOURCE).read_text(encoding='utf-8-sig'))
    return main_tab_sheet.build(SHEET, SOURCE, adapt_window, game, hud, session, bindings)


def contract() -> dict[str, object]:
    return main_tab_sheet.contract(SPEC, SHEET, tab_source=f'{W}.IsShow…',
                                   shortcuts={'tabs': 'Ctrl+1, Ctrl+2 (solo mercader) y Ctrl+3 (nativos)',
                                              'open': 'Intro (ruta: acciones; mercado: ver o plegar posesiones; cliente: ficha F1)',
                                              'commission': 'Ctrl+Intro sobre un cliente: encargar una ruta comercial'})
