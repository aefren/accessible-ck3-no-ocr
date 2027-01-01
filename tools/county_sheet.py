"""Vista de condado (holding_view, window_county_view.gui) con el motor de hojas (0.5.2, AACCO1).

Fase 1, solo lectura (diseño del 16 de octubre de 2026): la hoja toma el foco cuando se abre la vista, por
cualquier vía (Intro sobre una posesión de F2, Ctrl+Mayús+1…0 dos veces, Alt+X dos veces, una pista). Seis
categorías con Re Pág/Av Pág: Resumen, Estadísticas, Modificadores, Baronías, Posesión seleccionada y Edificios.
Arriba/Abajo recorren los elementos; Izquierda y Derecha pasan a la baronía anterior o siguiente del condado
(el botón de pestaña nativo, GUICountyHolding.OnClick) y la hoja anuncia la nueva baronía; Intro sobre una
baronía de la lista la elige; Intro sobre un titular abre su ficha; Mayús+V lee el tooltip del juego.

Los edificios de otros personajes se leen igual: la vista es la misma y solo cambian las acciones del juego.
Pendiente de la fase 2 (acciones): construir, mejorar y cancelar edificios, construir una posesión, capital,
arrendamiento, buscar vasallo y arrasar. Hasta entonces esos controles siguen con sus teclas nativas.

Select_CString no cortocircuita y leer el nombre de un edificio inexistente puede cerrar el juego (la vista de
tipos de hombres de armas en 0.4.4): cada estado de una casilla tiene su propio productor (Rows.variants).
"""
from __future__ import annotations

from pathlib import Path

import campaign_sheets
import main_tab_sheet
from breakdown_parts import Breakdowns, TEXT as BREAKDOWN_TEXT
from gui_expr import ONE, PLAIN, INDEX, YES, any_of, balance, has_items, more, num, plus, tick, truncated_decimal, whole
from sheet_engine import Act, Category, NestedRows, Rows, Scalar, Sheet, Variant, sheet_options
from shortcut_diagnostics import get, join, set_value
from gui_text import t
import trade_sheet

SPEC = campaign_sheets.spec('county')
SOURCE = 'game/gui/window_county_view.gui'
ROOT = 'holding_view'
NOTICES = ('', 'open', 'category', 'native', 'nativekey')
W = 'HoldingView'
P = f'{W}.GetProvince'          # la baronía mostrada (cada baronía es una provincia)
C = f'{P}.GetCounty'
T = f'{W}.GetCountyTitle'
H = f'{W}.GetHolding'
HOLDER = f'{T}.GetHolder'
HOLDING_MODEL = f'{W}.GetCountyHoldings'
DISTRICTS_MODEL = f'{W}.GetDistricts'
HAS_HOLDING = f'{W}.HasHolding'
MODIFIER_DETAIL = 'ModifierItem.GetStaticModifier.GetDescWithEffects'
ZERO = "'(int32)0'"


def hundredths(value: str) -> str:
    """Dos decimales, como el formato nativo |2= de los impuestos («1,37»)."""
    h = f"FixedPointToInt(Multiply_CFixedPoint({value}, '(CFixedPoint)100'))"
    fraction = f"Modulo_int32(Abs_int32({h}), '(int32)100')"
    return join([f"Select_CString(LessThan_int32({h}, {ZERO}), '-', '')",
                 f"IntToString(Divide_int32(Abs_int32({h}), '(int32)100'))", t('decimal'),
                 f"Select_CString(LessThan_int32({fraction}, '(int32)10'), '0', '')", f'IntToString({fraction})'])


def after(prefix: str, value: str) -> str:
    """«, texto» solo con el valor no vacío."""
    return f"Select_CString(EqualTo_string({value}, ''), '', Concatenate('{prefix}', {value}))"


# --- Estadísticas del condado ---
# Los desgloses (ValueBreakdown) son la lista que el juego muestra al pasar el ratón: se despliegan con Intro sobre su dato.
BREAKDOWNS = f'{W}.AccessCountyBreakdowns'
CONTROL_CHANGE = f'{BREAKDOWNS}.AccessControl({C}.Self)'
# 0.9.0: CK3 1.21 cambia el desarrollo por la prosperidad.
PROSPERITY_CHANGE = f'{BREAKDOWNS}.AccessProsperityChange({C}.Self)'
OPINION = f'{BREAKDOWNS}.AccessOpinion({C}.Self)'
# 0.16.4: CK3 1.21 separa el valor actual, el valor base al que tiende y el cambio mensual. AccessOpinion es el desglose de la
# base, no de la opinión actual (GetCurrentOpinion): la hoja decía la base como si fuera la actual.
OPINION_NOW = f'{C}.GetCurrentOpinion'
OPINION_MONTH = f'{BREAKDOWNS}.AccessMonthlyOpinion({C}.Self)'
CONTROL_BASE = f'{BREAKDOWNS}.AccessBaseControl({C}.Self)'
PLAGUE = f'{W}.AccessPlagueResistanceBreakdown'
FERTILITY_CHANGE = f'{BREAKDOWNS}.AccessFertilityChange({C}.Self)'
# 1.13.1: el tamaño del asentamiento (province_size_cooltip) se despliega como los demás.
SIZE_CHANGE = f'{BREAKDOWNS}.AccessProvinceSizeChange({P}.Self)'
SIZE_BASE = f'{BREAKDOWNS}.AccessProvinceSizeBaseline({P}.Self)'
BD = Breakdowns('aac_co_ex_', ('control', 'prosperity', 'opinion', 'plague', 'fertility', 'size', 'loot'))
hint, expander, breakdown_rows = BD.hint, BD.act, BD.rows


# --- Cultura, rito y modificadores ---
# 0.16.4 (petición del jugador): van en el Resumen, tras el titular. Estaban al final de las estadísticas, detrás de la
# producción y las necesidades del mercado.
OWN_CULTURE = f'EqualTo_uint32({C}.GetCulture.GetID, GetPlayer.GetCulture.GetID)'
OWN_FAITH = f'EqualTo_uint32({C}.GetFaith.GetID, GetPlayer.GetFaith.GetID)'
PLAYER_CULTURE = 'GetPlayer.GetCulture'
CULTURE = f'{C}.GetCulture'
# CULTURE_ACCEPTANCE_TOOLTIP (con contexto: sus partes por separado) y, de culture_tooltip, la herencia y el idioma.
CULTURE_DETAIL = join(["'Aceptación cultural: '", whole(f'{CULTURE}.GetAcceptance({PLAYER_CULTURE})'), "'%. '",
                       f'{CULTURE}.GetYearlyAcceptanceChangeDesc({PLAYER_CULTURE})', "' '",
                       f'{CULTURE}.GetAcceptanceBaselineDesc({PLAYER_CULTURE})', "' '",
                       f'{CULTURE}.GetAcceptanceChangelog({PLAYER_CULTURE})',
                       "'. Herencia: '", f'{CULTURE}.GetHeritage.GetNameNoTooltip',
                       "'. Idioma: '", f'{CULTURE}.GetLanguage.GetNameNoTooltip'])
RITE = f'{C}.GetRite'
OWN_RITE = f'ObjectsEqual(GetPlayer.GetRite.Self, {RITE}.Self)'
# rite_tooltip: nombre, si es el principal de su fe y su descripción.
RITE_DETAIL = join([f'{RITE}.GetNameNoTooltip', "', rito de la fe '", f'{RITE}.GetFaith.GetAdjective',
                    f"Select_CString({RITE}.IsMain, '. Rito principal', '. Rito separado')", "'. '", f'{RITE}.GetDescription'])


def modifier_rows(key: str, model: str) -> Rows:
    """Modificadores con el tooltip de modifier_item_text, que dice cuánto les queda.

    La ventana elige el texto con HasTooltipDataByTag; cada dato solo existe con su etiqueta, así que cada uno tiene su
    productor y solo se crea con ella (lazy). Sin etiqueta queda la descripción del modificador, como antes de 0.16.4.
    """
    tag = lambda name: f"ModifierItem.HasTooltipDataByTag('{name}')"
    single, scaled, preview = tag('single_modifier'), tag('scaled_single_modifier'), tag('preview_list')
    conditions = [*exclusive([single, scaled, preview]), f'Not({any_of([single, scaled, preview])})']
    details = ['ModifierItem.GetSingleModifierTooltipData.GetDesc',
               join([MODIFIER_DETAIL, "'. '", 'ModifierItem.GetScaledSingleModifierTooltipData.GetExpirationDate']),
               'ModifierItem.GetPreviewList.GetScaledDesc', MODIFIER_DETAIL]
    return Rows(key, model, "''", lazy=True,
                variants=tuple(Variant(c, 'ModifierItem.GetName', d) for c, d in zip(conditions, details)))


