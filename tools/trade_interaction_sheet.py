"""Interacciones de mercado (trade_market_interaction_window) con el motor de hojas (0.10.2, docs/comercio-0.10.2.md).

Pedido del jugador (8 de diciembre de 2026), con la captura de «Encargar una ruta comercial»: «la vista para proponer
una comisión no es accesible. El mod no dijo nada». La ventana (interaction_trade_market.gui) sirve a varias
interacciones con contexto CharacterInteractionConfirmationWindow, como transferir vasallo: encargar una ruta (mercado
y bien comercial), pedir un monopolio (categoría y dos casillas) y conceder o pedir una exención de peaje (mercado y
nivel). En el registro de la sesión fc6c6dde, tras abrirla no habló nada hasta Escape, ni siquiera el menú de
interacciones de debajo: la ventana saca a la interfaz de su modo normal (gui_mode), como el planificador de rutas.

Orden de la ventana: la interacción y a quién; «Elige un mercado» y cada mercado (Intro lo elige, como el clic); los
bienes del mercado elegido, una línea por categoría con lo que le falta al mercado y los nombres de sus bienes (Derecha
e Izquierda recorren los bienes, cada uno con su balance; Intro lo elige o dice por qué no se puede) y los «Varios»
(bienes solos en su categoría, una línea por lado); el bien elegido; las opciones (usar un anzuelo fuerte); los
efectos; la respuesta; el coste y «Encargar: Ctrl+Intro». Inicio y Fin van al principio y al final. Las dos columnas
de categorías de la ventana son una sola lista: primero las de necesidades básicas y después las demás.

Sin leer todavía (se anuncian como lectura pendiente): las casillas y la categoría del monopolio y el nivel de peaje.
IsRevokeTollInteraction, que la ventana nativa usa sin prefijo, no existe en ck3.exe: la hoja no lo usa.
"""
from __future__ import annotations

from pathlib import Path

import campaign_sheets
import interaction_parts as parts
import main_tab_sheet
import list_text
from gui_expr import ONE, ZERO, decimal
from sheet_engine import Act, Category, NestedRows, Rows, Scalar, Sheet, Variant, sheet_options
from shortcut_diagnostics import get, join, set_value

SPEC = campaign_sheets.spec('trade_interaction')
SOURCE = 'game/gui/interaction_trade_market.gui'
ROOT = 'trade_market_interaction_window'
W = 'TradeMarketInteractionWindow'
I = parts.W
M = f'{W}.GetSelectedTradeMarket'
SEND = f'{W}.Send'
NOTICES = ('', 'open', 'category', 'native', 'nativekey')
GOODS = f'{I}.UsesTradeGoodTypeTarget'
CHOSEN_MARKET = f'{W}.HasSelectedTradeMarket'
GOODS_READY = f'And({GOODS}, {CHOSEN_MARKET})'

# --- mercados (trade_market_grid) ---
MARKET = 'TradeMarket'
MARKET_LABEL = Scalar('market_label', "Localize('CHARACTER_INTERACTION_SELECT_TRADE_MARKET_LABEL')")
NO_MARKETS = Scalar('no_markets', "Localize('CHARACTER_INTERACTION_NO_TRADE_MARKETS')", f'Not({W}.HasTradeMarkets)')
MARKETS = Rows('markets', f'{W}.GetAvailableTradeMarkets',
               join([f'{MARKET}.GetNameNoTooltip', f"Select_CString({W}.IsTradeMarketSelected({MARKET}.Self), ', elegido', '')"]),
               action=Act(f'{W}.SelectTradeMarket({MARKET}.Self)', said=join(["'Elegido: '", f'{MARKET}.GetNameNoTooltip'])))

# --- bienes del mercado elegido (vbox_list_interaction_trade_good_selection_small) ---
GOOD = 'TradeGoodType'
PICKABLE = f'{W}.CanPickTradeGoodType({GOOD}.Self)'
BLOCKERS = f'{W}.GetTradeGoodTypePickBlockers({GOOD}.Self)'
# Mismo orden que los onclick del botón nativo (button_interaction_trade_good_balance).
PICK = Act(f'{I}.SetSelectedTradeGoodType({GOOD}.Self)', then=("GetVariableSystem.Toggle('character_interaction_change_trade_good')",),
           enabled=PICKABLE, reason=BLOCKERS, said=join(["'Elegido: '", f'{GOOD}.GetName']))
