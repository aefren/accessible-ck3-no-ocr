"""Intención en una actividad (activity_intent_selection) con el motor de hojas (0.23.0, AACII1).

Se abre con «Intención» en las opciones del planificador y en la ventana de una actividad en curso. El juego la divide en dos
pasos en la misma ventana, con la variable `activity_intent_selection_target_list`: elegir la intención y, si pide un objetivo
(asesinar, hacerse amigo…), la lista de personajes. La hoja los sigue: al pasar de uno a otro el cursor salta y lee.

Nada cambia hasta confirmar: Intro elige, Ctrl+Intro ejecuta Confirm y Close, los dos onclick del botón «Confirmar», que cede su
Intro. Los botones nativos de las intenciones llevan un atajo numérico (SubTabShortcut) que elegiría sin avisar: se cede. La
lista de objetivos y sus filtros solo existen en el segundo paso, como en la ventana.
"""
from __future__ import annotations

from pathlib import Path

import campaign_sheets
import character_list
import character_list_controls as controls
import main_tab_sheet
from gui_expr import chain
from sheet_engine import Act, Category, Rows, Scalar, Sheet, sheet_options
from shortcut_diagnostics import join

SPEC = campaign_sheets.spec('activity_intent')
SOURCE = 'game/gui/window_activity_intent_selection.gui'
ROOT = 'activity_intent_selection'
NOTICES = ('', 'open', 'category', 'native', 'nativekey')
W = 'ActivityIntentSelectionWindow'
TYPE, SELECTED, LIST = f'{W}.GetActivityType', f'{W}.GetSelectedIntent', f'{W}.AccessTargetList'
INTENT, DATA, ITEM = 'ActivityIntent', 'ActivityIntentData', 'CharacterListItem'
STEP = 'activity_intent_selection_target_list'
CHOOSING_TARGET = f"GetVariableSystem.Exists('{STEP}')"
CHOOSING_INTENT = f'Not({CHOOSING_TARGET})'
NEEDS_TARGET = f'{SELECTED}.GetType.HasTarget'
HAS_TARGET = f'{SELECTED}.GetTarget.IsValid'
NAME = f'{INTENT}.GetName'
TOGGLE = f"GetVariableSystem.Toggle('{STEP}')"
CHOSEN = f'ObjectsEqual( {DATA}.GetType, {INTENT}.Self )'
CAN_PICK = f'{W}.CanPickIntent( {INTENT}.Self )'
WHY_NOT = f'{W}.GetCanPickIntentDesc( {INTENT}.Self )'
FILTER_KEYS = ('gender_filter', 'adult_filter', 'age_filter', 'dynasty_filter', 'ruler_filter', 'religion_filter', 'culture_filter')

INTENTS = Rows(
    'intents', f'{W}.GetPotentialIntents',
    join([NAME, f"Select_CString({CHOSEN}, ', elegida', '')", f"Select_CString({CAN_PICK}, '', ', no disponible')"]),
    join([NAME, "'. '", f'{INTENT}.GetDescription', f"Select_CString(EqualTo_string({WHY_NOT}, ''), '', Concatenate('. ', {WHY_NOT}))"]),
    context=SELECTED, available=CHOOSING_INTENT,
    action=Act(f'{W}.SelectIntent( {INTENT}.Self )', enabled=CAN_PICK, reason=join(["'No disponible. '", WHY_NOT]),
               said=join(["'Elegida: '", NAME, f"Select_CString({INTENT}.HasTarget, '. Pide un objetivo: elígelo más abajo', '. Ctrl+Intro: confirmar')"]),
               then=(f"GetVariableSystem.ClearIf('{STEP}', Not( {INTENT}.HasTarget ))",)))
LATE = f"Select_CString({W}.MayNotArriveInTime( {ITEM}.Self ), 'puede que no llegue a tiempo', '')"
TARGETS = character_list.candidates(
    'targets', f'{LIST}.GetList', extra=LATE, available=f'And({CHOOSING_TARGET}, Not({LIST}.IsBuildingList))',
    action=Act(f"{ITEM}.OnClick( 'select_intent_target' )", reread=False, then=(f"GetVariableSystem.Clear('{STEP}')",)))
