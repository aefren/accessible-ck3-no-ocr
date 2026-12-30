"""Leyendas (tecla L, y Ctrl+2 en Situaciones y en Pestes; window_legends.gui) con el motor de hojas (0.26.0, AACLN1).

Pedido del jugador (31 de diciembre de 2026, una captura de la vista): la ventana de Situaciones, Leyendas y Pestes debe leerse
como se ve. Hasta ahora esta pestaña se abría en silencio: quien pulsaba L o Ctrl+2 no sabía dónde estaba (sesión 8e5c2f2e).

- «Leyendas», siempre la primera, como en pantalla (special_cards): la leyenda que impulsas o la que has elegido, con una fila por
  dato, o «No estás impulsando una leyenda» y las instrucciones del juego.
- La pestaña interna visible (Alt+1, Alt+2 y Alt+3, nativo): leyendas del señorío (semillas, en formación, completadas y el
  cronista de la corte al pie), leyendas lejanas y biblioteca. Cada sección dice su recuento, y vacía, el texto del juego.

Una leyenda: «nombre, tipo sobre su protagonista, calidad»; Mayús+V, su descripción. Intro es el clic (elegirla y abrir su
crónica) y Ctrl+Intro el clic secundario (elegirla y llevar la cámara a su zona). Debajo, como en Pestes, una fila por línea de la
tarjeta. Las completadas y las de la biblioteca son una fila, como en pantalla: con los años en vez de los datos.
Una semilla: Intro es el botón «más», que abre su creación, o dice qué falta.

Quedan sin lectura la crónica (impulsar, mejorar y completar) y la creación de una leyenda: son otras dos ventanas del juego.
Al abrirlas se dice.

El juego no consulta IsGameViewOpen('legends'): la apertura es por latido y por los _show/_hide de la ventana.
"""
from __future__ import annotations

from pathlib import Path

import campaign_sheets
import court_position_footer
import list_text
import main_tab_sheet
from gui_expr import YES, num, size, tick
from sheet_engine import Act, Category, NestedRows, RowAction, Scalar, Sheet, Tab, sheet_options
from shortcut_diagnostics import join, set_value

SPEC = campaign_sheets.spec('legends')
SOURCE = 'game/gui/window_legends.gui'
ROOT = 'legends_window'
NOTICES = ('', 'open', 'category', 'tab', 'native', 'nativekey')
W, ITEM, L, SEED, TRIGGERED = 'LegendsWindow', 'LegendItem', 'Legend', 'LegendSeed', 'TriggeredLegendSeed'
FOCUSED, PROMOTED = f'{W}.GetFocusedLegend.GetLegend', f'{W}.GetPromotedLegend.GetLegend'
HAS_FOCUSED = f'{FOCUSED}.IsValid'
NOTHING = f'And(Not({FOCUSED}.IsValid), Not({PROMOTED}.IsValid))'
# Las líneas de una tarjeta son filas fijas: la lista de hijos está siempre vacía (como en Pestes).
NO_CHILDREN = "GetNullCharacterDataModel('(int32)0')"


def text(literal: str) -> str:
    return f"'{literal}'"


def loc(key: str) -> str:
    return f"Localize('{key}')"


def exists(var: str) -> str:
    return f"GetVariableSystem.Exists('{var}')"


# --- una leyenda, en los contextos LegendItem y Legend ---
OWN = f'ObjectsEqual({L}.GetOwner.Self, GetPlayer.Self)'
FORMING = f'Not({L}.IsCompleted)'
PROMOTING = f'{L}.IsCharacterPromotingLegend(GetPlayer)'
SUBTITLE = join([f'{L}.GetType.GetName', text(' sobre '), f'{L}.GetProtagonist.GetNameNoTooltip'])
HEADER = join([f'{L}.GetNameNoTooltip', text(', '), SUBTITLE, text(', '), f'{L}.GetQualityLevel',
               f"Select_CString({PROMOTING}, ', la impulsas', '')"])
