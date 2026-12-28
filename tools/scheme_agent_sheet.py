"""Invitar a un agente a una conjura (potential_agent_window) con el motor de hojas (0.16.0, AACSA1).

Se abre con Intro sobre un puesto vacío de una conjura en Intriga (SchemeItem.ShowPotentialAgents). El clic nativo en la fila
(CharacterListItem.OnClick('character')) lo invita en el acto: va con Ctrl+Intro, e Intro abre su ficha. Cada fila dice lo que
aportaría y si aceptaría, los dos datos propios de la ventana; Mayús+V, sus dos desgloses.
"""
from __future__ import annotations

from pathlib import Path

import campaign_sheets
import character_list
import character_list_controls as controls
import main_tab_sheet
from gui_expr import num
from sheet_engine import Act, Category, Scalar, Sheet, sheet_options
from shortcut_diagnostics import join

SPEC = campaign_sheets.spec('scheme_agent')
SOURCE = 'game/gui/window_intrigue_potential_scheme_agent.gui'
ROOT = 'potential_agent_window'
NOTICES = ('', 'open', 'category', 'native', 'nativekey')
W = 'PotentialAgentWindow'
LIST = f'{W}.GetListItems'
ITEM = 'CharacterListItem'
SLOT = f'{W}.GetAgentSlotType'
SELECTABLE = f'{ITEM}.IsSelectable'
FILTER_KEYS = ('hook_filter',)
INVITE = Act(f"{ITEM}.OnClick('character')", enabled=SELECTABLE, reason=f"{ITEM}.GetText( 'acceptance_desc' )",
             said=join(["'Invitando a '", 'Character.GetUINameNoTooltip']))
AGENTS = character_list.candidates(
    'agents', f'{LIST}.GetList',
    extra=join(["'aportación '", num(f"Abs_int32( {ITEM}.GetInt( 'contribution' ) )"), "', '", f"{ITEM}.GetText( 'acceptance' )",
                f"Select_CString({SELECTABLE}, '', ', no disponible')"]),
    more=join([f"{ITEM}.GetText( 'contribution_desc' )", "'. '", f"{ITEM}.GetText( 'acceptance_desc' )"]),
    person=True, ctrl=(INVITE,), available=f'Not({LIST}.IsBuildingList)')
TITLE = join(["'Elegir agente: '", f'{SLOT}.GetNameNoTooltip'])
CATEGORIES = (
    Category('agent', TITLE, (
        Scalar('title', join([TITLE, "'. Intro: ficha. Ctrl+Intro: invitar'"]), detail=f'{SLOT}.GetDesc'),
        AGENTS,
    ), empty="Localize('NO_CHARACTERS_TO_SELECT')"),
    Category('filters', "'Ordenar y filtrar'",
             (*controls.sorting(LIST), *controls.filters(LIST, FILTER_KEYS, SPEC.prefix), controls.reset_filters(LIST)),
             edges=True, reset=controls.reset_key(LIST)),
)
SHEET = Sheet(
    **sheet_options(SPEC), root=W, root_widget='aac_scheme_agent_sheet', identity=f'{SLOT}.GetNameNoTooltip',
    categories=CATEGORIES, tabs=(), fixed_count=2, notices=NOTICES, linked=True)
VARIABLES = SHEET.variables() + (controls.open_variable(SPEC.prefix),)
MARKERS = (f'datacontext = "[{W}.GetListItems]"', f'text = "[{W}.GetAgentSlotType.GetDesc]"', 'widget_character_list_item = {',
           "GetText( 'acceptance' )", "GetInt( 'contribution' )", *(f"GetFilter('{key}')" for key in FILTER_KEYS))


def adapt_window(source: str, session: str) -> str:
    return main_tab_sheet.adapt_dialog(source, SHEET, ROOT, MARKERS, session)


def build(game: Path, hud: str, session: str, bindings: dict[str, str]) -> tuple[str, dict[str, str]]:
    return main_tab_sheet.build(SHEET, SOURCE, adapt_window, game, hud, session, bindings)


def contract() -> dict[str, object]:
    return main_tab_sheet.contract(SPEC, SHEET, tab_source=None, shortcuts={
        'open': 'Intro (ficha del candidato)', 'confirm': 'Ctrl+Intro (invitar al candidato)', 'close': 'Escape (nativo)'})