HAS_BALANCE = f'{M}.HasTradeBalanceForGood({GOOD}.Self)'
BALANCE = f'{M}.GetBalanceForGood({GOOD}.Self)'
COVERED = f"And(GreaterThan_CFixedPoint({BALANCE}, '(CFixedPoint)-0.1'), LessThan_CFixedPoint({BALANCE}, '(CFixedPoint)0.1'))"
GOOD_TAIL = join([f"Select_CString(ObjectsEqual({I}.GetSelectedTradeGoodType, {GOOD}.Self), ', elegido', '')",
                  f"Select_CString({PICKABLE}, '', '. No disponible')"])


def balance(value: str) -> str:
    """Balance con signo y un decimal, como el formato nativo |+=1."""
    return join([f"Select_CString(LessThan_CFixedPoint({value}, '(CFixedPoint)0'), '', '+')", decimal(value)])


# Un productor por caso: el balance solo se lee con balance en el mercado (Select_CString no cortocircuita).
GOOD_VARIANTS = (
    Variant(f'And({HAS_BALANCE}, Not({COVERED}))', join([f'{GOOD}.GetName', "': '", balance(BALANCE), GOOD_TAIL]), BLOCKERS, PICK),
    Variant(f'And({HAS_BALANCE}, {COVERED})', join([f'{GOOD}.GetName', "'. Cubierto'", GOOD_TAIL]), BLOCKERS, PICK),
    Variant(f'Not({HAS_BALANCE})', join([f'{GOOD}.GetName', GOOD_TAIL]), BLOCKERS, PICK),
)
CATEGORY = 'TradeGoodCategory'
NEED = f'{M}.GetNeedForCategory({CATEGORY}.Self)'
UNMET = f'{M}.GetUnfulfilledNeedForCategory({CATEGORY}.Self)'
CATEGORY_TEXT = join([f'{CATEGORY}.GetName',
                      f"Select_CString(GreaterThan_CFixedPoint({NEED}, '(CFixedPoint)0'), "
                      f"Select_CString(LessThan_CFixedPoint({UNMET}, '(CFixedPoint)0.1'), '. Necesidad cubierta', "
                      f"{join([chr(39) + ': faltan ' + chr(39), decimal(UNMET)])}), '')"])
# Las categorías de un solo bien van en «Varios» (vbox_interaction_trade_good_category_row).
SEVERAL = f'And({CHOSEN_MARKET}, NotEqualTo_int32({CATEGORY}.GetTradeGoodTypesCount, {ONE}))'

# Prueba del jugador (8 de diciembre de 2026): «coloca los elementos secundarios y el principal en una sola fila, ya que la
# lista de bienes a elegir es enorme. Alcohol -25, beer, wine, en una sola línea». Cada categoría es una línea en línea
# (NestedRows.inline): su necesidad y los nombres de sus bienes, leídos con list_text al enfocarla, como las necesidades de
# las posesiones de F5; Derecha recorre sus bienes (balance, Intro elige) e Izquierda vuelve. El lector es común: solo
# lee la línea enfocada. La marca escribe el dueño enfocado, porque la condición del lector no puede usar el INDEX del
# padre (dentro de cada bien es el del bien), y lleva «aún no marcado» para volver a dispararse al regresar a la línea.
NAMES = 'aac_tk_gn'
NAMES_FOCUS = f'{NAMES}_focus'
NAME_COLUMNS = (list_text.Column('names', f'{GOOD}.GetName'),)


