"""Las tres ventanas de una jurisdicción tributaria con el motor de hojas (0.16.0, AACTC1).

Nombrar recaudador, decreto fiscal y contribuyentes: solo se abren desde la hoja de jurisdicciones (tax_sheet), de una en una.
Una hoja con una variante por ventana (main_tab_sheet.build_windows). Las variables son la unión de las tres variantes, porque
los filtros y los desgloses solo existen en alguna.

- Nombrar (window_appoint_tax_collector): Intro elige y Ctrl+Intro nombra; con uno elegido se leen los cambios de límite,
  oro y levas, solo entonces (`lazy`). Despedir sin sustituir se hace desde la lista de jurisdicciones.
- Decreto (window_tax_slot_obligations): Intro elige el decreto y Ctrl+Intro lo aplica y cierra, como el botón nativo.
- Contribuyentes (window_tax_slot_vassals): dos categorías, los actuales y los que se pueden asignar, sin depender de la
  pestaña visible; Intro marca o desmarca y Ctrl+Intro quita o asigna a los marcados de la categoría en la que estás.
  Ctrl+1 y Ctrl+2 (nativas) cambian de pestaña y la hoja va a su categoría. La ventana tiene dos botones primarios: se
  ceden los dos.

Los botones nativos heredan Intro y se ceden. Sin lectura: window_tax_slot_assign_vassal (asignar un vasallo desde su propia
lista); aquí se hace lo mismo. Apertura: solo la ventana del decreto tiene su par de _show y _hide; las otras, por latido.
"""
from __future__ import annotations

from pathlib import Path

import campaign_sheets
import character_list
import character_list_controls as controls
import main_tab_sheet
from gui_expr import balance, num, signed, whole
from sheet_engine import Act, Category, NestedRows, Rows, Scalar, Sheet, sheet_options
from shortcut_diagnostics import join

SPEC = campaign_sheets.spec('tax_slot')
NOTICES = ('', 'open', 'category', 'native', 'nativekey')
APPOINT, DECREE, VASSALS = 'AppointTaxCollectorWindow', 'TaxSlotObligationsWindow', 'TaxSlotVassalWindow'
NAME = 'Character.GetUINameNoTooltip'
ITEM = 'CharacterListItem'
PEOPLE_FILTERS = ('religion_filter', 'culture_filter', 'dynasty_filter', 'dynasty_house_filter')


class TaxSlotSheet(Sheet):
    """Variante de una ventana: declara las variables de las tres (el HUD y el contrato son comunes)."""

    def variables(self) -> tuple[str, ...]:
        return tuple(dict.fromkeys(name for v in VARIANTS for name in Sheet.variables(v))) + (controls.open_variable(SPEC.prefix),)


def sheet(window: str, key: str, categories: tuple[Category, ...], **options) -> TaxSlotSheet:
    return TaxSlotSheet(
        **sheet_options(SPEC), root=window, root_widget='aac_tax_slot_sheet',
        identity=join([f"'{key}/'", f'UIntToString({window}.GetTaxSlot.GetID)']), categories=categories, tabs=(),
        fixed_count=len(categories), notices=NOTICES, linked=True, **options)


def filters(key: str, label: str, model: str, keys: tuple[str, ...]) -> Category:
    return Category(key, label, (*controls.sorting(model), *controls.filters(model, keys, SPEC.prefix), controls.reset_filters(model)),
                    edges=True, reset=controls.reset_key(model))


def after(value: str) -> str:
    return f"Select_CString(EqualTo_string({value}, ''), '', Concatenate('. ', {value}))"


# --- nombrar recaudador ---
SLOT = f'{APPOINT}.GetTaxSlot'
CURRENT, SELECTED = f'{APPOINT}.GetTaxCollector', f'{APPOINT}.GetSelectedCharacter'
HAS_CURRENT, HAS_SELECTED = f'{APPOINT}.HasTaxCollector', f'{APPOINT}.HasSelectedCharacter'
COLLECTORS = f'{APPOINT}.GetPotentialTaxCollectors'
APTITUDE = f'{SLOT}.GetTaxSlotType.GetTaxCollectorAptitudeTextFor(Character.Self)'


