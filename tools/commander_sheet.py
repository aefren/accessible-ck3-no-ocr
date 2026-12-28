"""Elegir comandante de un ejército (select_commander_window) con el motor de hojas (0.16.0, AACSC1).

Se abre con Intro sobre «Cambiar comandante» en la hoja del ejército (ArmyWindow.ShowCommanders, el botón nativo). La ventana
no tiene botón de confirmar: el clic en la fila (CharacterListItem.OnClick('character')) nombra al comandante en el acto.
Por eso Ctrl+Intro nombra e Intro abre la ficha del candidato, como al nombrar un consejero (council_choice_sheet). Los
invitados no se pueden nombrar: el botón de su fila es «Reclutar» (recruit_guest_interaction) y es lo que hace Ctrl+Intro.

La fila dice la ventaja que daría (CharacterListItem.GetInt('') de la ventana), si ya es campeón de este ejército y si el
juego no deja elegirlo; Mayús+V, el desglose de la ventaja (con sus rasgos), las habilidades y el motivo.
Apertura por latido: la raíz no tiene _show ni _hide propios.
"""
from __future__ import annotations

from pathlib import Path

import campaign_sheets
import character_list
import character_list_controls as controls
import main_tab_sheet
from gui_expr import num
from sheet_engine import Act, Category, Rows, Scalar, Sheet, sheet_options
from shortcut_diagnostics import join

SPEC = campaign_sheets.spec('commander')
SOURCE = 'game/gui/window_army_select_commander.gui'
ROOT = 'select_commander_window'
NOTICES = ('', 'open', 'category', 'native', 'nativekey')
W = 'CSelectCommanderWindow'
LIST = f'{W}.GetListItems'
ITEM = 'CharacterListItem'
RECRUIT = "'recruit_guest_interaction'"
GUEST = f'Character.IsPlayerInteractionShown({RECRUIT})'
SELECTABLE = f'{ITEM}.IsSelectable'
TOOLTIP = f"{ITEM}.GetText('tooltip')"
NAME = 'Character.GetUINameNoTooltip'
FILTER_KEYS = ('ruler_filter', 'religion_filter', 'culture_filter', 'dynasty_filter')
CHOOSE = Act(f"{ITEM}.OnClick('character')", enabled=f'And({SELECTABLE}, Not({GUEST}))',
             reason=f"Select_CString({GUEST}, Character.GetPlayerInteractionTooltip({RECRUIT}), {TOOLTIP})",
             said=join(["'Nombrando comandante: '", NAME]))
HIRE = Act(f'Character.OpenPlayerInteraction({RECRUIT})', enabled=f'And({GUEST}, Character.IsPlayerInteractionValid({RECRUIT}))',
           reread=False)
CANDIDATES = Rows(
    'candidates', f'{LIST}.GetList',
    character_list.text(join([
        "'ventaja '", num(f"{ITEM}.GetInt('')"),
        "Select_CString(Character.IsKnightInSpecificArmy( Army.Self ), ', campeón de este ejército', '')",
        f"Select_CString({GUEST}, ', invitado: Ctrl+Intro lo recluta', Select_CString({SELECTABLE}, '', ', no disponible'))"])),
    join([TOOLTIP, "'. '", 'Character.GetCommanderLeadingOwnAdvantageDesc( GetPlayer )', "'. '", character_list.detail()]),
    context=(f'{W}.GetArmy', character_list.ROW_CONTEXT), person=True, ctrl=(CHOOSE, HIRE),
    available=f'Not({LIST}.IsBuildingList)')
CATEGORIES = (
    Category('commander', "'Elegir comandante'", (
        Scalar('title', join(["'Elegir comandante de '", f'{W}.GetArmy.GetName', "'. Intro: ficha. Ctrl+Intro: nombrar'"])),
        CANDIDATES,
        Scalar('detach', join(["Localize('DETACH_COMMANDER')", f"Select_CString({W}.CanDetachCommander, ': Ctrl+Intro', '. No disponible')"]),
               ctrl=(Act(f'{W}.DetachCommander', enabled=f'{W}.CanDetachCommander', reason="'No hay comandante que quitar'",
                         said="'Quitando al comandante'"),)),
    ), empty="Localize('NO_CHARACTERS_TO_SELECT')"),
    Category('filters', "'Ordenar y filtrar'",
             (*controls.sorting(LIST), *controls.filters(LIST, FILTER_KEYS, SPEC.prefix), controls.reset_filters(LIST)),
             edges=True, reset=controls.reset_key(LIST)),
)
SHEET = Sheet(
    **sheet_options(SPEC), root=W, root_widget='aac_commander_sheet', identity=f'{W}.GetArmy.GetName',
    categories=CATEGORIES, tabs=(), fixed_count=2, notices=NOTICES, linked=True)
VARIABLES = SHEET.variables() + (main_tab_sheet.seen(SHEET), controls.open_variable(SPEC.prefix))
MARKERS = (f'datacontext = "[{W}.GetListItems]"', f'onclick = "[{W}.DetachCommander]"', 'widget_character_list_item = {',
           "CharacterListItem.GetInt('')", *(f"GetFilter('{key}')" for key in FILTER_KEYS))


def adapt_window(source: str, session: str) -> str:
    return main_tab_sheet.adapt_beating(source, SHEET, ROOT, MARKERS, session, states=False)


def build(game: Path, hud: str, session: str, bindings: dict[str, str]) -> tuple[str, dict[str, str]]:
    return main_tab_sheet.build(SHEET, SOURCE, adapt_window, game, hud, session, bindings, beating=True, fresh=True)


def contract() -> dict[str, object]:
    return main_tab_sheet.contract(SPEC, SHEET, tab_source=None, shortcuts={
        'open': 'Intro (ficha del candidato)', 'confirm': 'Ctrl+Intro (nombrar al candidato, reclutar a un invitado o quitar al comandante)',
        'close': 'Escape (nativo)'})