def goods_line(owner: str, model: str) -> tuple:
    """Lector de los nombres de una línea: (widgets del padre enfocado, condición de leído, texto de los nombres)."""
    def unfolded(sheet: Sheet, focused: str) -> str:
        pending = f"And({focused}, Not(EqualTo_string({get(NAMES_FOCUS)}, {owner})))"
        mark = set_value(NAMES_FOCUS, f"Select_CString({pending}, {owner}, {get(NAMES_FOCUS)})")
        gate = f"And({sheet.live}, EqualTo_string({get(NAMES_FOCUS)}, {owner}))"
        return (f'state = {{ name = {NAMES}_mark trigger_on_create = yes trigger_when = "[{pending}]" duration = 0.01 {mark} }}'
                + chr(10) + list_text.reader(NAMES, model, owner, gate, NAME_COLUMNS))
    return unfolded, list_text.settled(NAMES, owner), list_text.value(NAMES, owner, 'names', "''", "'Bienes sin leer'")


CATEGORY_OWNER = join([get('aac_generation'), "'/'", f'{CATEGORY}.GetName'])
CATEGORY_READER, CATEGORY_READ, CATEGORY_NAMES = goods_line(CATEGORY_OWNER, f'{CATEGORY}.GetTradeGoodTypes')


def good_groups(key: str, model: str) -> NestedRows:
    return NestedRows(key, model, join([CATEGORY_TEXT, "'. '", CATEGORY_NAMES]), f'{CATEGORY}.GetTradeGoodTypes',
                      child_variants=GOOD_VARIANTS, visible=SEVERAL, available=GOODS_READY, lazy=True, child_lazy=True,
                      numbered=False, inline=True, focused_unfolded=CATEGORY_READER, ready=CATEGORY_READ)


def misc_goods(key: str, model: str) -> NestedRows:
    """«Varios» de un lado (básicas o no): un padre de un solo elemento cuyos hijos son los bienes solos en su categoría."""
    reader, read, names = goods_line(join([get('aac_generation'), f"'/{key}'"]), model)
    return NestedRows(key, f"DataModelFirst(GetBasicNeedTradeGoodCategories, {ONE})",
                      join(["Localize('TRADE_MARKET_MISC_CATEGORY')", "': '", names]), model, child_variants=GOOD_VARIANTS,
                      visible=f'And({CHOSEN_MARKET}, GreaterThan_int32(GetDataModelSize({model}), {ZERO}))',
                      available=GOODS_READY, lazy=True, child_lazy=True, numbered=False, inline=True,
                      focused_unfolded=reader, ready=read)


GOOD_ROWS = (
    good_groups('basic_goods', 'GetBasicNeedTradeGoodCategories'),
    good_groups('other_goods', 'GetNonBasicNeedTradeGoodCategories'),
    misc_goods('misc_basic', 'GetBasicTradeGoodsAloneInNeedCategory'),
    misc_goods('misc_other', 'GetNonBasicTradeGoodsAloneInNeedCategory'),
)
CHOSEN_GOOD = (
    Scalar('good', join(["'Bien comercial: '", f'{GOOD}.GetName']), f'And({GOODS}, {I}.HasSelectedTradeGoodType)',
           context=f'{I}.GetSelectedTradeGoodType', lazy=True),
    Scalar('good_none', "Localize('CHARACTER_INTERACTION_SELECT_TRADE_GOOD_INFO')", f'And({GOODS}, Not({I}.HasSelectedTradeGoodType))'),
)

# --- monopolio y peaje: aún sin lectura ---
TOLL = f'Or({W}.IsRequestTollInteraction, {W}.IsGrantTollInteraction)'
PENDING = (
    Scalar('monopoly_pending', "'Monopolio: lectura pendiente'", f'{W}.IsMonopolyInteraction'),
    Scalar('toll_pending', "'Nivel de peaje: lectura pendiente'", TOLL),
)

# Efectos: los mismos casos que effect_descriptions_visibility de la ventana (sin el de revocar, que no existe).
CHOSEN_TARGET = f'Or(Or({I}.HasSelectedTradeGoodType, {I}.HasSelectedTradeGoodCategoryType), {W}.IsCompleteMonopoly)'
EFFECTS_SHOWN = (f'Or(And(Or({W}.IsMonopolyInteraction, {GOODS}), {CHOSEN_TARGET}), '
                 f'And({TOLL}, {W}.IsTollLevelInteractionValid))')