def signed_whole(value: str) -> str:
    return join([f"Select_CString(GreaterThan_CFixedPoint({value}, '(CFixedPoint)0'), '+', '')", whole(value)])


def change(key: str, label: str, getter: str, number) -> Scalar:
    """TAX_COLLECTOR_VALUE_CHANGE: el valor con el elegido y, si cambia, la diferencia con el actual."""
    source = f'{APPOINT}.{getter}'
    now, was = f'{source}.GetBreakdown', f'{source}.GetForCurrentCollector'
    difference = f'Subtract_CFixedPoint( {now}.GetFixedPointValue, {was} )'
    return Scalar(key, join([f"'{label}: '", f'{now}.GetValue',
                             f"Select_CString(NotEqualTo_CFixedPoint( {now}.GetFixedPointValue, {was} ), Concatenate(', cambio ', {number(difference)}), '')"]),
                  HAS_SELECTED, lazy=True)


APPOINT_ACT = Act(f'{APPOINT}.AppointCharacter', enabled=HAS_SELECTED, reason="'Elige antes un personaje con Intro.'",
                  said="'Nombrando recaudador'")
FILTERS_LABEL = "'Ordenar y filtrar'"
APPOINT_SHEET = sheet(APPOINT, 'appoint', (
    Category('tax_slot', join([f"Select_CString({HAS_CURRENT}, 'Sustituir al recaudador de ', 'Nombrar recaudador de ')", f'{SLOT}.GetName']), (
        Scalar('title', join([f"Select_CString({HAS_CURRENT}, 'Sustituir al recaudador de ', 'Nombrar recaudador de ')", f'{SLOT}.GetName',
                              "'. Contribuyentes: '", num(f'{SLOT}.GetTaxedVassalsAmount'), "' de '", num(f'{SLOT}.GetVassalLimit'),
                              "'. Intro: elegir'"]), detail=f'{SLOT}.GetVassalLimitDesc'),
        Scalar('current', join(["'Recaudador actual: '", NAME, "', aptitud '", APTITUDE]), HAS_CURRENT,
               f'{SLOT}.GetOnFireTaxCollectorDesc', context=CURRENT, lazy=True),
        NestedRows('collectors', f'{COLLECTORS}.GetList', character_list.text(join([
            "'aptitud '", APTITUDE, f"Select_CString({APPOINT}.IsCharacterSelected({ITEM}.Self), ', elegido', '')",
            f"Select_CString({ITEM}.IsSelectable, '', ', no disponible')"])), None, detail=character_list.detail(),
            context=character_list.ROW_CONTEXT, available=f'Not({COLLECTORS}.IsBuildingList)', numbered=False, lazy=True,
            visible=f'Not( {APPOINT}.IsCurrentTaxCollector( Character.Self ) )',
            action=Act(f"{ITEM}.OnClick('character')", enabled=f'{ITEM}.IsSelectable', reason=f'{ITEM}.GetUnselectableReason',
                       said=join(["'Elegido: '", NAME]))),
        Scalar('chosen', join(["'Elegido: '", NAME, "', aptitud '", APTITUDE]), HAS_SELECTED, context=SELECTED, lazy=True),
        Scalar('replaces', join(["'Despedirás a '", NAME, after(f'{SLOT}.GetOnFireTaxCollectorDesc')]), f'And({HAS_CURRENT}, {HAS_SELECTED})',
               context=CURRENT, lazy=True),
        change('limit', 'Límite de contribuyentes', 'GetTaxpayerLimitChange', signed_whole),
        change('gold', 'Oro', 'GetTaxChange', balance),
        change('levies', 'Levas', 'GetLevyChange', signed_whole),
        Scalar('confirm', f"Select_CString({HAS_SELECTED}, 'Nombrar al elegido: Ctrl+Intro', 'Elige antes un personaje con Intro.')"),
    ), empty="Localize('NO_CHARACTERS_TO_SELECT')"),
    filters('filters', FILTERS_LABEL, COLLECTORS, (*PEOPLE_FILTERS, 'ruler_filter')),
), confirm=(APPOINT_ACT,), ceded=(f'[{APPOINT}.AppointCharacter]',))