YEARS = join([f'IntToString({L}.GetCreationDate.GetYear)', text(' - '), f'IntToString({L}.GetCompletionDate.GetYear)'])
KEYS = '. Intro: elegirla y abrir su crónica. Ctrl+Intro: elegirla y llevar la cámara a su zona'
HEADER_DETAIL = join([f'{L}.GetDescription', text(KEYS)])
# button de cada leyenda: onclick (crónica y elegirla) y onrightclick (elegirla y mover la cámara), en su mismo orden.
OPEN = Act(f"ToggleGameViewData('legend_chronicle', {L}.Self)", then=(f'{W}.SetFocusedLegend({L}.Self)',),
           said=text('Crónica de la leyenda: lectura pendiente.'))
SHOW = Act(f'{W}.SetFocusedLegend({L}.Self)', then=(f'{L}.PanCameraTo',), said=join([text('Cámara en '), f'{L}.GetNameNoTooltip']))


def impact(who: str, *kinds: str) -> str:
    return f"{who}.HasImpactModifiers('{kinds[0]}')" if len(kinds) == 1 else \
        f"Or({who}.HasImpactModifiers('{kinds[0]}'), {who}.HasImpactModifiers('{kinds[1]}'))"


def place_modifiers(who: str) -> str:
    """LEGEND_PROVINCE_AND_COUNTY_MODIFIERS_TOOLTIP: cada parte solo si la leyenda la tiene."""
    def one(kind: str, title: str) -> str:
        return (f"Select_CString({who}.HasImpactModifiers('{kind}'), Concatenate(Concatenate({loc(title)}, ': '), "
                f"{who}.GetImpactModifiers('{kind}')), '')")
    both = f"And({who}.HasImpactModifiers('province'), {who}.HasImpactModifiers('county'))"
    return join([one('province', 'PROVINCE_MODIFIERS'), f"Select_CString({both}, '. ', '')", one('county', 'COUNTY_MODIFIERS')])


def impact_lines(who: str, extra: str | None = None) -> tuple[RowAction, ...]:
    """Los tres iconos de modificadores (dueño, impulsores, baronía y condado), con su tooltip en Mayús+V."""
    def shown(*kinds: str) -> str:
        return impact(who, *kinds) if extra is None or len(kinds) > 1 else f'And({impact(who, *kinds)}, {extra})'

    def one(key: str, title: str, kind: str) -> RowAction:
        return RowAction(key, loc(title), visible=shown(kind), lazy=True,
                         detail=join([loc(title), text('. '), f"{who}.GetImpactModifiers('{kind}')"]))
    return (one('owner_mods', 'OWNER_MODIFIERS', 'owner'), one('promoter_mods', 'LEGEND_PROMOTER_MODIFIERS', 'promoter'),
            RowAction('place_mods', loc('PROVINCE_AND_COUNTY_MODIFIERS'), visible=shown('province', 'county'), lazy=True,
                      detail=join([loc('PROVINCE_AND_COUNTY_MODIFIERS'), text('. '), place_modifiers(who)])))


# Los nombres de los impulsores (legend_promoters_tooltip) y los modificadores de la leyenda (LegendItem.GetModifiers) son listas: las
# recorre list_text. La identidad lleva los dos recuentos: si cambia uno, se vuelve a leer.
PROMOTER_COLUMNS = (list_text.Column('names', 'Character.GetShortUINameNoTooltip'),)
MODIFIER_COLUMNS = (list_text.Column('names', 'ModifierItem.GetName'),
                    list_text.Column('details', join(['ModifierItem.GetName', text(': '),
                                                      'ModifierItem.GetStaticModifier.GetDescWithEffects']), "'. '"))
PROMOTERS, MODIFIERS = f'{L}.GetPromoters', f'{ITEM}.GetModifiers'


