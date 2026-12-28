"""Lista de invitados de una actividad (activity_guest_list) con el motor de hojas (0.16.0, AACGU1).

Se abre con «Gestionar invitados» en las opciones del planificador y con Intro sobre un invitado de honor (la misma ventana
en modo «elegir a uno»). Orden: qué se hace aquí, el aviso de demasiados invitados, las categorías de invitados (Intro las
incluye o excluye), los invitados de honor (Intro cambia, Ctrl+Intro vacía) y la lista de invitados.

La fila de un invitado depende del estado de la ventana, y sus funciones también: eligiendo un invitado de honor, Intro lo
elige; planificando, dice los días de viaje, si aceptará y si puede no llegar a tiempo (Mayús+V: el desglose); en una actividad
en marcha, qué hace. Son variantes `lazy`: el planificador no existe en una actividad en marcha, ni el anfitrión al planificar.

El botón «Cerrar» hereda Intro y se cede. La lista de una actividad en marcha se lee si se abre, pero ninguna hoja la abre todavía.
"""
from __future__ import annotations

from pathlib import Path

import campaign_sheets
import character_list
import character_list_controls as controls
import main_tab_sheet
from gui_expr import num, whole
from sheet_engine import Act, Category, Rows, Scalar, Sheet, Variant, sheet_options
from shortcut_diagnostics import join

SPEC = campaign_sheets.spec('guests')
SOURCE = 'game/gui/window_activity_guest_list.gui'
ROOT = 'activity_guest_list'
NOTICES = ('', 'open', 'category', 'native', 'nativekey')
W = 'ActivityGuestListWindow'
LIST, TYPE = f'{W}.AccessList', f'{W}.GetActivityType'
ITEM = 'CharacterListItem'
NAME = 'Character.GetUINameNoTooltip'
PLANNING = f'{W}.IsFromPlanning'
CHOOSING = f'And({PLANNING}, {W}.IsSelectingSpecialGuest)'
INVITING = f'And({PLANNING}, Not({W}.IsSelectingSpecialGuest))'
FILTER_KEYS = ('adult_filter', 'age_filter', 'culture_filter', 'gender_filter', 'religion_filter', 'dynasty_filter', 'hostage_filter',
               'ruler_filter')
SG = 'ActivitySpecialGuest'
SG_TYPE = f'{SG}.GetType'
AUTO = f'{SG_TYPE}.HasAutoSelectCharacter'


def special_guests(key: str, model: str, available: str, effect: str, clearing: bool = True) -> Rows:
    """Los invitados de honor de una planificación (también en el planificador): elegir, cambiar o vaciar cada puesto.

    En el planificador Ctrl+Intro es avanzar de etapa: allí no se vacían (clearing=False).
    """
    title = f'{SG_TYPE}.GetNameForHost'
    about = join([f'{SG_TYPE}.GetDescriptionForHost', f"Select_CString(EqualTo_string({effect}, ''), '', Concatenate('. Por invitación: ', {effect}))"])
    choose = Act(f"OpenGameViewData( 'activity_guest_list', {SG}.AccessSelf )", reread=False)
    clear = Act(f'{SG}.ClearCharacter', enabled=f'And(Character.IsValid, Not({AUTO}))', reason="'Aquí no hay nadie que puedas quitar'",
                said="'Invitado de honor quitado'")
    return Rows(key, model, "''", context=f'{SG}.GetCharacter', available=available, lazy=True, ctrl=(clear,) if clearing else (), variants=(
        Variant(f'And(Character.IsValid, Not({AUTO}))', join([title, "': '", NAME, "'. Intro: cambiar. Ctrl+Intro: quitar'" if clearing else "'. Intro: cambiar'"]), about, choose),
        Variant(f'And(Character.IsValid, {AUTO})', join([title, "': '", NAME]), about),
        Variant('Not(Character.IsValid)', join([title, "': nadie'", f"Select_CString({SG_TYPE}.IsRequired, ', obligatorio', '')", "'. Intro: elegir'"]),
                about, choose)))


CHANCE = f'{W}.GetJoinChance( {ITEM}.Self )'
WILL = f"GreaterThan_CFixedPoint( {CHANCE}, '(CFixedPoint)0' )"
GUESTS = Rows('guests', f'{LIST}.GetList', "''", context=character_list.ROW_CONTEXT, available=f'Not({LIST}.IsBuildingList)', lazy=True, variants=(
    Variant(CHOOSING, join([character_list.text(), "'. Intro: elegir'"]), character_list.detail(),
            Act(f"{ITEM}.OnClick( 'select_special_guest' )", said=join(["'Elegido: '", NAME]))),
    Variant(INVITING, character_list.text(join([
        "'viaje de '", num(f'{W}.GetTravelTimeEstimation( {ITEM}.Self )'), "' días'", f"Select_CString({WILL}, ', aceptará', ', rechazará')",
        f"Select_CString({W}.MayNotArriveInTime( {ITEM}.Self ), ', puede que no llegue a tiempo', '')"])),
        join(["'Disposición a aceptar: '", whole(CHANCE), "'. '", f'{W}.GetJoinChanceBreakdown( {ITEM}.Self )', "'. '", character_list.detail()])),
    Variant(f'Not({PLANNING})', character_list.text("Character.GetActivityStateText( 'verb' )"), character_list.detail())))