# --- decreto fiscal ---
OB = 'TaxSlotObligation'
CHANGED = f'{DECREE}.HasObligationChanges'
CAN_SELECT = f'{DECREE}.CanSelectObligation( {OB}.Self )'
WARNING = join([after(f'{DECREE}.CanSelectObligationDesc( {OB}.Self )'), after(f'{DECREE}.GetInvalidVassalsForObligationDesc( {OB}.Self )')])
APPLY = Act(f'{DECREE}.ApplyChanges', enabled=f'{DECREE}.CanApplyObligationChanges', reason="'Elige antes un decreto distinto del actual.'",
            then=(f'{DECREE}.Close',), said="'Decreto cambiado'")
DECREE_SHEET = sheet(DECREE, 'decree', (
    Category('tax_slot', join(["'Decreto fiscal de '", f'{DECREE}.GetTaxSlot.GetName']), (
        Scalar('title', join(["'Decreto fiscal de '", f'{DECREE}.GetTaxSlot.GetName', "'. Intro: elegir. Ctrl+Intro: aplicar'"])),
        Rows('decrees', f'{DECREE}.GetObligations',
             join([f'{OB}.GetNameNoTooltip', f"Select_CString(IsCurrentTaxObligation( {OB}.Self ), ', actual', '')",
                   f"Select_CString(IsSelectedTaxObligation( {OB}.Self ), ', elegido', '')", f"Select_CString({CAN_SELECT}, '', ', no disponible')",
                   after(f'{OB}.GetEffectText')]),
             join([f'{OB}.GetFlavorDesc', WARNING]),
             action=Act(f'{DECREE}.SelectObligation( {OB}.Self )', enabled=CAN_SELECT, reason=f'{DECREE}.CanSelectObligationDesc( {OB}.Self )',
                        said=join(["'Elegido: '", f'{OB}.GetNameNoTooltip']))),
        Scalar('now', join(["'Ahora: oro '", f'{DECREE}.GetCurrentTaxBreakdown.GetValue', "', levas '", f'{DECREE}.GetCurrentLevyBreakdown.GetValue'])),
        Scalar('preview', join(["'Con el decreto elegido: oro '", f'{DECREE}.GetPreviewTaxBreakdown.GetValue', "', levas '",
                                f'{DECREE}.GetPreviewLevyBreakdown.GetValue']), CHANGED, lazy=True),
        Scalar('confirm', f"Select_CString({DECREE}.CanApplyObligationChanges, 'Aplicar el decreto elegido: Ctrl+Intro', "
                          "'Elige antes un decreto distinto del actual.')"),
    )),
), confirm=(APPLY,), ceded=(f'[{DECREE}.ApplyChanges]',))

# --- contribuyentes ---
CHANGE = 'TaxSlotVassalChange'
VSLOT = f'{VASSALS}.GetTaxSlot'
TAB = "GetVariableSystem.HasValue( 'tax_slot_vassal_tab', 'assign_vassals' )"
PEOPLE = {'Assigned': f'{VASSALS}.AccessAssignedVassals', 'Unassigned': f'{VASSALS}.AccessUnassignedVassals'}


def marked(kind: str) -> str:
    return f'DataModelHasItems( {PEOPLE[kind]}.GetSelectedCharacters )'