def owner(where: str) -> str:
    return join([text(where + '|'), f'{L}.GetNameNoTooltip', text('|'), f'IntToString(GetDataModelSize({PROMOTERS}))', text('|'),
                 f'IntToString(GetDataModelSize({MODIFIERS}))'])


def card_lines(where: str, reader: str) -> tuple[RowAction, ...]:
    """Las líneas de la tarjeta de una leyenda (legend_entry_vbox), de arriba abajo. `reader`: prefijo de sus dos lectores."""
    def listed(kind: str, column: str, empty: str, error: str) -> str:
        return list_text.value(f'{reader}_{kind}', owner(where), column, empty, text(error))
    label = loc('AFFECTING_MODIFIERS_LABEL')
    promoters = join([loc('game_concept_legend_promoters'), text(': '), num(size(PROMOTERS))])
    character = f'{L}.GetProtagonist'
    promote = f'GetPlayer.StartPromotingLegend({L}.Self)'

    def person(who: str) -> Act:
        return Act(f'DefaultOnCharacterClick({who}.GetID)', enabled=f'{who}.IsValid', reread=False)
    return (
        RowAction('protagonist', join([loc('game_concept_legend_protagonist'), text(': '), f'{character}.GetNameNoTooltip']),
                  intro=person(character)),
        RowAction('completed', loc('SUMMARY_LEGEND_IS_COMPLETED'), lazy=True,
                  visible=f"And({L}.IsCompleted, GreaterThan_int32({L}.GetCurrentNumProvinces, '(int32)0'))"),
        RowAction('promoters', promoters, visible=FORMING, lazy=True,
                  detail=join([promoters, text('. '), listed('pr', 'names', text('Nadie la impulsa'), 'No se pudieron leer los impulsores')])),
        RowAction('spread', join([text('Difusión en baronías: '), num(f'{L}.GetCurrentNumProvinces')])),
        RowAction('owner', join([text('Propiedad de: '), f'{L}.GetOwner.GetShortUINameNoTooltip']), visible=FORMING, lazy=True,
                  intro=person(f'{L}.GetOwner')),
        RowAction('modifiers', join([label, text(' '), listed('mo', 'names', "''", 'No se pudieron leer los modificadores')]),
                  detail=join([label, text(' '), listed('mo', 'details', "''", 'No se pudieron leer los modificadores')])),
        *impact_lines(L, FORMING),
        RowAction('upgrade', join([loc('LEGEND_UPGRADE_LABEL'), text(' '), f'GetCostString({L}.GetUpgradeCostDescription(GetPlayer.Self))']),
                  visible=f'And({OWN}, {FORMING})', lazy=True),
        RowAction('maintenance', join([loc('LEGEND_MAINTENANCE_LABEL'), text(' '),
                                       f"GetIntervalCostString({L}.GetMaintenanceCost(GetPlayer.Self), 'monthly')"]),
                  visible=f'And(Or({PROMOTING}, IsValidCommand({promote})), {FORMING})', lazy=True),
    )


def card_readers(where: str, reader: str, gate: str) -> str:
    """Se leen al entrar en la tarjeta y no al llegar a su fila: «Modificadores afectados» los dice en su propio texto."""
    return (list_text.reader(f'{reader}_pr', PROMOTERS, owner(where), gate, PROMOTER_COLUMNS) +
            list_text.reader(f'{reader}_mo', MODIFIERS, owner(where), gate, MODIFIER_COLUMNS))


# --- la leyenda impulsada o elegida (focused_legend) ---
# And no cortocircuita: sin leyenda elegida, la visibilidad de una línea preguntaría a un objeto nulo. focus_widgets copia cada
# condición a una variable desde dentro del contexto, que solo existe con la leyenda (como la peste enfocada).
FOCUS_CONTEXT = (f'{W}.GetFocusedLegend', f'{ITEM}.GetLegend')
FOCUS_READER = SPEC.prefix + 'fc'
FOCUS_LINES = card_lines('focus', FOCUS_READER)
RETURN = f'And({W}.GetPromotedLegend.GetLegend.IsValid, Not(ObjectsEqual({L}.Self, {W}.GetPromotedLegend.GetLegend.Self)))'
FLAGS = {**{line.key: line.visible for line in FOCUS_LINES if line.visible != YES}, 'return': RETURN}