RULE = 'ActivityGuestInviteRule'
ACTIVE = f'{W}.IsInviteRuleActive( OrderedActivityInviteRule.Self )'
RULES = Rows('rules', f'{TYPE}.GetGuestInviteRules', join([
    f'{RULE}.GetName', f"Select_CString({ACTIVE}, ', incluida', ', excluida')", f"Select_CString({RULE}.IsLocked, ', obligatoria', '')"]),
    f"Select_CString({RULE}.IsLocked, 'Invitación obligatoria: no se puede excluir de la actividad.', 'Invitación opcional: los excluidos no "
    "serán invitados, salvo que estén en otra categoría o vengan en el séquito de alguien.')",
    context='OrderedActivityInviteRule.GetRule',
    available=f"And({INVITING}, GreaterThan_int32(GetDataModelSize({TYPE}.GetGuestInviteRules), '(int32)1'))",
    action=Act(f'{W}.ToggleInviteFromRules( OrderedActivityInviteRule.Self )', enabled=f'Not( {RULE}.IsLocked )',
               reason="'Invitación obligatoria: no se puede excluir.'",
               said=join([f"Select_CString({ACTIVE}, 'Excluida: ', 'Incluida: ')", f'{RULE}.GetName'])))
CATEGORIES = (
    Category('guest_list', "'Invitados'", (
        Scalar('title', join(["'Invitados: '", f'{TYPE}.GetNameNoTooltip', "'. En la lista: '", num(f'{LIST}.NumberOfShownCharacters')]),
               detail=f"{TYPE}.GetLocalizedText( 'guest_help_text' )"),
        Scalar('choosing', join(["'Elige con Intro un invitado para el puesto de '", f'{W}.GetSelectingSpecialGuest.GetType.GetNameForHost']), CHOOSING,
               lazy=True),
        Scalar('too_many', join(["'Has invitado a más de '", num(f'{W}.GetMaxNumGuests'), "'. Alguno rechazará la invitación.'"]),
               f'And({PLANNING}, GreaterThan_int32( {LIST}.NumberOfShownCharacters, {W}.GetMaxNumGuests ))', lazy=True),
        Scalar('host', join(["'Anfitrión: '", NAME]), f'Not({PLANNING})', context=f'{W}.GetHost', lazy=True),
        Scalar('rules_label', "'Categorías de invitados. Intro: incluir o excluir'", RULES.available),
        RULES,
        special_guests('special', f'{W}.AccessSpecialGuests', INVITING, f'{W}.GetSpecialGuestOnInviteEffectDesc( {SG}.Self )'),
        Rows('special_ongoing', f'{W}.GetSpecialGuests', "''", context=f'{SG}.GetCharacter', available=f'Not({PLANNING})', lazy=True, variants=(
            Variant('Character.IsValid', join([f'{SG_TYPE}.GetNameIfHost( {W}.GetHost )', "': '", NAME]), f'{SG_TYPE}.GetDescriptionIfHost( {W}.GetHost )'),
            Variant('Not(Character.IsValid)', join([f'{SG_TYPE}.GetNameIfHost( {W}.GetHost )', "': nadie'"]),
                    f'{SG_TYPE}.GetDescriptionIfHost( {W}.GetHost )'))),
        Scalar('no_guests', "'Ningún invitado.'", f'And(Not({LIST}.IsBuildingList), Not({LIST}.HasItems))'),
        GUESTS,
        Scalar('close', "'Cerrar los invitados. Intro'", action=Act(f'{W}.Close', reread=False)),
    )),
    Category('filters', "'Ordenar y filtrar'",
             (*controls.sorting(LIST), *controls.filters(LIST, FILTER_KEYS, SPEC.prefix), controls.reset_filters(LIST)),
             edges=True, reset=controls.reset_key(LIST)),
)
SHEET = Sheet(
    **sheet_options(SPEC), root=W, root_widget='aac_guests_sheet',
    # Elegir un invitado de honor y gestionar la lista son la misma ventana: cada modo empieza por su encabezado.
    identity=join([f'{TYPE}.GetKey', f"Select_CString({CHOOSING}, '/elegir', '/lista')"]),
    categories=CATEGORIES, tabs=(), fixed_count=2, notices=NOTICES, ceded=((f'[{W}.Close]', 'text', 'CLOSE_LABEL'),), linked=True)
VARIABLES = SHEET.variables() + (controls.open_variable(SPEC.prefix),)
MARKERS = (f'datacontext = "[{W}.AccessList]"', f'datamodel = "[{TYPE.replace(W + ".Get", "")}.GetGuestInviteRules]"',
           f'onclick = "[{W}.ToggleInviteFromRules( OrderedActivityInviteRule.Self )]"', f'datamodel = "[{W}.AccessSpecialGuests]"',
           f"onclick = \"[{ITEM}.OnClick( 'select_special_guest' )]\"", f'onclick = "[{W}.Close]"')


def adapt_window(source: str, session: str) -> str:
    return main_tab_sheet.adapt_dialog(source, SHEET, ROOT, MARKERS, session)


def build(game: Path, hud: str, session: str, bindings: dict[str, str]) -> tuple[str, dict[str, str]]:
    return main_tab_sheet.build(SHEET, SOURCE, adapt_window, game, hud, session, bindings)


def contract() -> dict[str, object]:
    return main_tab_sheet.contract(SPEC, SHEET, tab_source=None, shortcuts={
        'open': 'Intro (incluir o excluir una categoría, elegir un invitado de honor)', 'confirm': 'Ctrl+Intro (vaciar el puesto de un invitado de honor)',
        'close': 'Escape (nativo) o Intro sobre «Cerrar»'})
