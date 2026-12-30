"""Registro de una actividad (activity_log) con el motor de hojas (0.23.0, AACLO1).

Se abre desde la ventana de la actividad, en curso o terminada. Una fila por entrada, en el orden del juego: título, fecha y lo
que pasó. Intro abre la ficha del protagonista de la entrada, que en la ventana es su retrato.
"""
from __future__ import annotations

from pathlib import Path

import campaign_sheets
import main_tab_sheet
from gui_expr import num
from sheet_engine import Act, Category, Rows, Scalar, Sheet, sheet_options
from shortcut_diagnostics import join

SPEC = campaign_sheets.spec('activity_log')
SOURCE = 'game/gui/window_activity_log.gui'
ROOT = 'activity_log'
NOTICES = ('', 'open', 'category', 'native', 'nativekey')
W = 'ActivityLogWindow'
A, ENTRY = f'{W}.GetActivity', 'ActivityLogEntry'
ENTRIES = f'{A}.GetLogEntries'
CATEGORIES = (
    Category('log', "'Registro'", (
        Scalar('title', join(["'Registro: '", f'{A}.GetShortNameNoTooltip', "'. Entradas: '", num(f'GetDataModelSize({ENTRIES})')])),
        Rows('entries', ENTRIES, join([f'{ENTRY}.GetTitle', "'. '", f'{ENTRY}.GetDate.GetString', "'. '", f'{ENTRY}.GetFullDescription']),
             join([f'{ENTRY}.GetTitle', "'. '", "Select_CString(Character.IsValid, Concatenate('Intro: ficha de ', Character.GetUINameNoTooltip), '')"]),
             context=f'{ENTRY}.GetCharacter', person=True, person_when='Character.IsValid'),
        Scalar('empty', "Localize('ACTIVITY_LOG_NO_ENTRIES')", f'IsDataModelEmpty({ENTRIES})'),
        Scalar('close', "'Cerrar el registro. Intro'", action=Act(f'{W}.Close', reread=False)),
    )),
)
SHEET = Sheet(
    **sheet_options(SPEC), root=W, root_widget='aac_activity_log_sheet', identity=f'UIntToString({A}.GetID)',
    categories=CATEGORIES, tabs=(), fixed_count=1, notices=NOTICES, valid=f'{A}.IsValid', linked=True)
VARIABLES = SHEET.variables()
MARKERS = (f'datacontext = "[{A}]"', 'datamodel = "[Activity.GetLogEntries]"', f'text = "[{ENTRY}.GetFullDescription]"',
           f'datacontext = "[{ENTRY}.GetCharacter]"', f'onclick = "[{W}.Close]"', 'text = "ACTIVITY_LOG_NO_ENTRIES"')


def adapt_window(source: str, session: str) -> str:
    return main_tab_sheet.adapt_dialog(source, SHEET, ROOT, MARKERS, session)


def build(game: Path, hud: str, session: str, bindings: dict[str, str]) -> tuple[str, dict[str, str]]:
    return main_tab_sheet.build(SHEET, SOURCE, adapt_window, game, hud, session, bindings)


def contract() -> dict[str, object]:
    return main_tab_sheet.contract(SPEC, SHEET, tab_source=None, shortcuts={
        'open': 'Intro (ficha del protagonista de la entrada)', 'close': 'Escape (nativo) o Intro sobre «Cerrar»'})