def flag(key: str) -> str:
    return f'{SPEC.prefix}has_{key}'


def focused(key: str) -> str:
    return f"And({HAS_FOCUSED}, GetVariableSystem.HasValue('{flag(key)}', 'yes'))" if key in FLAGS else HAS_FOCUSED


# El título de la tarjeta (vbox_labelled_legend): propia, impulsada o solo elegida.
FOCUS_LABEL = (f"Select_CString(ObjectsEqual({L}.Self, {W}.GetPromotedLegend.GetLegend.Self), Select_CString({OWN}, "
               f"{loc('PROMOTED_OWNED_LEGEND')}, {loc('PROMOTED_LEGEND')}), {loc('FOCUSED_LEGEND')})")
CARD = (
    Scalar('nothing', join([loc('PROMOTED_LEGEND'), text('. '), loc('PROMOTED_LEGEND_EMPTY')]), NOTHING),
    Scalar('nothing_help', loc('PROMOTED_LEGEND_EMPTY_INSTRUCTION'), NOTHING),
    Scalar('focus', join([FOCUS_LABEL, text(': '), HEADER]), HAS_FOCUSED, HEADER_DETAIL, action=OPEN, ctrl=(SHOW,), context=FOCUS_CONTEXT,
           lazy=True),
    *(Scalar(f'focus_{line.key}', line.text, focused(line.key), line.detail, action=line.intro, context=FOCUS_CONTEXT, lazy=True)
      for line in FOCUS_LINES),
    Scalar('focus_return', loc('RETURN_TO_PROMOTED_LEGEND_TT'), focused('return'),
           action=Act(f'{W}.ClearFocusedLegend', said=loc('RETURN_TO_PROMOTED_LEGEND_TT'))),
)


def focus_widgets(sheet: Sheet) -> str:
    """Las condiciones de la tarjeta y sus dos lectores: cuelgan de la leyenda elegida y solo existen con ella."""
    flags = '\n'.join(set_value(flag(key), f"Select_CString({condition}, 'yes', '')") for key, condition in FLAGS.items())
    bound = ' '.join(f'datacontext = "[{context}]"' for context in FOCUS_CONTEXT)
    return f'''widget = {{ name = {SPEC.prefix}focus_readers size = {{ 1 1 }} alwaystransparent = yes
        visible = "[{HAS_FOCUSED}]"
        widget = {{ size = {{ 1 1 }} alwaystransparent = yes {bound}
            {tick(SPEC.prefix + 'focus_flags', flags)}
            {card_readers('focus', FOCUS_READER, sheet.live)}
        }}
    }}'''


# --- listas ---
LIST_READER = SPEC.prefix + 'ls'


def counted(title: str, count: str) -> str:
    """«Semillas de leyenda (0)»: los títulos nativos calculan su recuento con un contexto que Localize no tiene."""
    return join([title, text(' ('), count, text(')')])


def header(key: str, title: str, count: str, available: str = YES) -> Scalar:
    """Título plegable de una sección (button_expandable_toggle_field). El plegado nativo vive en su control: la hoja tiene el suyo."""
    var = f'{SPEC.prefix}fold_{key}'
    return Scalar(f'{key}_head', join([counted(title, count), f"Select_CString({exists(var)}, ', plegado', '')"]), available,
                  action=Act(f"GetVariableSystem.Toggle('{var}')", said=f"Select_CString({exists(var)}, 'Desplegado', 'Plegado')"))


def unfolded(key: str) -> str:
    return f"Not({exists(f'{SPEC.prefix}fold_{key}')})"