def exclusive(conditions: list[str]) -> list[str]:
    """Cada condición con la negación de todas las anteriores: así solo una variante es visible."""
    return [f'And({c}, Not({any_of(conditions[:i])}))' if i else c for i, c in enumerate(conditions)]


CULTURE_AND_RITE = (
    Scalar('culture', join(["'Cultura: '", f'{CULTURE}.GetNameNoTooltip',
                            f"Select_CString({OWN_CULTURE}, '', Concatenate(', aceptación ', "
                            f"Concatenate({whole(f'{CULTURE}.GetAcceptance({PLAYER_CULTURE})')}, '%, no es de tu cultura')))"]),
           detail=CULTURE_DETAIL),
    # 0.16.4: dice también si es otro rito de tu misma fe, que puede bajar la opinión popular (Identidad comunal).
    Scalar('rite', join(["'Rito: '", f'{RITE}.GetNameNoTooltip',
                         f"Select_CString({OWN_FAITH}, Select_CString({OWN_RITE}, '', ', distinto del tuyo'), "
                         f"Concatenate(', no es de tu fe: ', {C}.GetFaith.GetNameNoTooltip))"]),
           detail=RITE_DETAIL),
    modifier_rows('modifiers_rows', f'{W}.GetCountyModifiers'),
)

# --- Resumen ---
RELATION = (f"Select_CString(ObjectsEqual({HOLDER}.Self, GetPlayer), 'tu condado', "
            f"Select_CString({HOLDER}.IsOtherLiegeOrAbove(GetPlayer), 'condado de tu reino', "
            f"Concatenate('condado en ', {HOLDER}.GetTopLiege.GetPrimaryTitle.GetNameNoTooltip)))")
HOLDER_RELATION = f'{HOLDER}.GetRelationToString(GetPlayer)'
HOLDER_NAME = f"Select_CString({HOLDER}.IsPlayer, 'Tú', {HOLDER}.GetUINameNoTooltip)"
UNLESS_PLAYER = f"Select_CString({HOLDER}.IsPlayer, '', {after(', ', HOLDER_RELATION)})"
FERTILE = f'{C}.UsesCountyFertility'
STEPPE = f"{C}.IsInSituation('the_great_steppe')"
# Tooltip nativo del condado ocupado (COUNTY_OCCUPIER_TOOLTIP, con contexto: no puede pasar por Localize).
OCCUPIED_DETAIL = join(["'Ocupado por '", f'{C}.GetCountyOccupant.GetUINameNoTooltip',
                        "'. Durante la ocupación no se pueden reclutar ni reforzar levas, no se pueden recaudar impuestos, "
                        "y el desarrollo y el control no aumentan.'"])
HERDER = f'{T}.CreateHerderForTitle( GetPlayer )'
HERDER_SHOWN = (f'And(And(ObjectsEqual({T}.GetHolder, GetPlayer), Not({T}.IsLeasedOut)), Not({P}.IsRealmCapital))')
MOVE_VALID = f'GetPlayer.GetDomicile.CanMoveTo( {P}.Self )'
MOVE_REASON = f'GetPlayer.GetDomicile.GetMoveToTooltip( {P}.Self )'
MOVE_DETAIL = f'GetPlayer.GetDomicile.GetType.GetMoveTooltip( GetPlayer.Self )'
# 0.6.7: Intro abre la vista del título de iure (el clic del escudo nativo, DefaultOnCoatOfArmsClick); la hoja del título la lee.
JURE_OPEN = Act('DefaultOnCoatOfArmsClick(Title.GetID)', reread=False)
JURE = Rows('jure', f'{W}.GetDeJureLieges', "''", variants=(
    Variant('Title.HasHolder', join(["'De iure: '", 'Title.GetNameNoTooltip', "'. Intro: abrir el título'"]),
            join(["'Titular: '", 'Title.GetHolder.GetUINameNoTooltip']), JURE_OPEN),
    Variant('Not(Title.HasHolder)', join(["'De iure: '", 'Title.GetNameNoTooltip', "', sin titular. Intro: abrir el título'"]),
            action=JURE_OPEN)))
SUMMARY = (
    Scalar('county', join([f'{T}.GetNameNoTooltip', "', '", RELATION])),
    Scalar('holder', join(["'Titular: '", HOLDER_NAME, UNLESS_PLAYER]), f'{HOLDER}.IsValid',
           f'{HOLDER}.GetRelationToStringExtended(GetPlayer)', person=HOLDER),
    *CULTURE_AND_RITE,
    JURE,
    Scalar('siege', "'Asedio en curso en la baronía. H: ir al asedio'", f'{P}.HasActiveSiege',
           f'{P}.GetSiege.GetSiegeDescription'),
    Scalar('raid', "'Incursión en curso en la baronía. H: ir a la incursión'", f'{P}.HasActiveRaid',
           join(["'Asalto en curso. Final estimado: '", f'{P}.GetRaid.GetEta.GetString', "'. Botín resultante: '",
                 whole(f'{P}.GetRaid.GetProvince.GetLoot')])),
    Scalar('occupied', join(["'Ocupado por '", f'{C}.GetCountyOccupant.GetUINameNoTooltip']), f'{C}.IsFullyOccupied',
           OCCUPIED_DETAIL),
    Scalar('fertility', join(["'Fertilidad: '", truncated_decimal(f'{C}.GetCountyFertility'), hint('fertility')]), FERTILE,
           join(["'Equilibrio de fertilidad: '", f'{C}.CalcProjectedFertilityEquilibrium']), action=expander('fertility')),
    breakdown_rows('fertility', FERTILITY_CHANGE, FERTILE),
    Scalar('herd', join(["'Rebaño mensual: '", balance(f'{C}.GetHerdFromCounty')]), FERTILE,
           f'{C}.GetHerdFromCountyTooltip'),
    Scalar('steppe', join(["'Estación de la estepa: '", f"{C}.GetCurrentPhaseTypeInSituation('the_great_steppe').GetName"]),
           f'And({FERTILE}, {STEPPE})'),
    # 0.6.6: los botones de la cabecera de la ventana (Cerrar es Escape y no se lee). Ninguno actúa sin anunciarse.
    Scalar('goto', "'Ir a la capital del condado en el mapa. Intro: centrar el mapa'", detail="'Ir a la provincia.'",
           action=Act(f'{W}.PanToCountyCapital', reread=False, said="'Mapa centrado en la capital del condado'")),
    Scalar('back', "'Volver a la vista anterior. Intro: volver'", 'HasViewHistory', 'GetViewHistoryTooltip',
           action=Act('OpenFromViewHistory', reread=False)),
    Scalar('next', join(["'Ir a la siguiente posesión'", f"Select_CString({W}.CanGoToNextCounty, '. Intro: ir', "
                         "'. No disponible: no hay otra posesión')"]),
           detail="'Ir a la siguiente posesión.'",
           action=Act(f'{W}.GoToNextCounty', enabled=f'{W}.CanGoToNextCounty', reason="'No hay otra posesión a la que ir'",
                      reread=False)),
    Scalar('customize', "'Personalizar el título. Intro: abrir la personalización'", f'{T}.CanPlayerCustomizeTitle',
           "'Personalizar título.'", action=Act(f'OpenTitleCustomizationWindow({T})', reread=False)),
    # Botón «abandonar tierras» (crear un pastor para el título): el juego pide confirmación; Ctrl+Intro la abre.
    Scalar('herder', join(["'Abandonar las tierras del condado'", f"Select_CString(IsValidCommand({HERDER}), "
                           f"'. Ctrl+Intro: abrir la confirmación', Concatenate('. No disponible: ', GetCommandDesc({HERDER})))"]),
           HERDER_SHOWN, f'GetCommandDesc({HERDER})',
           ctrl=(Act(f'CreateCommandPopup( {HERDER} )', enabled=f'IsValidCommand({HERDER})', reason=f'GetCommandDesc({HERDER})',
                     reread=False),), lazy=True),
    # Aventureros sin tierras: mover el domicilio a la baronía mostrada (planificador de mudanza).
    Scalar('domicile', join(["'Mover tu domicilio a '", f'{P}.GetTitle.GetNameNoTierNoTooltip',
                             f"Select_CString({MOVE_VALID}, '. Intro: abrir el planificador', Concatenate('. No disponible: ', "
                             f'{MOVE_REASON}))']),
           'IsLandlessAdventurer( GetPlayer )', MOVE_DETAIL,
           action=Act(f"OpenGameViewData( 'move_domicile_planner', {P}.Self )", enabled=MOVE_VALID, reason=MOVE_REASON,
                      reread=False), lazy=True),
)