def vassals(kind: str, extra: str) -> tuple:
    """Lista de una pestaña: marcar todos, quitar las marcas y las filas (Intro marca o desmarca y relee la fila)."""
    key, owner, model = kind.lower(), f'{kind}VassalList', f'{PEOPLE[kind]}Base'
    count = num(f'GetDataModelSize( {PEOPLE[kind]}.GetSelectedCharacters )')
    return (
        Rows(f'{key}_rows', f'{model}.GetList', character_list.text(join([
            extra, f"Select_CString({owner}.IsCharacterSelected( {ITEM}.Self ), ', marcado', '')",
            f"Select_CString({ITEM}.IsSelectable, '', ', no disponible')"])), character_list.detail(f"{ITEM}.GetText('tooltip')"),
             context=(PEOPLE[kind], character_list.ROW_CONTEXT), available=f'Not({model}.IsBuildingList)',
             action=Act(f"{ITEM}.OnClick('character')", enabled=f'{ITEM}.IsSelectable', reason=f"{ITEM}.GetText('tooltip')")),
        Scalar(f'{key}_all', "'Marcar todos. Intro'", context=PEOPLE[kind], action=Act(f'{owner}.SelectAllCharacters', said="'Todos marcados'")),
        Scalar(f'{key}_clear', join(["'Quitar las marcas. Intro. Marcados: '", count]), marked(kind), context=PEOPLE[kind],
               action=Act(f'{owner}.ClearSelectedCharacters', said="'Marcas quitadas'")),
    )


def effects(key: str, kind: str, getter: str, gold: str, levies: str) -> Scalar:
    return Scalar(key, join(["'La jurisdicción tras el cambio: oro '", f'{CHANGE}.GetTaxBreakdown.GetValue', "' ('", balance(gold), "'), levas '",
                             f'{CHANGE}.GetLeviesBreakdown.GetValue', "' ('", signed(levies), "')'"]), marked(kind),
                  context=f'{VASSALS}.{getter}', lazy=True)


def here(category: str) -> str:
    return f"GetVariableSystem.HasValue('{SPEC.prefix}cat', '{category}')"


REMOVE = Act(f'{VASSALS}.RemoveVassals', enabled=f"And({here('tax_slot')}, {marked('Assigned')})",
             reason="'Marca antes algún vasallo con Intro.'", said="'Quitando a los marcados'")
ASSIGN = Act(f'{VASSALS}.AssignVassals', enabled=f"And(Not({here('tax_slot')}), {marked('Unassigned')})", said="'Asignando a los marcados'")
VASSAL_SHEET = sheet(VASSALS, 'vassals', (
    Category('tax_slot', join(["'Contribuyentes de '", f'{VSLOT}.GetName']), (
        Scalar('title', join(["'Contribuyentes de '", f'{VSLOT}.GetName', "': '", num(f'{VSLOT}.GetTaxedVassalsAmount'), "' de '",
                              num(f'{VSLOT}.GetVassalLimit'), "'. Intro: marcar. Av Pág: asignar otros'"]), detail=f'{VSLOT}.GetVassalLimitDesc'),
        *vassals('Assigned', join(["'oro '", balance(f'AssignedVassalList.GetTaxContribution( {ITEM}.Self )'), "', levas '",
                                   signed_whole(f'AssignedVassalList.GetLevyContribution( {ITEM}.Self )')])),
        effects('remove_effects', 'Assigned', 'GetRemoveChanges', f'Negate_CFixedPoint( {CHANGE}.GetTaxChange )',
                f'Negate_int32( {CHANGE}.GetLeviesChange )'),
        Scalar('confirm', f"Select_CString({marked('Assigned')}, 'Quitar a los marcados: Ctrl+Intro', 'Marca con Intro a los que quieras quitar.')"),
    )),
    Category('assign', "'Asignar contribuyentes'", (
        Scalar('assign_title', "'Vasallos que puedes asignar. Intro: marcar'"),
        *vassals('Unassigned', join([f'{VASSALS}.GetTaxSlotStatusForCharacter( {ITEM}.GetCharacter )', "', oro imponible '",
                                     balance(f'UnassignedVassalList.GetTaxableIncome( {ITEM}.Self )'), "', levas '",
                                     whole(f'UnassignedVassalList.GetLevies( {ITEM}.Self )')])),
        effects('assign_effects', 'Unassigned', 'GetAssignChanges', f'{CHANGE}.GetTaxChange', f'{CHANGE}.GetLeviesChange'),
        Scalar('assign_confirm', f"Select_CString({marked('Unassigned')}, 'Asignar a los marcados: Ctrl+Intro', 'Marca con Intro a los que quieras asignar.')"),
    )),
    filters('filters', "'Ordenar y filtrar los vasallos que puedes asignar'", f'{VASSALS}.AccessUnassignedVassalsBase', PEOPLE_FILTERS),
), confirm=(REMOVE, ASSIGN), ceded=(f'[{VASSALS}.RemoveVassals]', f'[{VASSALS}.AssignVassals]'),
    jumps=(("GetVariableSystem.Get( 'tax_slot_vassal_tab' )", f"Select_CString({TAB}, 'assign_title', 'title')",
            f"Select_CString({TAB}, 'assign', 'tax_slot')"),))