SEND_ENABLED = f'{W}.CanSendOffer'
SEND_REASON = f'{W}.GetCanSendDescription'

CATEGORIES = (Category('trade_interaction', f'{I}.GetSendName', (
    parts.heading(),
    MARKET_LABEL, NO_MARKETS, MARKETS,
    *GOOD_ROWS, *CHOSEN_GOOD,
    *PENDING,
    parts.options(),
    *parts.effects(EFFECTS_SHOWN),
    parts.answer(), parts.cost(),
    parts.send(enabled=SEND_ENABLED, reason=SEND_REASON),
), edges=True),)
SHEET = Sheet(
    **sheet_options(SPEC), root=W, root_widget='aac_trade_interaction_sheet',
    identity=join([f'{I}.GetSendName', "'/'", f'UIntToString({I}.GetRecipient.GetID)']),
    categories=CATEGORIES, tabs=(), fixed_count=1, notices=NOTICES,
    confirm=(parts.send_act(SEND, enabled=SEND_ENABLED, reason=SEND_REASON),), ceded=(f'[{SEND}]',),
    jumps=(parts.effects_jump(),))
VARIABLES = SHEET.variables() + list_text.names(NAMES, NAME_COLUMNS) + (NAMES_FOCUS, main_tab_sheet.seen(SHEET))
MARKERS = (f'datacontext = "[{W}.GetCharacterInteractionConfirmationWindow]"',
           f'datamodel = "[{W}.GetAvailableTradeMarkets]"', f'onclick = "[{W}.SelectTradeMarket( TradeMarket.Self )]"',
           'vbox_trade_good_list_picker = {', 'vbox_interaction_options = {', 'hbox_character_interaction_acceptance = {',
           f'onclick = "[{SEND}]"', f'enabled = "[{SEND_ENABLED}]"', f'tooltip = "[{SEND_REASON}]"',
           f'text = "[{I}.GetCostDescription]"')
# Lo que la hoja repite del selector de bienes de interaction_templates.gui (no adaptado).
TEMPLATES_SOURCE = 'game/gui/interaction_templates.gui'
TEMPLATE_MARKERS = (f'datacontext = "[{M}]"', 'datamodel = "[GetBasicTradeGoodsAloneInNeedCategory]"',
                    'datamodel = "[GetNonBasicTradeGoodsAloneInNeedCategory]"', f'datamodel = "[{CATEGORY}.GetTradeGoodTypes]"',
                    f'visible = "[NotEqualTo_int32( {CATEGORY}.GetTradeGoodTypesCount, \'(int32)1\' )]"',
                    f'onclick = "[{I}.SetSelectedTradeGoodType( {GOOD}.Self )]"',
                    "onclick = \"[GetVariableSystem.Toggle( 'character_interaction_change_trade_good' )]\"",
                    f'enabled = "[{W}.CanPickTradeGoodType( {GOOD}.Self )]"',
                    f'text = "[{W}.GetTradeGoodTypePickBlockers( {GOOD}.Self )]"')


def check_templates(source: str) -> None:
    for marker in TEMPLATE_MARKERS:
        if marker not in source:
            raise ValueError(f'Estructura nativa del selector de bienes no reconocida: {marker}')


def adapt_window(source: str, session: str) -> str:
    return main_tab_sheet.adapt_beating(source, SHEET, ROOT, MARKERS, session)


def build(game: Path, hud: str, session: str, bindings: dict[str, str]) -> tuple[str, dict[str, str]]:
    check_templates((game / TEMPLATES_SOURCE).read_text(encoding='utf-8-sig'))
    return main_tab_sheet.build(SHEET, SOURCE, adapt_window, game, hud, session, bindings, beating=True, fresh=True)


def contract() -> dict[str, object]:
    return main_tab_sheet.contract(SPEC, SHEET, tab_source=None, shortcuts={
        'open': 'Intro (elegir mercado o bien; alternar opción)',
        'confirm': 'Ctrl+Intro (encargar, con las condiciones del juego; el botón nativo cede Intro)',
        'effects': 'Ctrl+1…3 (nativo: efectos al aceptar, bajo veto, al rechazar)', 'close': 'Escape (nativo)'})