CONTROL_SHOWN = (f"Or(LessThan_CFixedPoint({C}.GetControl, '(CFixedPoint)100'), "
                 f"LessThan_CFixedPoint({CONTROL_CHANGE}.GetFixedPointValue, '(CFixedPoint)0'))")
PRODUCTION_ITEMS = f'{W}.GetProductionItems'
POTENTIAL_GOODS = f'{C}.GetPotentialTradeGoodTypes'
# 0.16.4: production_row lleva el desglose de cada bien (qué distritos y efectos lo producen). Intro despliega el del bien
# enfocado; GOOD_OPEN guarda su nombre, así que solo hay uno abierto.
GOOD_OPEN = 'aac_co_ex_good'
GOOD_NAME = 'GUIProductionItem.GetTradeGoodType.GetNameNoTooltip'
GOOD_SOURCES = 'GUIProductionItem.GetProductionBreakdown.GetSubValues'
GOOD_IS_OPEN = f'EqualTo_string({get(GOOD_OPEN)}, {GOOD_NAME})'
PRODUCTION = (
    NestedRows('production_rows', PRODUCTION_ITEMS,
               join(["'Producción: '", 'GUIProductionItem.GetTradeGoodType.GetName', "' '",
                     'GUIProductionItem.GetProductionBreakdown.GetValue',
                     f"Select_CString({has_items(GOOD_SOURCES)}, Select_CString({GOOD_IS_OPEN}, '. Intro: plegar el desglose', "
                     f"'. Intro: desplegar el desglose'), '')"]),
               GOOD_SOURCES, BREAKDOWN_TEXT, expanded=GOOD_IS_OPEN, numbered=False,
               toggle=f"GetVariableSystem.Set('{GOOD_OPEN}', Select_CString({GOOD_IS_OPEN}, '', {GOOD_NAME}))",
               toggled_text=f"Select_CString({GOOD_IS_OPEN}, 'Desglose desplegado', 'Desglose plegado')"),
    Rows('potential_goods', POTENTIAL_GOODS, join(["'Producción posible: '", 'TradeGoodType.GetName'])),
)
# Necesidades sin cubrir de tus posesiones en el mercado del condado (COUNTY_MARKET_NEEDS_TOOLTIP_HEADER y su lista
# HoldingView.GetMarketNeeds); las que no caben salen en HOLDING_VIEW_MARKET_NEEDS_HIDDEN («…y N más»). Cada necesidad se
# lee como en Comercio (F5): el bien o la categoría y lo que falta; Mayús+V, tus posesiones que la necesitan.
NEEDS_MARKET = f'{P}.GetCountyCapitalProvince.GetTradeMarket'
MARKET_NEEDS_MODEL = f'{W}.GetMarketNeeds'
HIDDEN_NEEDS_MODEL = f'{W}.GetHiddenMarketNeeds'
MARKET_NEEDS = (
    Scalar('market_needs', join(["'Necesidades sin cubrir de tus posesiones en '", 'TradeMarket.GetNameNoTooltip', "': '",
                                 num(f'GetDataModelSize({MARKET_NEEDS_MODEL})')]),
           has_items(MARKET_NEEDS_MODEL), lazy=True, context=NEEDS_MARKET),
    Rows('market_need_rows', MARKET_NEEDS_MODEL, "''", variants=trade_sheet.NEED_VARIANTS, lazy=True),
    Scalar('hidden_needs', join(["'Y '", num(f'GetDataModelSize({HIDDEN_NEEDS_MODEL})'), "' más:'"]),
           has_items(HIDDEN_NEEDS_MODEL)),
    Rows('hidden_need_rows', HIDDEN_NEEDS_MODEL, "''", variants=trade_sheet.NEED_VARIANTS, lazy=True),
)
STATS = (
    # 0.9.0: en CK3 1.21 la vista pone opinión popular, control y prosperidad, en ese orden.
    # 0.16.4: county_opinion_cooltip y county_control_cooltip: valor actual con los efectos de su nivel (Mayús+V), valor base
    # con su desglose y cambio mensual con el suyo (Intro).
    Scalar('opinion', join(["'Opinión popular: '", num(OPINION_NOW),
                            f"Select_CString(EqualTo_int32({OPINION}.GetIntegerValue, {OPINION_NOW}), '', "
                            f"Concatenate(', tiende a ', {num(f'{OPINION}.GetIntegerValue')}))", hint('opinion')]),
           detail=join(["'Opinión popular del condado hacia ti: '", f'GetPopularOpinionLevelNameNoTooltip({C}.GetOpinionLevel)',
                        "', '", num(OPINION_NOW), "'. '",
                        f'GetPopularOpinionModifierByLevel({C}.GetOpinionLevel).GetDescWithBulletPointEffects']),
           action=expander('opinion')),
    Scalar('opinion_base', join(["'Opinión base, a la que tiende: '", f'GetPopularOpinionLevelNameNoTooltip({C}.GetBaseOpinionLevel)',
                                 "', '", num(f'{OPINION}.GetIntegerValue')]), BD.open('opinion')),
    breakdown_rows('opinion', OPINION),
    Scalar('opinion_month', join(["'Cambio mensual: '", f'{OPINION_MONTH}.GetValue']), BD.open('opinion')),
    breakdown_rows('opinion', OPINION_MONTH, name='opinion_month'),
    Scalar('control', join(["'Control: '", f'{C}.GetControlLevel',
                            f"Select_CString({CONTROL_SHOWN}, Concatenate(' (', Concatenate({CONTROL_CHANGE}.GetValue, ' al mes)')), '')",
                            hint('control')]),
           detail=join(["'Control del condado: '", f'GetCountyControlLevelNameNoTooltip({C}.GetCountyControlLevel)', "', '",
                        f'{C}.GetControlLevelOutOfMax', "'. '",
                        f'GetCountyControlModifierByLevel({C}.GetCountyControlLevel).GetDescWithBulletPointEffects']),
           action=expander('control')),
    Scalar('control_base', join(["'Control base, al que tiende: '",
                                 f'GetCountyControlLevelNameNoTooltip({C}.GetCountyControlBaselineLevel)', "', '",
                                 num(f'{CONTROL_BASE}.GetIntegerValue')]), BD.open('control')),
    breakdown_rows('control', CONTROL_BASE, name='control_base'),
    Scalar('control_month', join(["'Cambio mensual: '", f'{CONTROL_CHANGE}.GetValue']), BD.open('control')),
    breakdown_rows('control', CONTROL_CHANGE),
    # county_prosperity_tooltip_container: valor, motivo si el gobierno la ignora y progreso.
    Scalar('prosperity', join(["'Prosperidad: '", num(f'{C}.GetProsperityLevel'), "'. '",
                               f'{C}.GetProsperityProgressOutOfMax', hint('prosperity')]),
           detail=join(["'Prosperidad actual: '", num(f'{C}.GetProsperityLevel'), "'/100. '",
                        f"Select_CString({C}.GetCount.GetGovernment.IsAffectedByProsperity, '', "
                        f"Concatenate(Concatenate('Se ignora la prosperidad (salvo sus efectos sobre el límite de suministros y "
                        f"la prosperidad del mercado) porque el propietario del condado tiene un gobierno ', "
                        f"{C}.GetCount.GetGovernment.GetName), '. '))",
                        f'{C}.GetProsperityProgressOutOfMax', "'. '", f'{C}.GetCountyProsperityEffectsDesc']),
           action=expander('prosperity')),
    breakdown_rows('prosperity', PROSPERITY_CHANGE),
    # 1.13.1: producción y necesidades del mercado, tras la prosperidad como en la ventana (widget_top_county_info_vertical_
    # no_indicator con county_production_tooltip y county_market_needs_tooltip). Cada bien producido con su desglose
    # (production_row) y los bienes que el condado podría producir (potential_trade_goods).
    *PRODUCTION,
    *MARKET_NEEDS,
    # Intro abre la ventana de facciones (F7, que tiene su hoja); la vista se cierra para que esa hoja tome el foco.
    Scalar('faction', join(["'El condado apoya a la facción '", f'{W}.GetFaction.GetName', "'. Intro: ir a las facciones'"]),
           f'{W}.IsInFaction', join(["'¡En facción '", f'{W}.GetAllFactionNames', "' en mi contra!'"]),
           action=Act(f'{W}.OnGotoFaction', reread=False, then=(f'{W}.Close',))),
)