CONFIRM = f'{W}.Confirm'
CATEGORIES = (
    Category('intent', "'Intención'", (
        Scalar('title', join(["'Intención para la actividad: '", f'{TYPE}.GetNameNoTooltip', "'. Elegida: '", f'{SELECTED}.GetType.GetName']),
               CHOOSING_INTENT, f'{SELECTED}.GetType.GetDescription'),
        INTENTS,
        Scalar('target', join(["'Objetivo: '", 'Character.GetUINameNoTooltip', "'. Intro: cambiar'"]),
               f'And({CHOOSING_INTENT}, And({NEEDS_TARGET}, {HAS_TARGET}))', character_list.detail(), context=f'{SELECTED}.GetTarget', lazy=True,
               action=Act(TOGGLE, reread=False)),
        Scalar('target_none', "'Objetivo: nadie, obligatorio. Intro: elegir'",
               f'And({CHOOSING_INTENT}, And({NEEDS_TARGET}, Not({HAS_TARGET})))', action=Act(TOGGLE, reread=False)),
        Scalar('targets_title', join(["'Elige con Intro un objetivo para la intención: '", f'{SELECTED}.GetType.GetName']), CHOOSING_TARGET),
        TARGETS,
        Scalar('targets_none', "'Nadie puede ser el objetivo.'",
               f'And({CHOOSING_TARGET}, And(Not({LIST}.IsBuildingList), Not({LIST}.HasItems)))'),
        Scalar('back', "'Volver a las intenciones. Intro'", CHOOSING_TARGET, action=Act(TOGGLE, reread=False)),
        Scalar('confirm', f"Select_CString({W}.CanConfirm, 'Confirmar la intención. Ctrl+Intro', "
                          f"Concatenate('Confirmar la intención, no disponible. ', {W}.GetCanConfirmDesc))", CHOOSING_INTENT),
        Scalar('cancel', "'Cancelar sin cambiar nada. Intro'", action=Act(f'{W}.Close', reread=False)),
    )),
    Category('filters', "'Filtrar objetivos'", (*controls.filters(LIST, FILTER_KEYS, SPEC.prefix), controls.reset_filters(LIST)),
             available=CHOOSING_TARGET, edges=True, reset=controls.reset_key(LIST)),
)
STATE = f"Select_CString({CHOOSING_TARGET}, 'targets', 'intents')"
LANDING = chain([(CHOOSING_TARGET, "'targets_title'"), (f'And({NEEDS_TARGET}, {HAS_TARGET})', "'target'"), (NEEDS_TARGET, "'target_none'")], "'title'")
SHEET = Sheet(
    **sheet_options(SPEC), root=W, root_widget='aac_activity_intent_sheet', identity=f'{TYPE}.GetKey',
    categories=CATEGORIES, tabs=(), fixed_count=2, notices=NOTICES, linked=True,
    confirm=(Act(CONFIRM, enabled=f'And({CHOOSING_INTENT}, {W}.CanConfirm)',
                 reason=f"Select_CString({CHOOSING_TARGET}, 'Primero elige un objetivo con Intro.', Concatenate('No se puede confirmar. ', {W}.GetCanConfirmDesc))",
                 said=join(["'Intención confirmada: '", f'{SELECTED}.GetType.GetName']), then=(f'{W}.Close',)),),
    ceded=(f'[{CONFIRM}]', f'[{W}.SelectIntent( {INTENT}.Self )]'),
    # La categoría también vuelve a la primera: los filtros desaparecen con la lista de objetivos.
    jumps=((STATE, LANDING, "'intent'"),))
VARIABLES = SHEET.variables() + (controls.open_variable(SPEC.prefix),)
MARKERS = (f'datamodel = "[{W}.GetPotentialIntents]"', f'datacontext = "[{SELECTED}]"', f'datacontext = "[{LIST}]"',
           f"visible = \"[VariableSystem.Exists( '{STEP}' )]\"", f"onclick = \"[{ITEM}.OnClick( 'select_intent_target' )]\"",
           f'enabled = "[{W}.CanConfirm]"', *(f"GetFilter('{key}')" for key in FILTER_KEYS))


def adapt_window(source: str, session: str) -> str:
    return main_tab_sheet.adapt_dialog(source, SHEET, ROOT, MARKERS, session)


def build(game: Path, hud: str, session: str, bindings: dict[str, str]) -> tuple[str, dict[str, str]]:
    return main_tab_sheet.build(SHEET, SOURCE, adapt_window, game, hud, session, bindings)


def contract() -> dict[str, object]:
    return main_tab_sheet.contract(SPEC, SHEET, tab_source=None, shortcuts={
        'open': 'Intro (elegir una intención o un objetivo)', 'confirm': 'Ctrl+Intro (confirmar la intención)', 'close': 'Escape (nativo, sin cambios)'})
