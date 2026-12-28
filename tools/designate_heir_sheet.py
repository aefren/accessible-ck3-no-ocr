"""Nombrar heredero (designate_heir) con el motor de hojas (0.16.0, AACDH1).

Se abre con Intro sobre «Nombrar heredero» en Sucesión de Mi señorío (F2). Intro elige al hijo o familiar de la fila (el clic
nativo, CharacterListItem.OnClick('character')) y Ctrl+Intro lo nombra con el botón del juego, que hereda Intro
(button_primary) y lo cede mientras la hoja tiene el foco. El coste y el motivo de no poder nombrarlo son los de la ventana.
"""
from __future__ import annotations

from pathlib import Path

import campaign_sheets
import character_list
import character_list_controls as controls
import main_tab_sheet
from sheet_engine import Act, Category, Scalar, Sheet, sheet_options
from shortcut_diagnostics import join

SPEC = campaign_sheets.spec('designate_heir')
SOURCE = 'game/gui/window_succession_designate_heir.gui'
ROOT = 'designate_heir'
NOTICES = ('', 'open', 'category', 'native', 'nativekey')
W = 'DesignateHeirWindow'
LIST = f'{W}.GetHeirs'
CURRENT = 'IsDesignatedHeir(Character.Self)'
SELECTED = "CharacterListItem.GetBool( 'is_selected' )"
FILTER_KEYS = ('gender_filter', 'adult_filter', 'ruler_filter', 'health_filter', 'fertility_filter', 'religion_filter',
               'culture_filter')
CHOOSE = Act("CharacterListItem.OnClick('character')", enabled=f'Not({CURRENT})', reason="'Ya es tu heredero nombrado'",
             said=join(["'Elegido: '", 'Character.GetUINameNoTooltip']))
HEIRS = character_list.candidates(
    'heirs', f'{LIST}.GetList',
    extra=join([f"Select_CString({CURRENT}, 'heredero nombrado actual', '')", f"Select_CString({SELECTED}, 'elegido', '')"]),
    action=CHOOSE, available=f'Not({LIST}.IsBuildingList)')
DESIGNATE = Act(f'{W}.Designate', enabled=f'{W}.CanDesignate', reason=f'{W}.GetDesignateTooltip', said="'Nombrando heredero'")
LABEL = "Localize('DESIGNATE_HEIR_ENACT')"
CATEGORIES = (
    Category('heir', LABEL, (
        Scalar('title', join([LABEL, "'. Intro: elegir. Ctrl+Intro: nombrar al elegido'"])),
        HEIRS,
        Scalar('cost', f'{W}.GetCostDescription', f'Not(StringIsEmpty({W}.GetCostDescription))'),
        Scalar('confirm', join([LABEL, f"Select_CString({W}.CanDesignate, ': Ctrl+Intro', '. No disponible, Mayús+V lee el motivo')"]),
               detail=f'{W}.GetDesignateTooltip'),
    ), empty="Localize('NO_CHARACTERS_TO_SELECT')"),
    Category('filters', "'Ordenar y filtrar'",
             (*controls.sorting(LIST), *controls.filters(LIST, FILTER_KEYS, SPEC.prefix), controls.reset_filters(LIST)),
             edges=True, reset=controls.reset_key(LIST)),
)
SHEET = Sheet(
    **sheet_options(SPEC), root=W, root_widget='aac_designate_heir_sheet', identity='UIntToString(GetPlayer.GetID)',
    categories=CATEGORIES, tabs=(), fixed_count=2, notices=NOTICES, confirm=(DESIGNATE,), ceded=(f'[{W}.Designate]',), linked=True)
VARIABLES = SHEET.variables() + (controls.open_variable(SPEC.prefix),)
MARKERS = (f'datacontext = "[{W}.GetHeirs]"', f'onclick = "[{W}.Designate]"', f'enabled = "[{W}.CanDesignate]"',
           f'text = "[{W}.GetCostDescription]"', "GetBool( 'is_selected' )", *(f"GetFilter('{key}')" for key in FILTER_KEYS))


def adapt_window(source: str, session: str) -> str:
    return main_tab_sheet.adapt_dialog(source, SHEET, ROOT, MARKERS, session)


def build(game: Path, hud: str, session: str, bindings: dict[str, str]) -> tuple[str, dict[str, str]]:
    return main_tab_sheet.build(SHEET, SOURCE, adapt_window, game, hud, session, bindings)


def contract() -> dict[str, object]:
    return main_tab_sheet.contract(SPEC, SHEET, tab_source=None, shortcuts={
        'open': 'Intro (elegir)', 'confirm': 'Ctrl+Intro (nombrar al elegido; el botón nativo cede Intro)', 'close': 'Escape (nativo)'})