# --- Baronías ---
BARONY = 'GUICountyHolding.GetHolding'
BARONY_NAME = f'{BARONY}.GetProvince.GetTitle.GetNameNoTierNoTooltip'
SELECT = Act('GUICountyHolding.OnClick', then=("PdxGuiTriggerAllAnimations('holding_view_refresh')",))
SELECTED = "Select_CString(GUICountyHolding.IsSelected, ', seleccionada', '')"
# HOLDING_CLICK_TOOLTIP y holding_tooltip: tipo, título, titular (o «sin posesión»), arrendatario, terreno y suministros.
BARONY_DETAIL = join([
    "'Tipo de posesión: '", f'{BARONY}.GetType.GetConceptName', "'. Título: '", f'{BARONY}.GetProvince.GetTitle.GetName',
    "'. Titular: '", f'{BARONY}.GetProvince.GetTitle.GetHolder.GetUINameNoTooltip',
    f"Select_CString({BARONY}.GetProvince.GetTitle.IsLeasedOut, Concatenate('. Arrendatario: ', "
    f"{BARONY}.GetProvince.GetTitle.GetLessee.GetUINameNoTooltip), '')",
    "'. '", f'{BARONY}.GetTooltip', "'. Terreno: '", f'{BARONY}.GetProvince.GetTerrain.GetNameNoTooltip',
    "'. Límite de suministros: '", num(f'{BARONY}.GetProvince.GetSupplyLimitFor(GetPlayer)'), "'. '",
    f'{BARONY}.GetProvince.GetSupplyLimitDescFor(GetPlayer)', "' Haz clic para seleccionar.'"])
BARONY_EMPTY_DETAIL = join(["'Sin posesión. Controlada por: '",
                            f'{BARONY}.GetProvince.GetTitle.GetDeJureLiege.GetHolder.GetUINameNoTooltip',
                            "'. Terreno: '", f'{BARONY}.GetProvince.GetTerrain.GetNameNoTooltip'])
# 0.6.6: la lista dice el terreno de cada baronía (pedido del jugador del 23 de octubre de 2026): tampoco lo daba sin Mayús+V.
BARONY_TERRAIN = join(["', terreno '", f'{BARONY}.GetProvince.GetTerrain.GetNameNoTooltip'])
BARONY_TEXT = join([BARONY_NAME, "', '", f'{BARONY}.GetType.GetName', BARONY_TERRAIN,
                    f"Select_CString({BARONY}.GetProvince.GetTitle.IsCountyCapital, ', capital del condado', '')",
                    f"Select_CString({BARONY}.CanConstructAnyDistrict(GetPlayer), ', se puede construir un edificio', '')",
                    SELECTED])
BARONIES = (Rows('barony_rows', HOLDING_MODEL, "''", variants=(
    Variant(f'Not({BARONY}.IsEmpty)', BARONY_TEXT, BARONY_DETAIL, SELECT),
    Variant(f'{BARONY}.IsEmpty', join([BARONY_NAME, "', sin posesión'", BARONY_TERRAIN, SELECTED]), BARONY_EMPTY_DETAIL,
            SELECT))),)

# --- Posesión seleccionada ---
HAS_HOLDER = f'{W}.GetTitle.HasHolder'
LESSEE = f'{W}.GetTitle.GetLesseeOrHolder'
BARTER = f'{H}.GetHolder.HasBarterGoods'
NO_LEVIES = f"{H}.GetType.HasParameter('no_levies')"
REALM_CAPITAL = f'{P}.IsRealmCapital'
# 0.19.2 (sesión 9e8092ff): IsRealmCapital es la capital del titular, sea quien sea; «tu reino» solo si es el jugador.
REALM_CAPITAL_NAME = (f"Select_CString(ObjectsEqual({W}.GetTitle.GetHolder, GetPlayer), ', capital de tu reino', "
                      "', capital del señorío')")
COUNTY_CAPITAL = f'{P}.GetTitle.IsCountyCapital'
HOLY = f'{P}.GetFaithsWithHolySiteInHoldingDesc'
LEASE = "'revoke_leased_title_interaction'"
LEASE_TITLE = f'{W}.GetTitle'
LEASE_TOOLTIP = f'{LEASE_TITLE}.GetLessee.GetPlayerInteractionWithTargetTitleTooltip({LEASE}, {LEASE_TITLE}.Self)'
LEASE_VALID = f'{LEASE_TITLE}.GetLessee.IsPlayerInteractionWithTargetTitleValid({LEASE}, {LEASE_TITLE}.Self)'
LEASE_SHOWN = (f'And({LEASE_TITLE}.IsLeasedOut, And(Or({LEASE_TITLE}.GetHolder.IsLocalPlayer, '
               f'{LEASE_TITLE}.GetHolder.IsOtherLiegeOrAbove(GetPlayer)), '
               f'{LEASE_TITLE}.GetLessee.IsPlayerInteractionShownAndCanPickTitle({LEASE}, {LEASE_TITLE}.Self)))')
RAZE = f'{P}.RazeHolding( GetPlayer )'
RAZE_SHOWN = f'And(And(ObjectsEqual({LEASE_TITLE}.GetHolder, GetPlayer), Not({LEASE_TITLE}.IsLeasedOut)), CanRazeHoldings(GetPlayer))'


STATUS_KINDS = (
    # 0.9.0: en CK3 1.21 la lista de estados de la posesión solo tiene la epidemia y la leyenda; invierno, terreno y
    # acantonamiento pasan a ser datos propios de la ventana (PROVINCE_TERRAIN más abajo) y los modificadores temporales
    # salen de ella.
    ('HoldingStatus.IsEpidemic', join(["'Epidemia: '", 'HoldingStatus.GetEpidemic.GetName']),
     join(['HoldingStatus.GetEpidemic.GetName', "'. Probabilidad de contraerla en '",
           f'{P}.GetTitle.GetNameNoTierNoTooltip'])),
    ('HoldingStatus.IsLegend', join(["'Leyenda: '", 'HoldingStatus.GetLegend.GetName']),
     'HoldingStatus.GetLegend.GetName'),
)
# 1.13.1: Intro sobre el nombre de la posesión hace el clic de su escudo (coa_title_medium, DefaultOnCoatOfArmsClick con
# HoldingView.GetTitle). En las capitales probadas, el escudo abrió la vista del título del condado (0.4.4, Salisbury →
# Earldom de Wiltshire; prueba del jugador de 1.13.1: Dún Pádraig → Earldom de Ulster), que lee title_sheet; la fila lo
# dice. Sin comprobar en una baronía que no sea la capital.
# Antes callaba (fallo conocido de 0.9.0).
BARONY_OPEN = Act('DefaultOnCoatOfArmsClick(Title.GetID)', reread=False)
# Camino más alto de la baronía (hbox_holding_road_indicator y road_tooltip), con la condición nativa completa: el juego
# muestra el camino con nivel o mientras mejora o se deteriora.
ROAD = f'{P}.GetHighestTierRoad'
ROAD_SHOWN = (f"And({ROAD}.IsValid, Or(GreaterThan_int32({ROAD}.GetTier, '(int32)0'), "
              f"Or({ROAD}.IsImproving, {ROAD}.IsDeteriorating)))")
ROAD_TEXT = join(["'Camino: '", 'Road.GetNameNoTooltip', "', nivel '", num('Road.GetTier'), "' de '", num('Road.GetMaxTier'),
                  "Select_CString(Road.IsImproving, ', mejorando', Select_CString(Road.IsDeteriorating, ', deteriorándose', ''))"])
