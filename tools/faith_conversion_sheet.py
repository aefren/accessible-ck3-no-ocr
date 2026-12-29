"""Convertirse a otra fe o a otro rito (faith_conversion_window, window_faith_conversion.gui) con el motor de hojas (0.21.0, AACFC1).

Se abre desde Acciones de la hoja de la fe, con el rito que se está viendo (el botón nativo «Convertir a fe» o «Convertir a rito»).
Dos categorías: la conversión (a qué, coste, tolerancia de la fe que se deja, quién se convierte contigo y tu conocimiento) y los
vasallos y subordinados, con lo dispuestos que están; Mayús+V da el desglose.

Convertirse es inmediato y no se puede deshacer: el juego no pide confirmación (no hay textos de confirmación para esta ventana, a
diferencia de personalizar un título), así que va con Ctrl+Intro desde cualquier fila, y el botón nativo cede su Intro. Sin poder
convertirse se dice el motivo del juego (GetConversionBlockers).
Intro sobre un vasallo no abre su ficha: quedaría debajo de esta ventana y de la de la fe, sin lectura.
Apertura por latido: la raíz no tiene _show ni _hide propios. Sus cuatro datacontext (Faith, Rite…) valen para la hoja, que va dentro.
"""
from __future__ import annotations

from pathlib import Path

import campaign_sheets
import character_list
import main_tab_sheet
from gui_expr import num, whole
from interaction_parts import optional
from sheet_engine import Act, Category, Rows, Scalar, Sheet, sheet_options
from shortcut_diagnostics import join

SPEC = campaign_sheets.spec('faith_conversion')
SOURCE = 'game/gui/window_faith_conversion.gui'
ROOT = 'faith_conversion_window'
NOTICES = ('', 'open', 'category', 'native', 'nativekey')
W, V = 'FaithConversionWindow', 'VassalConversionWindow'
FAITH, RITE = f'{W}.GetFaith', f'{W}.GetRite'
SAME = f'ObjectsEqual({FAITH}, GetPlayer.GetFaith)'
CAN = f'{W}.CanConvertFaithAndRite'
CONVERT = f'{W}.ConvertFaithAndRite'
BLOCKERS = f'{W}.GetConversionBlockers'
MISSING = f'{W}.CalcPietyMissing'
LIST = f'{V}.GetVassalList'
VASSALS, SUBORDINATES = f'{V}.GetNumberOfVassals', f'{V}.GetNumberOfSubordinates'
SOME = f"Or(GreaterThan_int32({VASSALS}, '(int32)0'), GreaterThan_int32({SUBORDINATES}, '(int32)0'))"
# CONVERT_FAITH_WINDOW_RITE_DESC y CONVERT_FAITH_WINDOW_FAITH_DESC.
TARGET = f"Select_CString({SAME}, Concatenate('Convertirse al rito: ', {RITE}.GetName), Concatenate('Convertirse a la fe: ', {FAITH}.GetName))"
MANDALA = "And(Not({}.HasDoctrineByKey( 'doctrine_polytheist' )), GetPlayer.GetGovernment.HasGovernmentFlag( 'government_is_mandala' ))".format(FAITH)
KNOWLEDGE = "GuiScope.SetRoot( GetPlayer.MakeScope ).AddScope( 'rite', Rite.MakeScope ).ScriptValue( 'pam_knows_rite_level' )"
MANDALA_TEXT = "'Atención: convertirte a una fe monoteísta te hará abandonar la forma de gobierno mandala'"


def converts(number: str, total: str, noun: str) -> str:
    """RITE_CREATION_VIEW_CONFIRM_ADOPTION_VASSAL_COUNT: «3 de 5 vasallos se convertirán», solo si hay alguno."""
    return optional(f"GreaterThan_int32({total}, '(int32)0')",
                    join(["'. '", num(number), "' de '", num(total), f"' {noun} se convertirán'"]))