def cards(key: str, model: str) -> NestedRows:
    """Leyendas en formación: la cabecera de cada una y sus líneas."""
    return NestedRows(key, model, HEADER, NO_CHILDREN, detail=HEADER_DETAIL, context=f'{ITEM}.GetLegend', visible=f'{L}.IsValid', action=OPEN,
                      ctrl=(SHOW,), numbered=False, actions=card_lines(key, LIST_READER), lazy=True, available=unfolded(key),
                      unfolded=lambda sheet: card_readers(key, LIST_READER, sheet.live))


def entries(key: str, model: str, available: str) -> NestedRows:
    """Leyendas completadas y biblioteca (legend_library_entry_vbox): una fila, con los años."""
    return NestedRows(key, model, join([HEADER, text(', '), YEARS]), None, detail=HEADER_DETAIL, context=f'{ITEM}.GetLegend',
                      visible=f'{L}.IsValid', action=OPEN, ctrl=(SHOW,), numbered=False, lazy=True, available=available)


def section(key: str, title: str, model: str, empty: str | None, listed) -> tuple:
    """Título con recuento, el texto del juego si está vacía y sus leyendas. Sin texto, la sección solo existe con alguna."""
    count = num(size(model))
    if empty is None:
        return header(key, title, count, f'DataModelHasItems({model})'), listed
    return (header(key, title, count), Scalar(f'{key}_empty', loc(empty), f'And(IsDataModelEmpty({model}), {unfolded(key)})'), listed)


# --- semillas (legend_seeds_vbox) ---
SEEDS, TRIGGERED_SEEDS = 'GetPlayer.GetLegendSeeds', 'AccessLocalPlayerCachedData.GetTriggeredLegendSeeds'
SEED_LINES = (
    *impact_lines(SEED),
    RowAction('creation', join([loc('LEGEND_CREATION_LABEL'), text(' '), f'GetCostString({SEED}.GetCreationCost(GetPlayer.Self))'])),
    RowAction('maintenance', join([loc('LEGEND_MAINTENANCE_LABEL'), text(' '),
                                   f"GetIntervalCostString({SEED}.GetMaintenanceCost(GetPlayer.Self), 'monthly')"])),
)


def seeds(key: str, model: str, kind: str, can: str, why: str, context: str | None = None) -> NestedRows:
    """Una semilla y sus líneas. Intro es su botón «más» (create_legend_round_button): abre la creación o dice qué falta."""
    create = Act(f"ToggleGameViewData('legend_creation', {kind}.Self)", enabled=f'GetPlayer.{can}({kind}.Self)',
                 reason=join([text('No disponible. '), f'GetPlayer.{why}({kind}.Self)']),
                 said=text('Creación de la leyenda: lectura pendiente.'))
    return NestedRows(key, model, join([f'{kind}.GetName(GetPlayer.Self)', text(', '), f'{SEED}.GetType.GetName', text(', '),
                                        f'{SEED}.GetQualityLevel']), NO_CHILDREN,
                      detail=join([f'{kind}.GetDescription(GetPlayer.Self)', text('. Intro: empezar esta leyenda')]), context=context,
                      action=create, numbered=False, actions=SEED_LINES, lazy=True, available=unfolded('seeds'))


SEED_COUNT = num(f'Add_int32(GetDataModelSize({SEEDS}), GetDataModelSize({TRIGGERED_SEEDS}))')
SEED_SEGMENTS = (
    header('seeds', loc('legend_tab_seeds'), SEED_COUNT),
    Scalar('seeds_empty', loc('LEGEND_SEEDS_EMPTY'),
           f"And({unfolded('seeds')}, And(IsDataModelEmpty({SEEDS}), IsDataModelEmpty({TRIGGERED_SEEDS})))"),
    seeds('seeds', SEEDS, SEED, 'CanCreateLegend', 'GetCanCreateLegendDesc'),
    seeds('triggered', TRIGGERED_SEEDS, TRIGGERED, 'CanCreateTriggeredLegend', 'GetCanCreateTriggeredLegendDesc', f'{TRIGGERED}.GetSeed'),
)