ROAD_DETAIL = join(['Road.GetTierEffectsDescription(Road.GetTier)', "' '", 'Road.GetTierRulesDescription(Road.GetTier)',
                    "'. Rutas comerciales activas: '", num('Road.GetTradeRouteCount'),
                    "Select_CString(Road.IsImproving, Concatenate('. Mejorará en ', Road.GetTimeUntilTierChange), "
                    "Select_CString(Road.IsDeteriorating, Concatenate('. Se deteriorará en ', Road.GetTimeUntilTierChange), ''))",
                    "'. '", f'{P}.GetOtherRoadsDescription'])
# Tamaño del asentamiento (province_size_cooltip: PROVINCE_SIZE_CURRENT_LEVEL, sus efectos y la tendencia mensual).
SIZE_LEVEL = f'{P}.GetProvinceSizeLevel'
SIZE_TEXT = join(["'Tamaño del asentamiento: '", f'GetProvinceSizeLevelNameNoTooltip({SIZE_LEVEL})', "', nivel '",
                  num(SIZE_LEVEL), "' de '", num(f'{P}.GetProvinceSizeLevelMax'), "'. Tendencia mensual: '",
                  f'{SIZE_CHANGE}.GetValue', hint('size')])
# Progreso y base, como el tooltip del modo de mapa del tamaño (SETTLEMENT_SIZE_MAPMODE_SETTLED): «Progreso: X/Y. Base: Z».
SIZE_DETAIL = join([f'GetProvinceSizeModifierByLevel({SIZE_LEVEL}).GetDescWithBulletPointEffects',
                    "'. Progreso del tamaño: '", whole(f'{P}.GetProvinceSizeValue'), "' de '",
                    whole(f'{P}.GetNextSizeLevelValue'), "'. Tamaño base: '", whole(f'{P}.GetProvinceSizeBaseline'),
                    # 0.16.4: HOLDING_VIEW_FOOD_SUPPLY_VALUE.
                    "'. Suministro de alimentos: '", num(f'{H}.GetFoodSupply'), "' de '", num(f'{H}.GetFoodRequirement')])
# Botón del mercado de la posesión (county_trade_market_button): prioridad de la baronía en su mercado
# (HOLDING_MARKET_BUTTON_TT y HOLDING_MARKET_PRIORITY_EXPLAINED); Intro abre la ventana del mercado como el clic nativo, y la
# lee trade_market_sheet encima de la vista.
MARKET_SHOWN = f'And({W}.GetTitle.HasHolder, {P}.GetTitle.GetTradeMarket.IsValid)'
MARKET_TEXT = join(["'Mercado: '", 'TradeMarket.GetNameNoTooltip', "'. Prioridad '",
                    num('TradeMarket.GetFulfillmentPriorityForBarony(Title.Self)'), "'. Intro: ver el mercado'"])
MARKET_DETAIL = join(['Title.GetNameNoTierNoTooltip', "' es la posesión número '",
                      num('TradeMarket.GetFulfillmentPriorityForBarony(Title.Self)'), "' en cubrir sus necesidades en '",
                      'TradeMarket.GetNameNoTooltip', "'. '", 'Title.GetDeJureLiege.GetNameNoTooltip', "' es el condado número '",
                      num('TradeMarket.GetFulfillmentPriorityForCounty(Title.GetDeJureLiege.Self)'),
                      "' en ser atendido y, dentro de él, '", 'Title.GetNameNoTierNoTooltip', "' es la posesión número '",
                      num('TradeMarket.GetFulfillmentPriorityInCounty(Title.Self)'), "'.'"])
MARKET_OPEN = Act("OpenGameViewData('trade_market_window', TradeMarket.Self)", reread=False)
# 0.9.0 (CK3 1.21): invierno, terreno y regimiento acantonado, en el orden de la ventana (county_holding_status_winter,
# _terrain y _maa; tooltips PROVINCE_VIEW_TOOLTIP_WINTER, HOLDING_TERRAIN_TOTAL_TOOLTIP y VIEW_MAA_ORIGIN_TT). Los caminos
# (Road), nuevos en 1.21, aún no se leen.
WINTER = (f"Select_CString({P}.HasWinterLevel('(int32)1'), Localize('TERRAIN_MILD_WINTER'), "
          f"Select_CString({P}.HasWinterLevel('(int32)2'), Localize('TERRAIN_NORMAL_WINTER'), Localize('TERRAIN_HARSH_WINTER')))")
STATIONED = f'{P}.GetMaaOriginHere'
PROVINCE_TERRAIN = (
    Scalar('winter', WINTER, f'{P}.HasWinter',
           join(["'Severidad invernal: '", f'{P}.GetWinterSeverityName', "'. '", f'{P}.GetWinterEffectsDesc'])),
    Scalar('terrain', join(["'Terreno: '", f'{P}.GetTerrain.GetNameNoTooltip']), YES,
           join([f'{P}.GetTerrain.GetNameNoTooltip', "'. '", f'{P}.GetTerrainTooltipFor(GetPlayer)'])),
    Scalar('road', ROAD_TEXT, ROAD_SHOWN, ROAD_DETAIL, lazy=True, context=ROAD),
    Scalar('stationed', join(["'Hombres de armas acantonados aquí: '", f'{STATIONED}.GetName']),
           f'And({W}.GetHolder.IsLocalPlayer, {STATIONED}.IsValid)',
           join(["'Regimiento acantonado: '", f'{STATIONED}.GetName', "'. Se ve en el Ejército (F3).'"]), lazy=True),
)
# 0.9.0: GetHoldingStatuses conserva en 1.21 los estados que la ventana ya no muestra (terreno, invierno…); la ventana
# solo enseña la epidemia y la leyenda, que son los últimos del modelo (holding_rare_statuses). Leer el modelo entero
# dejaba elementos mudos tras el terreno (prueba del jugador del 5 de diciembre de 2026).
RARE_COUNT = f'Add_int32(GetDataModelSize({P}.GetEpidemics), GetDataModelSize({P}.GetLegends))'
RARE_STATUSES = (f'DataModelSkipFirst({W}.GetHoldingStatuses, '
                 f'Subtract_int32(GetDataModelSize({W}.GetHoldingStatuses), {RARE_COUNT}))')
STATUS_ROWS = Rows('status_rows', RARE_STATUSES, "''",
              variants=tuple(Variant(c, text, detail or "''") for c, (_, text, detail)
                             in zip(exclusive([k for k, _, _ in STATUS_KINDS]), STATUS_KINDS)))


# Buscar vasallo (FIND_VASSAL_BUTTON_TOOLTIP): conceder el título a un vasallo, invitado o cortesano.
FIND_SHOWN = (f'And(And(ObjectsEqual({W}.GetTitle.GetHolder, GetPlayer), {W}.GetTitle.CanUseFindVassal(GetPlayer)), '
              f'Not({W}.GetTitle.IsLeasedOut))')