# RITE_CREATION_VASSAL_RELATION: «vasallo de X» o «subordinado de X», por el índice que lleva la fila del juego.
INDEX = 'CharacterListItem.GetIndex'
BOND = join([f"Select_CString({V}.IsSubordinateConversion( {INDEX} ), 'subordinado de ', 'vasallo de ')",
             f'{V}.GetConversionActor( {INDEX} ).GetTitledFirstName', "'. '", "CharacterListItem.GetText( 'acceptance' )"])
CATEGORIES = (
    Category('conversion', TARGET, (
        Scalar('target', join([TARGET, f"Select_CString({CAN}, '. Ctrl+Intro: convertirse', Concatenate('. No disponible: ', {BLOCKERS}))"]),
               detail=BLOCKERS),
        # GetLocalPlayerPietyTextIcon es un icono: se dice con palabras.
        Scalar('cost', join(["'Coste total: '", num(f'{W}.CalcPietyCost'), "' de piedad'",
                             optional(f"GreaterThan_int32({MISSING}, '(int32)0')", join(["'. Te faltan '", num(MISSING), "' de piedad'"]))]),
               detail=f'{W}.GetPietyCostDesc'),
        Scalar('tolerance', join(["'Tu antigua fe te considerará '", f'GetHostilityLevelName( {W}.GetHostilityLevel )'])),
        Scalar('adoption', join(["'Se convierten contigo tu sacerdote del reino y tu familia cercana'",
                                 converts(f'{V}.GetNumberOfVassalsToConvert', VASSALS, 'vasallos'),
                                 converts(f'{V}.GetNumberOfSubordinatesToConvert', SUBORDINATES, 'subordinados')])),
        Scalar('knowledge', join(["'Tu conocimiento de sus preceptos: '", whole(f"Multiply_CFixedPoint({KNOWLEDGE}, '(CFixedPoint)100')"), "'%'"]),
               'GetPlayer.IsValid', lazy=True),
        Scalar('mandala', MANDALA_TEXT, MANDALA),
    )),
    Category('vassals', "'Vasallos y subordinados'", (
        Rows('conversion_vassals', f'{LIST}.GetList', character_list.text(BOND),
             character_list.detail("CharacterListItem.GetText( 'acceptance_desc' )"), context=character_list.ROW_CONTEXT, available=SOME),
    ), empty="'Sin vasallos ni subordinados que convertir.'"),
)
SHEET = Sheet(
    **sheet_options(SPEC), root=W, root_widget='aac_faith_conversion_sheet', identity=join([f'{FAITH}.GetNameNoTooltip', "'/'", f'{RITE}.GetNameNoTooltip']),
    categories=CATEGORIES, tabs=(), fixed_count=len(CATEGORIES), notices=NOTICES, section_edges=True,
    confirm=(Act(CONVERT, enabled=CAN, reason=BLOCKERS, said=TARGET, reread=False),), ceded=(f'[{CONVERT}]',))
VARIABLES = SHEET.variables() + (main_tab_sheet.seen(SHEET),)
MARKERS = (f'datacontext = "[{W}.GetVassalConversionWindow]"', f'datacontext = "[{FAITH}]"', f'datacontext = "[{RITE}]"',
           f'onclick = "[{W}.Close]"', f'onclick = "[{CONVERT}]"', f'enabled = "[{CAN}]"', 'text = "FAITH_CONVERSION_TOTAL_COST"',
           'text = "FAITH_CONVERSION_TOLERANCE_TEXT"', 'vassal_conversion_preview = {', KNOWLEDGE)


def adapt_window(source: str, session: str) -> str:
    return main_tab_sheet.adapt_beating(source, SHEET, ROOT, MARKERS, session, states=False)


def build(game: Path, hud: str, session: str, bindings: dict[str, str]) -> tuple[str, dict[str, str]]:
    return main_tab_sheet.build(SHEET, SOURCE, adapt_window, game, hud, session, bindings, beating=True, fresh=True)


def contract() -> dict[str, object]:
    return main_tab_sheet.contract(SPEC, SHEET, tab_source=None, shortcuts={
        'open': 'Intro en la hoja de la fe sobre «Convertirse» (Acciones)',
        'confirm': 'Ctrl+Intro (convertirse, sin confirmación del juego; el botón nativo cede Intro)', 'close': 'Escape (nativo)'})