# --- las tres pestañas internas ---
NAMES = ('realm', 'distant', 'library')
TABS = tuple(Tab(name, exists(name), loc(f'legend_tab_{name}')) for name in NAMES)


def switches(tab: str) -> tuple[Scalar, ...]:
    """Las otras dos pestañas, como filas: el botón y su atajo nativo (sub_tab_1…3, Alt+1…3)."""
    def one(to: str) -> Scalar:
        clear = tuple(f"GetVariableSystem.Clear('{name}')" for name in NAMES if name != to)
        return Scalar(f'{tab}_to_{to}', join([loc(f'legend_tab_{to}'), text(f'. Intro o Alt+{NAMES.index(to) + 1}: cambiar a esta pestaña')]),
                      action=Act(f"GetVariableSystem.Set('{to}', 'true')", then=clear, reread=False))
    return tuple(one(to) for to in NAMES if to != tab)


FORMING_TITLE, COMPLETED_TITLE = text('Leyendas en formación'), text('Leyendas completadas')
# El cronista de la corte está al pie de la primera pestaña.
CHRONICLER = court_position_footer.Footer('chronicler', 'chronicler_court_position', SPEC.prefix, shown=exists('realm'))
LIBRARY = f'{W}.GetLibraryLegends'


def completed(key: str, model: str, empty: str | None) -> tuple:
    return section(key, COMPLETED_TITLE, model, empty, entries(key, model, unfolded(key)))


CATEGORIES = (
    Category('card', loc('LEGENDS_TITLE'), CARD),
    Category('realm', TABS[0].label, (
        *SEED_SEGMENTS,
        *section('realm_active', FORMING_TITLE, f'{W}.GetRealmActiveLegends', 'NO_REALM_ACTIVE_LEGENDS',
                 cards('realm_active', f'{W}.GetRealmActiveLegends')),
        *completed('realm_completed', f'{W}.GetRealmCompletedLegends', None),
        *CHRONICLER.segments(), *switches('realm')), tab='realm'),
    Category('distant', TABS[1].label, (
        *section('distant_active', FORMING_TITLE, f'{W}.GetDistantActiveLegends', 'NO_DISTANT_ACTIVE_LEGENDS',
                 cards('distant_active', f'{W}.GetDistantActiveLegends')),
        *completed('distant_completed', f'{W}.GetDistantCompletedLegends', 'NO_DISTANT_COMPLETED_LEGENDS'),
        *switches('distant')), tab='distant'),
    Category('library', TABS[2].label, (
        Scalar('library_empty', loc('LEGEND_LIBRARY_INSTRUCTION'), f'IsDataModelEmpty({LIBRARY})'),
        entries('library_legends', LIBRARY, YES), *switches('library')), tab='library'),
)
SHEET = Sheet(
    **sheet_options(SPEC), root=W, root_widget='aac_legends_sheet', identity='UIntToString(GetPlayer.GetID)',
    categories=CATEGORIES, tabs=TABS, fixed_count=1, notices=NOTICES, named=True)
FOLDS = ('seeds', 'realm_active', 'realm_completed', 'distant_active', 'distant_completed')
VARIABLES = (SHEET.variables() + (main_tab_sheet.seen(SHEET),) + tuple(flag(key) for key in FLAGS) + CHRONICLER.variables +
             tuple(name for reader in (FOCUS_READER, LIST_READER) for name in (
                 *list_text.names(f'{reader}_pr', PROMOTER_COLUMNS), *list_text.names(f'{reader}_mo', MODIFIER_COLUMNS))) +
             tuple(f'{SPEC.prefix}fold_{key}' for key in FOLDS))
