"""Añadir un atributo a un galardón (accolade_attribute_selection_view) con el motor de hojas (0.19.0, AACAB1).

La abre «Añadir un atributo» en la ventana del galardón (accolade_sheet). Intro elige un atributo que el caballero cumpla y
Ctrl+Intro sobre «Añadir atributo» lo confirma, con la orden y las condiciones del botón nativo.
"""
from __future__ import annotations

from pathlib import Path

import campaign_sheets
import main_tab_sheet
from knights_sheet import loc, when
from sheet_engine import Act, Category, Rows, Scalar, Sheet, sheet_options
from shortcut_diagnostics import join

SPEC = campaign_sheets.spec('accolade_attribute')
SOURCE = 'game/gui/window_accolade_attribute_selection.gui'
ROOT = 'accolade_attribute_selection_view'
NOTICES = ('', 'open', 'category', 'native', 'nativekey')
W = 'AccoladeAttributeSelectionView'
A, PICKED = f'{W}.GetAccolade', f'{W}.GetSelectedType'
T = 'AccoladeType'
HAS_PICKED = f'{PICKED}.IsValid'
MISSING = f'{T}.GetKnightValidForAccoladeTypeDesc(Accolade.Self)'
VALID = f'StringIsEmpty( {MISSING} )'
NO_POINTS = "LessThan_int32(Accolade.GetAvailableLevelUpPoints, '(int32)1' )"
WARNING = "'El caballero no tiene atributos por gastar. '"
CAN_CONFIRM = f'IsValidCommand( Accolade.MakeAddAccoladeTypeCommand( {PICKED} ) )'
CONFIRM = Act(f'{W}.ConfirmSelection', enabled=CAN_CONFIRM, reason=join([when(NO_POINTS, WARNING), MISSING]),
              said=join(["'Añadiendo el atributo '", f'{T}.GetNameNoTooltip']))
CATEGORIES = (Category('attributes', "'Añadir atributo'", (
    Scalar('title', join(["'Añadir un atributo a '", f'{A}.GetNameNoTooltip', "'. Intro: elegir'"])),
    Rows('attribute_rows', f'{W}.GetOtherAttributes',
         join([f'{T}.GetNameNoTooltip', f"Select_CString(ObjectsEqual( {T}.Self, {PICKED} ), ', elegido', '')",
               f"Select_CString({VALID}, '', ', no disponible')"]),
         join([when(NO_POINTS, WARNING), MISSING, f"Select_CString({VALID}, '', '. ')", f'{T}.BuildEffects']), context=A,
         action=Act(f'{W}.OnClick( {T}.Self )', enabled=VALID, reason=MISSING, said=join(["'Elegido: '", f'{T}.GetNameNoTooltip']))),
    Scalar('confirm', join([loc('ACCOLADE_ATTRIBUTE_SELECTION_CONFIRM'), "' '", f'{T}.GetNameNoTooltip',
                            f"Select_CString({CAN_CONFIRM}, ': Ctrl+Intro', ', no disponible. Mayús+V lee el motivo')"]), HAS_PICKED,
           join([when(NO_POINTS, WARNING), MISSING]), context=(A, PICKED), lazy=True, ctrl=(CONFIRM,)),
    Scalar('confirm_none', join([loc('ACCOLADE_ATTRIBUTE_SELECTION_CONFIRM'), "': elige antes un atributo'"]), f'Not({HAS_PICKED})'),
    Scalar('close', join([loc('CLOSE_LABEL'), "'. Intro'"]), action=Act(f'{W}.Close', reread=False)),
)),)
SHEET = Sheet(
    **sheet_options(SPEC), root=W, root_widget='aac_accolade_attribute_sheet', identity=f'UIntToString({A}.GetID)',
    categories=CATEGORIES, tabs=(), fixed_count=1, notices=NOTICES, linked=True, valid=f'{A}.IsValid')
VARIABLES = SHEET.variables()
MARKERS = (f'datacontext = "[{W}.GetAccolade]"', f'datamodel = "[{W}.GetOtherAttributes]"',
           f'onclick = "[{W}.OnClick( AccoladeType.Self )]"', f'onclick = "[{W}.ConfirmSelection]"', f'enabled = "[{CAN_CONFIRM}]"')


def adapt_window(source: str, session: str) -> str:
    return main_tab_sheet.adapt_dialog(source, SHEET, ROOT, MARKERS, session)


def build(game: Path, hud: str, session: str, bindings: dict[str, str]) -> tuple[str, dict[str, str]]:
    return main_tab_sheet.build(SHEET, SOURCE, adapt_window, game, hud, session, bindings)


def contract() -> dict[str, object]:
    return main_tab_sheet.contract(SPEC, SHEET, tab_source=None, shortcuts={
        'open': 'Intro (elegir un atributo; cerrar)', 'confirm': 'Ctrl+Intro (añadir el atributo elegido)', 'close': 'Escape (nativo)'})