HOLDING = (
    Scalar('barony', join([f'{P}.GetTitle.GetNameNoTierNoTooltip', "', '", f'{W}.GetHoldingDesc',
                           f"Select_CString({REALM_CAPITAL}, {REALM_CAPITAL_NAME}, "
                           f"Select_CString({COUNTY_CAPITAL}, ', capital del condado', ''))", "'. Intro: abrir el título del condado'"]),
           HAS_HOLDER,
           f"Select_CString({REALM_CAPITAL}, Localize('game_concept_realm_capital_desc'), "
           f"Select_CString({COUNTY_CAPITAL}, Localize('game_concept_county_capital_desc'), ''))",
           action=BARONY_OPEN, context=f'{W}.GetTitle'),
    Scalar('barony_free', join([f'{P}.GetTitle.GetNameNoTierNoTooltip', "', sin titular. Intro: abrir el título del condado'"]),
           f'Not({HAS_HOLDER})', action=BARONY_OPEN, context=f'{W}.GetTitle'),
    # 0.6.6: terreno, invierno y demás estados de la posesión justo tras su nombre (antes eran lo último de la categoría).
    *PROVINCE_TERRAIN,
    STATUS_ROWS,
    # 0.9.0: los modificadores temporales de la posesión salen de la lista de estados (holding_modifiers).
    modifier_rows('holding_modifier_rows', f'{W}.GetHoldingModifiers'),
    Scalar('occupation', f'{W}.GetOccupiedInfo', f'{P}.IsOccupied'),
    # Alt+Q (tecla nativa) fija o quita la posesión de la barra lateral (PROVINCE_PIN_TT).
    # Alt+Q (tecla nativa) hace lo mismo sin avisar; Ctrl+Intro lo anuncia (PROVINCE_PIN_TT).
    Scalar('pinned', f"Select_CString({P}.IsPinned, 'Fijada en la barra lateral. Ctrl+Intro: quitar', "
                     f"'No fijada en la barra lateral. Ctrl+Intro: fijar')", HAS_HOLDING,
           "'Sigue la pista a esta posesión fijándola a la barra lateral a la derecha de la pantalla.'",
           ctrl=(Act('Province.ToggleProvincePinned', reread=False, said="Select_CString(Province.IsPinned, "
                     "'Quitada de la barra lateral', 'Fijada en la barra lateral')"),), context=P),
    Scalar('set_county_capital', "'Se puede trasladar aquí la capital del condado. Ctrl+Intro: trasladarla'",
           f'{W}.CanSetCountyCapital',
           join(["'Trasladar la capital del condado aquí. Convertir '", f'{P}.GetTitle.GetNameNoTierNoTooltip',
                 "' en la nueva capital.'"]),
           ctrl=(Act(f'{W}.SetCountyCapital', reread=False, said="'Capital del condado trasladada'"),)),
    Scalar('set_realm_capital', join(["'Se puede trasladar aquí la capital del señorío'",
                                      f"Select_CString({W}.CanSetRealmCapital, '. Ctrl+Intro: trasladarla', "
                                      f"Concatenate('. No disponible: ', {W}.GetSetRealmCapitalTooltip))"]),
           f'{W}.PotentialSetRealmCapital', f'{W}.GetSetRealmCapitalTooltip',
           ctrl=(Act(f'{W}.SetRealmCapital', enabled=f'{W}.CanSetRealmCapital', reason=f'{W}.GetSetRealmCapitalTooltip',
                     reread=False, said="'Capital del señorío trasladada'"),)),
    # Arrendamiento (revoke_leased_title_interaction): la interacción la lee la hoja de interacciones.
    Scalar('revoke', join(["'Arrendada a '", 'Character.GetUINameNoTooltip',
                           f"Select_CString(Character.IsPlayerInteractionWithTargetTitleValid({LEASE}, Title.Self), "
                           f"'. Ctrl+Intro: revocar el arriendo', Concatenate('. No disponible: ', "
                           f"Character.GetPlayerInteractionWithTargetTitleTooltip({LEASE}, Title.Self)))"]),
           LEASE_SHOWN, f'Character.GetPlayerInteractionWithTargetTitleTooltip({LEASE}, Title.Self)',
           ctrl=(Act(f'Character.OpenPlayerInteractionWithTargetTitle({LEASE}, Title.Self)',
                     enabled=f'Character.IsPlayerInteractionWithTargetTitleValid({LEASE}, Title.Self)',
                     reason=f'Character.GetPlayerInteractionWithTargetTitleTooltip({LEASE}, Title.Self)', reread=False),),
           context=(LEASE_TITLE, 'Title.GetLessee'), lazy=True),
    # Arrasar la posesión (F nativa, sin aviso): confirmación del juego (CreateCommandPopup) que lee la hoja de confirmaciones.
    Scalar('raze', join(["'Arrasar la posesión'", f"Select_CString(IsValidCommand({RAZE}), '. Ctrl+Intro: arrasar', "
                         f"Concatenate('. No disponible: ', GetCommandDesc({RAZE})))"]),
           RAZE_SHOWN, f'GetCommandDesc({RAZE})',
           ctrl=(Act(f'CreateCommandPopup( {RAZE} )', enabled=f'IsValidCommand({RAZE})', reason=f'GetCommandDesc({RAZE})',
                     reread=False),)),
    Scalar('holy', join(["'Lugar sagrado: '", HOLY]), f'Not(StringIsEmpty({HOLY}))'),
    Scalar('find_vassal', "'Buscar un vasallo para este título. Intro: abrir la lista'", FIND_SHOWN,
           "'Puedes conceder títulos a uno de tus vasallos, de tus invitados o a cualquier cortesano de tu reino.'",
           action=Act(f'{W}.ToggleFindVassalListWindow', reread=False)),
    Scalar('lord', join([f"Select_CString({W}.GetTitle.IsLeasedOut, 'Arrendatario: ', 'Titular: ')", f"Select_CString({LESSEE}.IsPlayer, 'Tú', {LESSEE}.GetUINameNoTooltip)",
                         f"Select_CString({W}.GetTitle.IsUnderTheocraticLease, ', propiedad de la Iglesia', '')"]),
           HAS_HOLDER, join([f'{LESSEE}.GetRelationToStringExtended(GetPlayer)',
                             f"Select_CString({W}.GetTitle.IsLeasedOut, Concatenate('. Arrendatario: ', "
                             f"Concatenate({LESSEE}.GetUINameNoTooltip, Concatenate('. Titular: ', "
                             f"{W}.GetTitle.GetHolder.GetUINameNoTooltip))), '')"]), person=LESSEE),
    # 1.13.1: el tamaño y el mercado, en la fila de la columna de la posesión que va antes del impuesto.
    Scalar('size', SIZE_TEXT, HAS_HOLDING, SIZE_DETAIL, action=expander('size'), lazy=True),
    breakdown_rows('size', SIZE_CHANGE, HAS_HOLDING),
    Scalar('size_base', join(["'Tamaño base, al que tiende: '", num(f'{SIZE_BASE}.GetIntegerValue')]),
           f"And({HAS_HOLDING}, {BD.open('size')})"),
    breakdown_rows('size', SIZE_BASE, HAS_HOLDING, name='size_base'),
    Scalar('market', MARKET_TEXT, MARKET_SHOWN, MARKET_DETAIL, action=MARKET_OPEN, lazy=True,
           context=(f'{P}.GetTradeMarket', f'{P}.GetTitle')),
    # 0.9.0: CK3 1.21 cambió el tooltip del impuesto por un desglose sin texto propio.
    Scalar('tax', join(["'Impuesto: '", hundredths(f'{H}.GetIncome')]), f'And({HAS_HOLDING}, Not({BARTER}))'),
    Scalar('barter', join(["'Bienes de trueque: '", hundredths(f'{H}.GetBarterGoodsIncome')]),
           f'And({HAS_HOLDING}, {BARTER})', f'{H}.GetBarterGoodsIncomeTooltip'),
    # 0.16.4: el desglose del botín (Province.GetLootBreakdownTooltip).
    Scalar('loot', join(["'Botín: '", whole(f'{H}.GetProvince.GetLoot'), hint('loot')]), HAS_HOLDING, action=expander('loot')),
    breakdown_rows('loot', f'{P}.GetLootBreakdownTooltip', HAS_HOLDING),
    Scalar('levies', join(["'Levas: '", num(f'{H}.GetMaxLevySize')]), f'And({HAS_HOLDING}, Not({NO_LEVIES}))',
           f'{H}.GetLeviesTooltip'),
    Scalar('supply', join(["'Límite de suministros: '", num(f'{W}.GetSupplyLimit')]), HAS_HOLDING,
           f'{W}.GetSupplyLimitTooltip'),
    Scalar('plague', join(["'Resistencia a la peste: '", whole(f'{P}.GetEpidemicResistance'), hint('plague')]),
           HAS_HOLDING, join(["'Resistencia a la peste: '", whole(f'{P}.GetEpidemicResistance')]),
           action=expander('plague')),
    breakdown_rows('plague', PLAGUE),
    Scalar('fort', join(["'Fuerte de nivel '", num(f'{P}.GetFortLevel'), "', guarnición '", num(f'{W}.GetCurrentGarrisonSize')]),
           f'{P}.HasFort', join([f'{P}.GetFortLevelTooltip', "'. '", f'{W}.GetGarrisonTooltip'])),
    Scalar('constructing', join(["'Construyendo una posesión, queda '", f'{W}.GetConstructionTimeLeftForNewHolding',
                                 f"Select_CString({W}.CanCancelHoldingConstruction, '. Ctrl+Intro: cancelar la construcción', '')"]),
           f'And(Not({HAS_HOLDING}), {W}.IsBeingConstructed)', f'{W}.GetHoldingUnderConstructionTooltip(GetPlayer.Self)',
           ctrl=(Act(f'{W}.CancelHoldingConstruction', enabled=f'{W}.CanCancelHoldingConstruction',
                     reason="'No se puede cancelar ahora'", reread=False, said="'Construcción cancelada'"),)),
    Scalar('vacant', join(["'Baronía sin posesión'",
                           f"Select_CString({W}.CanNewHoldingBeConstructed, ', se puede construir una. Intro: elegir el tipo', "
                           f"', no se puede construir ahora')"]),
           f'And(Not({HAS_HOLDING}), Not({W}.IsBeingConstructed))', f'{W}.GetHoldingConstructionTooltip',
           action=Act(f'{W}.OnConstructHoldingClick', enabled=f'And({W}.CanNewHoldingBeConstructed, Not({W}.IsSelectingHoldingType))',
                      reason=f'{W}.GetHoldingConstructionTooltip', reread=False)),
)