MARKERS = (
    'text = "LEGENDS_TITLE"', f'datacontext = "[{W}.GetFocusedLegend]"', f'datacontext = "[{W}.GetFocusedLegend.GetLegend]"',
    f'visible = "[And( Not( {FOCUSED}.IsValid ), Not( {PROMOTED}.IsValid ) )]"', 'text = "PROMOTED_LEGEND_EMPTY_INSTRUCTION"',
    f'onclick = "[{W}.ClearFocusedLegend()]"', *(f"onclick = \"[GetVariableSystem.Set( '{name}', 'true' )]\"" for name in NAMES),
    f'datamodel = "[{W}.GetRealmActiveLegends]"', f'datamodel = "[{W}.GetRealmCompletedLegends]"',
    f'datamodel = "[{W}.GetDistantActiveLegends]"', f'datamodel = "[{W}.GetDistantCompletedLegends]"', f'datamodel = "[{LIBRARY}]"',
    f"onclick = \"[ToggleGameViewData( 'legend_chronicle', {ITEM}.GetLegend )]\"",
    f'onclick = "[{W}.SetFocusedLegend( {ITEM}.GetLegend.Self )]"', f'onrightclick = "[{ITEM}.GetLegend.PanCameraTo]"',
    'text = "LEGEND_HEADER_SUBTITLE"', 'text = "LEGEND_DURATION_COMPLETED"', 'text = "LEGEND_OWNER_DESCRIPTION"', 'text = "LEGEND_SPREAD"',
    f'datamodel = "[{PROMOTERS}]"', f'datamodel = "[{MODIFIERS}]"', 'text = "LEGEND_UPGRADE_COST"', 'text = "LEGEND_MAINTENANCE_COST"',
    f"visible = \"[And({L}.HasImpactModifiers( 'owner' ), Not( {L}.IsCompleted ))]\"",
    'datamodel = "[Character.GetLegendSeeds]"', 'datamodel = "[LocalPlayerCachedData.GetTriggeredLegendSeeds]"',
    f"onclick = \"[ToggleGameViewData( 'legend_creation', {SEED}.Self )]\"", f'enabled = "[Character.CanCreateLegend( {SEED}.Self )]"',
    f"onclick = \"[ToggleGameViewData( 'legend_creation', {TRIGGERED}.Self )]\"",
    f'enabled = "[Character.CanCreateTriggeredLegend( {TRIGGERED}.Self )]"', 'text = "LEGEND_CREATION_COST"',
    f"datacontext = \"[GetCourtPositionType( '{CHRONICLER.position}' )]\"",
    "visible = \"[And( GetVariableSystem.Exists( 'realm' ), CourtPositionType.IsShown( GetPlayer ) )]\"")


def adapt_window(source: str, session: str) -> str:
    block = main_tab_sheet.root_block(source, ROOT)
    extra = [(block.closing, block.closing, '\n' + focus_widgets(SHEET) + '\n' + CHRONICLER.readers(SHEET))]
    return main_tab_sheet.adapt_beating(source, SHEET, ROOT, MARKERS, session, extra)


def build(game: Path, hud: str, session: str, bindings: dict[str, str]) -> tuple[str, dict[str, str]]:
    court_position_footer.check(game)
    return main_tab_sheet.build(SHEET, SOURCE, adapt_window, game, hud, session, bindings, beating=True, fresh=True)


def contract() -> dict[str, object]:
    return main_tab_sheet.contract(SPEC, SHEET, tab_source="GetVariableSystem.Exists('realm' | 'distant' | 'library')", shortcuts={
        'open': 'Intro (sección: plegar; leyenda: elegirla y abrir su crónica; semilla: empezarla; cronista: su ficha o nombrarlo)',
        'show': 'Ctrl+Intro (leyenda: elegirla y llevar la cámara a su zona)',
        'subtabs': 'Alt+1, Alt+2 y Alt+3 (nativo): señorío, lejanas y biblioteca',
        'tabs': 'Ctrl+1 (Situaciones) y Ctrl+3 (Pestes), nativo; cada una con su hoja'})