VARIANTS = (APPOINT_SHEET, DECREE_SHEET, VASSAL_SHEET)
SHEET = APPOINT_SHEET
VARIABLES = SHEET.variables() + (main_tab_sheet.seen(SHEET),)
WINDOWS = (
    ('game/gui/window_appoint_tax_collector.gui', 'window_appoint_tax_collector',
     (f'datacontext = "[{COLLECTORS}]"', f'onclick = "[{APPOINT}.AppointCharacter]"', f'enabled = "[{HAS_SELECTED}]"',
      f'datacontext = "[{APPOINT}.GetTaxChange]"', f'{APPOINT}.IsCurrentTaxCollector( Character.Self )'), APPOINT_SHEET, False),
    ('game/gui/window_tax_slot_obligations.gui', 'window_tax_slot_obligations',
     (f'datamodel = "[{DECREE}.GetObligations]"', f'onclick = "[{DECREE}.SelectObligation( {OB}.Self )]"',
      f'onclick = "[{DECREE}.ApplyChanges]"', f'enabled = "[{DECREE}.CanApplyObligationChanges]"'), DECREE_SHEET),
    ('game/gui/window_tax_slot_vassals.gui', 'window_tax_slot_vassals',
     (f'datacontext = "[{VASSALS}.AccessAssignedVassalsBase]"', f'datacontext = "[{VASSALS}.AccessUnassignedVassalsBase]"',
      f'onclick = "[{VASSALS}.RemoveVassals]"', f'onclick = "[{VASSALS}.AssignVassals]"',
      "GetVariableSystem.Set( 'tax_slot_vassal_tab', 'assign_vassals' )"), VASSAL_SHEET, False),
)
SOURCE = WINDOWS[0][0]


def build(game: Path, hud: str, session: str, bindings: dict[str, str]) -> tuple[str, dict[str, str]]:
    return main_tab_sheet.build_windows(SHEET, WINDOWS, game, hud, session, bindings, fresh=True)


def contract() -> dict[str, object]:
    result = main_tab_sheet.contract(SPEC, SHEET, tab_source=None, shortcuts={
        'open': 'Intro (elegir recaudador o decreto; marcar o desmarcar un vasallo)',
        'confirm': 'Ctrl+Intro (nombrar, aplicar el decreto, quitar o asignar a los marcados)',
        'tabs': 'Ctrl+1 y Ctrl+2 (nativas, en Contribuyentes)', 'close': 'Escape (nativo, vuelve a las jurisdicciones)'})
    # La compañera rechaza una categoría ajena al contrato: van las de las tres variantes.
    result['categories'] = {c.key: 'fixed' for v in VARIANTS for c in v.categories}
    return result