# --- Distritos ---
# 0.9.0 (prueba del jugador del 5 de diciembre de 2026): CK3 1.21 cambió las casillas de edificio por distritos
# (GUIDistrictItem, holding_view_buildings_area). Cada distrito tiene sus edificios y la construcción se encola.
# Intro abre el distrito (o elige uno nuevo en una casilla vacía) en la subventana district_view, que tiene su hoja
# (county_building_sheet); Ctrl+Intro cancela una obra o la quita de la cola.
def open_district(item: str) -> Act:
    """Intro: el clic de la casilla (GUIDistrictItem.OnClick); habilitado como el botón nativo."""
    return Act(f'{item}.OnClick', enabled=f'Or(Not({item}.IsEmptySlot), {item}.IsDistrictButtonEnabled)',
               reason=f'{item}.GetCannotHaveDistrictReason', reread=False)


def cancel_district(item: str) -> Act:
    return Act(f'{item}.CancelConstruction', enabled=f'{item}.CanCancel', reason=f'{item}.GetCancelTooltip', reread=False,
               said=f"Select_CString({item}.IsInQueue, 'Obra quitada de la cola', 'Construcción cancelada')")


def small_slots(item: str) -> str:
    """Los cuadritos que la casilla lleva debajo (widget_small_building_slots, 0.26.2): los edificios del distrito sin contar el
    principal y las casillas libres. Como en pantalla, lo que vale cero no se dice."""
    def counted(value: str, one: str, several: str) -> str:
        return (f"Select_CString(GreaterThan_int32({value}, {ZERO}), "
                + join(["', '", num(value), f"Select_CString(EqualTo_int32({value}, {ONE}), '{one}', '{several}')"]) + ", '')")
    return join([counted(f'Subtract_int32({item}.GetNumberOfBuildings, {ONE})', ' edificio adicional', ' edificios adicionales'),
                 counted(f'{item}.GetNumberOfFreeBuildingSlots', ' casilla libre', ' casillas libres')])


def district_states(item: str, label: str, holding: bool = False) -> list[tuple[str, str, str, str]]:
    """(sufijo, condición, texto, detalle) de una casilla de distrito según su estado (district_item_tooltip).

    Ninguna rama de una casilla vacía lee el distrito (GetCurrentOrConstrucingDistrict): cada estado tiene su productor.
    0.26.2: los cuadritos (small_slots) solo se piden donde el juego los pide, con HasDistrict. En cola, en obras o en ruinas no
    se sabe si lo hay (un distrito que se reemplaza): cada uno de esos estados se parte en dos y solo uno los lee.
    El distrito de la posesión (`holding`) los oculta mientras construye un edificio y solo se leen con él construido.
    """
    empty = f'{item}.IsEmptySlot'
    name = f'{item}.GetCurrentOrConstrucingDistrict.CalcTriggeredNameNoTooltip({W}.GetProvince)'
    queued = f'And(Not({empty}), {item}.IsInQueue)'
    building = f'And(Not({empty}), And(Not({item}.IsInQueue), {item}.IsConstructing))'
    idle = f'And(Not({empty}), And(Not({item}.IsInQueue), Not({item}.IsConstructing)))'
    ruined = f'And({idle}, {item}.IsDistrictRuined)'
    built = f'And({idle}, Not({item}.IsDistrictRuined))'
    cancel = f"Select_CString({item}.CanShowCancel, '. Ctrl+Intro: cancelar', '')"
    flags = join([
        f"Select_CString({item}.IsDistrictInactive, ', inactivo', '')",
        f"Select_CString({item}.IsDistrictDisabled, ', desactivado', '')",
        f"Select_CString(And({item}.IsOperational, {item}.IsConstructingBuilding), ', construyendo un edificio', '')",
        # 1.21.2 retira HasImmediatelyUpgradableBuilding: el martillo del distrito (widget_icon_can_construct_in_district)
        # dice «construcción nueva posible» con HasImmediatelyConstructableBuilding y, en otro color, la misma cuando se
        # pueda pagar (HasConstructableBuildingOnceAffordable).
        f"Select_CString({item}.HasImmediatelyConstructableBuilding, ', se puede construir o mejorar un edificio', '')",
        f"Select_CString({item}.HasConstructableBuildingOnceAffordable, ', se podrá construir o mejorar un edificio cuando puedas pagarlo', '')",
        f"Select_CString({item}.IsRecommendedConstruction, ', recomendado', '')"])
    slots = small_slots(item)
    built_slots = f"Select_CString({item}.IsConstructingBuilding, '', {slots})" if holding else slots

    def with_slots(suffix: str, condition: str, text, detail: str) -> list[tuple[str, str, str, str]]:
        """El estado con los cuadritos cuando hay distrito y sin ellos cuando no; `text` recibe lo que sigue al nombre."""
        if holding:
            return [(suffix, condition, text("''"), detail)]
        return [(suffix, f'And({condition}, Not({item}.HasDistrict))', text("''"), detail),
                (f'{suffix}_slots', f'And({condition}, {item}.HasDistrict)', text(slots), detail)]

    disabled_desc = join([f"Select_CString({item}.IsDistrictInactive, Localize('DISTRICT_INACTIVE_DESC'), '')",
                          f"Select_CString({item}.IsDistrictDisabled, {item}.GetDistrictDisabledDesc, '')"])
    return [
        ('empty_open', f'And({empty}, {item}.IsDistrictButtonEnabled)',
         join([label, "'casilla vacía'", f"Select_CString({item}.CanConstructDistrict, ', se puede construir un distrito', '')",
               # 1.21.2: build_new_district_once_affordable_icon.
               f"Select_CString({item}.CanConstructAnyDistrictOnceAffordable, ', se podrá construir un distrito cuando puedas pagarlo', '')",
               "'. Intro: elegir un distrito'"]),
         "Localize('DISTRICT_TT_EMPTY_EXPLANATION')"),
        ('empty_closed', f'And({empty}, Not({item}.IsDistrictButtonEnabled))',
         join([label, "'casilla vacía, no disponible'"]), f'{item}.GetCannotHaveDistrictReason'),
        *with_slots('queued', queued, lambda squares: join([label, name, squares, "', en cola: '", f'{item}.GetRemainingConstructionTime',
                                                          cancel]), f'{item}.GetDistrictTypeText'),
        *with_slots('building', building, lambda squares: join([label, name, squares, "', en construcción, queda '",
                                                              f'{item}.GetRemainingConstructionTime', cancel]),
                    f'{item}.GetDistrictTypeText'),
        *with_slots('ruined', ruined, lambda squares: join([label, name, squares,
                                                          f"Select_CString({item}.IsRebuilding, ', reconstruyéndose', ', en ruinas')",
                                                          "'. Intro: abrir'"]), f'{item}.GetDistrictRuinedDesc'),
        ('built', built, join([label, name, built_slots, flags, "'. Intro: abrir'"]),
         join([f'{item}.GetDistrictTypeText', "'. '", disabled_desc])),
    ]


def district_actions(item: str) -> dict:
    return dict(action=open_district(item), ctrl=(cancel_district(item),))


def fixed_district(key: str, item: str, label: str, shown: str, holding: bool = False) -> tuple[Scalar, ...]:
    """Casillas fijas (distrito de la posesión, recursos, puesto comercial…): el texto y la acción dentro del datacontext
    del GUIDistrictItem (Scalar.context). Intro sobre el edificio principal cerró el juego cuando se llamaba a OnClick
    sobre el resultado temporal de HoldingView.GetGUI… (0.5.2); por eso nada se llama en cadena."""
    chained = district_states(item, f"'{label}: '", holding)
    named = district_states('GUIDistrictItem', f"'{label}: '", holding)
    return tuple(Scalar(f'{key}_{suffix}', text, f'And({shown}, {condition})', detail, lazy=True, context=item,
                        **district_actions('GUIDistrictItem'))
                 for (suffix, condition, _, _), (_, _, text, detail) in zip(chained, named))


NO_BUILDINGS = f"{H}.GetType.HasParameter('no_buildings')"
WITH_DISTRICTS = f'And({HAS_HOLDING}, Not({NO_BUILDINGS}))'
TRADE_POST_SHOWN = (f'And({W}.HasTradePostDistrictSlot, Or(GetPlayer.CanOwnTradePosts, '
                    f'{H}.HasConstructedTradePost))')
DISTRICT_LABEL = join(["'Distrito '", plus(), "': '"])
DISTRICTS = (
    # holding_district_button: el distrito de la posesión (castillo, ciudad, templo…), en la cabecera de la ventana.
    *fixed_district('holding', f'{W}.GetGUIHoldingDistrict', 'Distrito de la posesión', HAS_HOLDING, holding=True),
    *fixed_district('special_only', f'{W}.GetGUISpecialDistrict', 'Edificio especial',
                    f'And({HAS_HOLDING}, And({W}.HasSpecialDistrictSlot, {NO_BUILDINGS}))'),
    *fixed_district('resource', f'{W}.GetGUIResourceDistrict', 'Distrito de recursos',
                    f'And({WITH_DISTRICTS}, {W}.HasResourceDistrictSlot)'),
    *fixed_district('trade_post', f'{W}.GetGUITradePostDistrict', 'Puesto comercial',
                    f'And({WITH_DISTRICTS}, {TRADE_POST_SHOWN})'),
    *fixed_district('duchy', f'{W}.GetGUIDuchyCapitalDistrict', 'Distrito de capital ducal',
                    f'And({WITH_DISTRICTS}, {W}.HasDuchyCapitalDistrictSlot)'),
    *fixed_district('special', f'{W}.GetGUISpecialDistrict', 'Edificio especial',
                    f'And({WITH_DISTRICTS}, {W}.HasSpecialDistrictSlot)'),
    *fixed_district('great', f'{W}.GetGUIGreatDistrict', 'Gran edificio', f'And({WITH_DISTRICTS}, {W}.HasGreatDistrictSlot)'),
    *fixed_district('entrepot', f'{W}.GetGUIEntrepotDistrict', 'Distrito de entrepot',
                    f'And({WITH_DISTRICTS}, {W}.HasEntrepotDistrictSlot)'),
    # lazy (0.26.2): sin él, el productor de cada estado corre una vez al crearse la fila, también el de «construido» en una
    # casilla vacía, y pediría los cuadritos de un distrito que no existe.
    Rows('district_rows', DISTRICTS_MODEL, "''", available=WITH_DISTRICTS, lazy=True,
         variants=tuple(Variant(condition, text, detail, open_district('GUIDistrictItem'))
                        for _, condition, text, detail in district_states('GUIDistrictItem', DISTRICT_LABEL)),
         ctrl=(cancel_district('GUIDistrictItem'),)),
)

CATEGORIES = (
    Category('summary', "'Resumen'", SUMMARY),
    Category('stats', "'Estadísticas del condado'", STATS),
    Category('baronies', "'Baronías'", BARONIES, empty="'Sin baronías.'"),
    Category('holding', "'Posesión seleccionada'", HOLDING),
    Category('districts', "'Distritos'", DISTRICTS, empty="'Sin distritos.'"),
)


class CountySheet(Sheet):
    """Izquierda y Derecha cambian de baronía con el botón de pestaña nativo de cada una."""

    def variables(self) -> tuple[str, ...]:
        return super().variables() + (self.v('sel'), GOOD_OPEN, *BD.variables)

    def extra_keys(self) -> str:
        sel, live = self.v('sel'), self.live
        selected = 'GUICountyHolding.IsSelected'
        # Cada baronía anota su posición cuando está seleccionada; los botones de la anterior y la siguiente
        # solo existen con la vecina marcada, así que pulsan su propio GUICountyHolding.OnClick.
        is_next = f"EqualTo_string({self.g('sel')}, IntToString(Subtract_int32({INDEX}, {ONE})))"
        is_previous = f"EqualTo_string({self.g('sel')}, IntToString(Add_int32({INDEX}, {ONE})))"
        click = ('onclick = "[GUICountyHolding.OnClick]"\n'
                 "        onclick = \"[PdxGuiTriggerAllAnimations('holding_view_refresh')]\"")
        # El cursor vuelve al primer dato de la posesión: la lista de casillas cambia con la baronía y un
        # cursor en una casilla que ya no existe dejaría la hoja sin respuesta.
        # 0.9.0: una baronía sin titular no tiene «barony» sino «barony_free»; el cursor en un dato oculto dejaba
        # el cambio de baronía en silencio (prueba del jugador del 5 de diciembre de 2026, Bangor).
        move = self.move("'holding'", "Select_CString(GUICountyHolding.GetHolding.GetProvince.GetTitle.HasHolder, "
                                      "'barony', 'barony_free')", notice="'category'")
        first = f'And({selected}, EqualTo_int32({INDEX}, {ZERO}))'
        last = f'And({selected}, Not({more(HOLDING_MODEL)}))'
        edge = lambda text: [(self.v('said'), f"'{text}'")]
        body = (
            f'''widget = {{ name = {self.p}sel_writer size = {{ 1 1 }} alwaystransparent = yes
            {tick(self.p + 'sel_writer', set_value(sel, f"Select_CString({selected}, IntToString({INDEX}), {get(sel)})"))}
        }}''' +
            self.button(f'{self.p}barony_next', '_right', f'And({live}, And({PLAIN}, {is_next}))',
                        move, click) +
            self.button(f'{self.p}barony_previous', '_left', f'And({live}, And({PLAIN}, {is_previous}))', move, click) +
            self.button(f'{self.p}barony_last', '_right', f'And({live}, And({PLAIN}, {last}))', edge('Última baronía.')) +
            self.button(f'{self.p}barony_first', '_left', f'And({live}, And({PLAIN}, {first}))', edge('Primera baronía.')))
        return f'''widget = {{ name = {self.p}barony_keys size = {{ 1 1 }} alwaystransparent = yes
        datamodel = "[{HOLDING_MODEL}]"
        item = {{ widget = {{ size = {{ 1 1 }} alwaystransparent = yes
            {body}
        }} }}
    }}'''


SHEET = CountySheet(
    **sheet_options(SPEC), root=W, root_widget='aac_county_sheet', identity=f'{T}.GetKey',
    categories=CATEGORIES, tabs=(), fixed_count=len(CATEGORIES), notices=NOTICES,
    # 1.13.1: Arriba/Abajo enlazados (Sheet.linked); antes, dos onclick de 447.619 y 478.066 caracteres.
    linked=True,
    # 0.9.0: en CK3 1.21 la construcción es la subventana district_view de holding_view, hecha con tipos del archivo.
    foreign_roots=('holding_tracks_view', 'holding_type_selection_view', 'district_view', 'window_county_sub_window',
                   'hbox_track_item_action_row', 'button_building_track_current_standard'))
VARIABLES = SHEET.variables()
MARKERS = ('datamodel = "[HoldingView.GetCountyHoldings]"', 'onclick = "[GUICountyHolding.OnClick]"',
           'datamodel = "[HoldingView.GetHoldingStatuses]"', 'datamodel = "[HoldingView.GetDistricts]"',
           'onclick = "[GUIDistrictItem.OnClick]"')


def build(game: Path, hud: str, session: str, bindings: dict[str, str]) -> tuple[str, dict[str, str]]:
    # La ventana es la de county_view: la lectura de provincias y las tres hojas del archivo, adaptadas juntas.
    import county_view
    return main_tab_sheet.adapt_hud(hud, SHEET, session), county_view.window(game, session, bindings)


def contract() -> dict[str, object]:
    return main_tab_sheet.contract(SPEC, SHEET, tab_source=None,
                                   shortcuts={'barony': 'Izquierda/Derecha (baronía anterior o siguiente)',
                                              'confirm': 'Intro (elegir baronía; ficha del titular)'})
