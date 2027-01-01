"""Corte (F6 desde CK3 1.21; F5 antes; court_window) navegable con el motor común de hojas (0.3.5, solo lectura).

Pestañas nativas (Ctrl+1…3): puestos de la corte, cortesanos e invitados, y
prisión. Las dos listas son CharacterSelectionList (CourtWindow.GetCourt,
GetPrisoners), construidas tarde como Cortesanos en F1; Intro sobre una persona
abre su ficha F1.

0.3.6, puestos de la corte (CourtWindow.AccessCourtPositionWindow, contexto
CourtPositionsWindow, como vbox_court_positions): cada puesto disponible es una
fila («Médico personal: Wulfmær, aptitud Buena, salario 0.12» o «…: vacante»)
que Intro despliega con sus acciones y tareas: «Nombrar» (vacante; abre el
nombramiento, court_appoint_sheet), «Sustituir a …» (ocupado; la misma
ventana), la automatización si queda vacante y cada tarea del puesto («…,
activa»; Intro la activa o desactiva con su comando nativo). Después, los
puestos no disponibles; Mayús+V lee sus requisitos.

0.3.7: «Despedir a …» (OpenRevokeConfirmation) abre la confirmación del juego,
que ya se lee (game_dialog_sheet; Ctrl+Intro acepta). Al final de la pestaña,
los salarios mensuales y la decisión «Reclutar un puesto en la corte» (Intro
abre su detalle, ya accesible).

Las acciones en masa de la Prisión (Alt+1 rescate, Alt+2 liberación, Alt+3
ejecución, heredadas de hbox_mass_prison_actions) se anuncian, no se desactivan
(NativeKey, decisión del jugador). 0.29.0: la pestaña entera está en prison_rows,
con una fila por acción al pie, como la ventana.

0.24.0 (captura del jugador, 31 de diciembre de 2026: «El mod debe anunciar todo lo que se ve»): los números de
las pestañas, el rótulo de la lista con su recuento, el criterio de «Ordenar por», el botón de reclutar de cada
invitado (Ctrl+Intro), el título que reclama y si es plebeyo (docs/corte-completa-0.24.0.md).
"""
from __future__ import annotations

from pathlib import Path

import campaign_sheets
import character_list_controls as controls
import courtier_item
import main_tab_sheet
import prison_rows
from gui_expr import INDEX, chain, num
from gui_source import apply_edits, parse
from sheet_engine import Act, Category, NativeKey, NestedRows, RowAction, Rows, Scalar, Sheet, Tab, sheet_options
from shortcut_diagnostics import join

SPEC = campaign_sheets.spec('court')
SOURCE = 'game/gui/window_court.gui'
ROOT = 'court_window'
NOTICES = ('', 'category', 'tab', 'native', 'nativekey')
OWNER = 'CourtWindow.GetCourtOwner'
# GetNoGuestsOrNot vuelve a pedir CourtWindow dentro de la localización, sin ese
# contexto. Conservar las dos ramas nativas y el nombre que usa la pestaña.
COURT_PEOPLE = f"{OWNER}.Custom('GetCourtierPlural')"
EMPTY_COURT = (f"Select_CString(IsLandlessAdventurer(GetPlayer), "
               + join(["'En este momento no hay '", COURT_PEOPLE, "'.'"]) + ', '
               + join(["'No hay invitados ni '", COURT_PEOPLE,
                       "'. Con el tiempo llegarán más. También puedes usar las decisiones para invitar a alguien.'"]) + ')')
# COURT_WINDOW_COURT_POSITIONS y COURT_WINDOW_YOUR_COURTIERS usan CourtWindow: se arman con sus getters.
# 0.24.0: Puestos y Prisioneros llevan su número en la pestaña (extra_info), con las mismas expresiones.
POSITION_COUNT = num(f'GetDataModelSize({OWNER}.GetEmployedCourtPositions)')
PRISONER_COUNT = num('CourtWindow.GetPrisoners.GetTotalNumber')
TABS = (
    Tab('positions', 'CourtWindow.IsShowPositions', join([f"{OWNER}.Custom('GetCourtPositionPlural')", "' '", POSITION_COUNT])),
    Tab('court', 'CourtWindow.IsShowCourt', join(["'Tus '", COURT_PEOPLE])),
    Tab('prison', 'CourtWindow.IsShowPrison', join(["Localize('INTRIGUE_WINDOW_PRISONERS')", "' '", PRISONER_COUNT])),
)
ACTIONS = (('ransom', 'sub_tab_1', 'MASS_PRISONER_ACTION_RANSOM'), ('release', 'sub_tab_2', 'MASS_PRISONER_ACTION_RELEASE'),
           ('execute', 'sub_tab_3', 'MASS_PRISONER_ACTION_EXECUTE'))
NATIVE_KEYS = tuple(NativeKey(key, shortcut, f"[CourtWindow.MassPrisonerAction('{key}')]", f"Localize('{label}')")
                    for key, shortcut, label in ACTIONS)
# Run 71ff5cda: con CourtWindow.GetCourtOwner como argumento el texto no se evaluó en el
# juego (se consumió la revisión sin mensaje). La Corte muestra la corte del jugador.
RELATION = 'Character.GetRelationToString(GetPlayer)'
# 0.6.5: cada cortesano en tres líneas, como la tarjeta de la ventana (courtier_item.py).
COURTIER_ROWS, COURT_VARIABLES = courtier_item.courtiers('courtier_rows', 'CourtWindow.GetCourt.GetList', 'aac_ct_cr',
                                                         'GetPlayer', guest=True)


# 0.7.8: los botones de decisión de la cabecera de la pestaña (Invitar a Campeones, Invitar a pretendientes), visibles como en
# window_court.gui solo con corte y con la decisión mostrada; Intro abre su detalle, ya accesible.
def invite(key: str) -> Scalar:
    decision = f"GetDecisionWithKey('{key}')"
    return Scalar(key, join(['Decision.GetTitleForPlayer', "Select_CString(Decision.IsPossibleForPlayer, '', ', no disponible')"]),
                  f'And(Not(IsDataModelEmpty(GetPlayer.GetCourt)), {decision}.IsShownForPlayer)', 'Decision.GetDescriptionForPlayer',
                  action=Act("OpenGameViewData('decision_detail', Decision.Self)", reread=False), context=decision)


INVITES = (invite('invite_knights_decision'), invite('invite_claimants_decision'))
# 0.24.0: el rótulo de la lista (COUNCIL_WINDOW_GUESTS_AND_COURTIERS), el recuento de su pie (CHARACTER_FINDER_COUNT) y su aviso de
# filtros cambiados. GetGuestsOrNot vuelve a pedir CourtWindow, como GetNoGuestsOrNot: se arma con sus tres casos. Con un filtro que
# no deja a nadie sigue ahí («0 de 16»), para que no parezca una corte vacía.
COURT = 'CourtWindow.GetCourt'
NO_GUESTS = "Or(IsLandlessAdventurer(GetPlayer), GetPlayer.GetGovernment.IsType('merchant_government'))"
SHOWN, TOTAL = f'{COURT}.NumberOfShownCharacters', f'{COURT}.GetTotalNumber'
HEADING = Scalar(
    'court_count', join([f"Select_CString({NO_GUESTS}, 'Tus ', 'Tus invitados y ')", COURT_PEOPLE, "': '",
                         f"Select_CString(LessThan_int32({SHOWN}, {TOTAL}), Concatenate({num(SHOWN)}, ' de '), '')", num(TOTAL),
                         f"Select_CString({COURT}.IsAllDefault, '', Concatenate('. ', Localize('CHARACTER_FINDER_FILTER_SET')))"]),
    f"And(Not({COURT}.IsBuildingList), GreaterThan_int32({TOTAL}, '(int32)0'))")
SORT, CRITERION = 'aac_court_sort', 'aac_ct_criterion'   # el desplegable «Ordenar por» y el espejo de su criterio
PRISON_SORT, PRISON_CRITERION = 'aac_prison_sort', 'aac_ct_prison_criterion'   # los de la lista de prisioneros
LISTS = 'game/gui/shared/lists.gui'
# --- Puestos de la corte (0.3.6) ---
POSITIONS = 'CourtWindow.AccessCourtPositionWindow'
ITEM = 'CourtPositionItem'
OPEN = f'And({ITEM}.IsAllowed, {ITEM}.IsEnabled)'
EMPLOYEE = 'CourtPosition.GetEmployee'
POSITION_TEXT = join([f'{ITEM}.GetNameNoTooltip', "': '", f"Select_CString({ITEM}.IsEmployed, "
                      f"{join([f'{EMPLOYEE}.GetUINameNoTooltip', chr(39) + ', aptitud ' + chr(39), 'CourtPosition.GetAptitudeText', chr(39) + ', salario ' + chr(39), 'CourtPosition.GetEmployerSalaryTextShort'])}, "
                      f"Select_CString({OPEN}, 'vacante', 'vacante, no disponible'))"])
AUTOMATION = chain([('CourtPositionType.HasAutomationNone(GetPlayer.Self)', "'sin automatización'"),
                    ('CourtPositionType.HasAutomationShowEvent(GetPlayer.Self)', "'sugerir los mejores candidatos en un evento'"),
                    ('CourtPositionType.HasAutomationAssignBest(GetPlayer.Self)', "'asignar al candidato de mejor aptitud'"),
                    ('CourtPositionType.HasAutomationAssignBestOrEvent(GetPlayer.Self)',
                     "'asignar al de mejor aptitud o avisar con un evento'")], "''")
FOLD = f"Concatenate('aac_ct_fold_', IntToString({INDEX}))"
FOLDS = 32
TASK = 'CourtPositionTaskType'
TOGGLE_TASK = f'CourtPosition.ToggleTaskCmd({TASK}.Self)'
EFFECT = f'{TASK}.GetEmployerModifierDescription(CourtPosition.Self)'
# Run dd93601f: sin efecto se oía «Efecto sobre el señor: .»; el coste ya dice «al mes».
TASK_DETAIL = join([f'{TASK}.GetDescription',
                    f"Select_CString(EqualTo_string({EFFECT}, ''), '', Concatenate('. Efecto sobre el señor: ', {EFFECT}))",
                    "'. Coste: '", f'{TASK}.GetEmployerCostText(CourtPosition.GetEmployer.Self)'])
# 0.9.0: CK3 1.21 lista los puestos con GetCourtOrCouncilPositionItems: cada elemento es un puesto de la corte
# (GetCourtPositionItem) o el puesto de consejo del cónyuge, que la hoja aún no lee (por eso sin numerar).
COURT_OR_COUNCIL = 'CourtOrCouncilPositionItem'
COURT_POSITIONS = NestedRows(
    'court_positions', f'{POSITIONS}.GetCourtOrCouncilPositionItems', POSITION_TEXT, f'{ITEM}.GetTasks',
    join([f'{TASK}.GetName', "Select_CString(CourtPositionTaskItem.IsActive, ', activa', ', inactiva')"]),
    # Run dd93601f: un puesto vacante disponible decía «Sin información adicional».
    detail=f"Select_CString({ITEM}.IsEmployed, CourtPosition.GetDescription, Concatenate(CourtPositionType.GetDescription, "
           f"Select_CString(EqualTo_string({ITEM}.GetRequirementsTooltip, ''), '', Concatenate('. ', {ITEM}.GetRequirementsTooltip))))",
    child_detail=TASK_DETAIL, context=(POSITIONS, f'{COURT_OR_COUNCIL}.GetCourtPositionItem', f'{ITEM}.GetType', f'{ITEM}.GetPosition'),
    visible=f'Not({COURT_OR_COUNCIL}.IsCouncilPosition)', numbered=False,
    child_context='CourtPositionTaskItem.GetTask', child_visible='CourtPositionTaskItem.IsShown',
    expanded=f'GetVariableSystem.Exists({FOLD})', toggle=f'GetVariableSystem.Toggle({FOLD})',
    child_action=Act(f'PostCommand({TOGGLE_TASK})', enabled=f'IsValidCommand({TOGGLE_TASK})',
                     reason=f'CourtPosition.GetIsValidTaskDesc({TASK}.Self)',
                     said=join(["Select_CString(CourtPositionTaskItem.IsActive, 'Desactivada: ', 'Activada: ')", f'{TASK}.GetName'])),
    actions=(
        RowAction('appoint', join(["Localize('APPOINT_COURT_POSITION_VIEW_appoint_button')", f"Select_CString({OPEN}, '', '. No disponible')"]),
                  intro=Act('CourtPositionType.OpenAppointWindow(CourtPositionsWindow.CourtOwner.Self)', enabled=OPEN,
                            reason=f'{ITEM}.GetRequirementsTooltip', reread=False),
                  visible=f'Not({ITEM}.IsEmployed)', detail=f'{ITEM}.GetRequirementsTooltip'),
        RowAction('replace', join(["'Sustituir a '", f'{EMPLOYEE}.GetUINameNoTooltip']), intro=Act('CourtPosition.OpenReplaceWindow', reread=False),
                  visible=f'{ITEM}.IsEmployed'),
        # COURT_POSITION_REVOKE usa Character: se arma con el nombre del titular.
        RowAction('revoke', join(["'Despedir a '", f'{EMPLOYEE}.GetUINameNoTooltip']),
                  intro=Act('CourtPosition.OpenRevokeConfirmation', reread=False), visible=f'{ITEM}.IsEmployed'),
        RowAction('automate', join(["'Automatización si queda vacante: '", AUTOMATION]),
                  intro=Act('PostCommand(CourtPositionType.ToggleAutomationCmd)',
                            enabled='IsValidCommand(CourtPositionType.ToggleAutomationCmd)',
                            said="'Automatización cambiada. Alt+V la repite.'")),
    ))
DENIED = Rows('denied_positions', f'{POSITIONS}.GetDeniedCourtPositions',
              join([f'{ITEM}.GetNameNoTooltip', "', no disponible'"]), f'{ITEM}.GetRequirementsTooltip')
SALARIES = Scalar('salaries', join(["Localize('COURT_POSITIONS_WINDOW_MONTHLY_SALARY')", "' '", f'{POSITIONS}.TotalPaidSalaries']),
                  f'{POSITIONS}.HasEmployedPositions')
RECRUIT_DECISION = "GetDecisionWithKey('recruit_court_position_decision')"
RECRUIT = Scalar('recruit', f'{RECRUIT_DECISION}.GetTitleForPlayer', f'{RECRUIT_DECISION}.IsShownForPlayer',
                 action=Act(f"OpenGameViewData('decision_detail', {RECRUIT_DECISION}.Self)", reread=False))
CATEGORIES = (
    Category('positions', TABS[0].label, (COURT_POSITIONS, DENIED, SALARIES, RECRUIT), empty="'Ninguno.'", tab='positions'),
    Category('courtiers', TABS[1].label, (*INVITES, HEADING, COURTIER_ROWS), empty=EMPTY_COURT, tab='court'),
    courtier_item.list_controls('courtiers_sort', 'CourtWindow.GetCourt', courtier_item.COURT_FILTERS, 'court', SPEC.prefix, CRITERION),
    # 0.29.0: en el orden de la ventana, con las acciones masivas al pie (prison_rows).
    Category('prisoners', TABS[2].label, (
        prison_rows.ROWS, prison_rows.NO_MATCH,
        *(prison_rows.mass(key, label, n) for n, (key, _, label) in enumerate(ACTIONS, 1)), prison_rows.COUNT,
    ), empty="Localize('PRISON_EMPTY')", tab='prison'),
    courtier_item.list_controls('prisoners_sort', prison_rows.MODEL, prison_rows.FILTERS, 'prison', SPEC.prefix, PRISON_CRITERION,
                                label="'Ordenar y filtrar prisioneros'", tag='prison_', available=prison_rows.BIG),
)


class CourtSheet(Sheet):
    jump_unless = prison_rows.jump_unless(SPEC.prefix)


SHEET = CourtSheet(
    **sheet_options(SPEC), root='CourtWindow', root_widget='aac_court_sheet', identity='UIntToString(GetPlayer.GetID)',
    categories=CATEGORIES, tabs=TABS, fixed_count=0, notices=NOTICES, native_keys=NATIVE_KEYS,
    jumps=(prison_rows.jump(SPEC.prefix),))
VARIABLES = (SHEET.variables() + tuple(f'aac_ct_fold_{n}' for n in range(FOLDS)) + COURT_VARIABLES +
             prison_rows.VARIABLES + (controls.open_variable(SPEC.prefix), CRITERION, PRISON_CRITERION))
MARKERS = ('CourtWindow.IsShowPositions', 'CourtWindow.IsShowCourt', 'CourtWindow.IsShowPrison',
           'datacontext = "[CourtWindow.GetCourt]"', 'datacontext = "[CourtWindow.GetPrisoners]"',
           "CharacterListItem.GetText('imprisoned_time')", 'type hbox_mass_prison_actions',
           'datacontext = "[CourtWindow.AccessCourtPositionWindow]"',
           "datacontext = \"[GetDecisionWithKey('invite_knights_decision')]\"",
           "datacontext = \"[GetDecisionWithKey('invite_claimants_decision')]\"",
           'Character.GetRelationAndGuestDesc', 'text = "[GetDataModelSize(CourtWindow.GetCourtOwner.GetEmployedCourtPositions)]"',
           'text = "[CourtWindow.GetPrisoners.GetTotalNumber]"', 'text = "COUNCIL_WINDOW_GUESTS_AND_COURTIERS"',
           'widget_courtier_item = {', *prison_rows.MARKERS)
# Lo que la hoja repite de la tarjeta (shared/lists.gui, no adaptado).
CARD_MARKERS = ('type button_recruit_character = button_round', "enabled = \"[Character.IsPlayerInteractionValid('recruit_guest_interaction')]\"",
                "onclick = \"[Character.OpenPlayerInteraction('recruit_guest_interaction')]\"", 'button_recruit_character = {}')


def adapt_window(source: str, session: str, lists: str) -> str:
    """0.24.0: el desplegable de orden pasa a ser la copia que dice su criterio, con el nombre que ya le daba la ventana."""
    for marker in CARD_MARKERS:
        if marker not in lists:
            raise ValueError(f'Estructura nativa de la tarjeta de cortesano no reconocida: {marker}')
    adapted = controls.once(main_tab_sheet.adapt_root(source, SHEET, ROOT, MARKERS, session),
                            'dropdown_sort_characterlist = {', f'{SORT} = {{')
    # 0.29.0: la lista de prisioneros usa el desplegable por defecto, sin bloque propio.
    bound = [b for b in parse(adapted).descendants() if b.kind == 'vbox_character_list'
             and 'MAX_PRISONER_COUNT_GRID' in (b.get('visible') or '')]
    if len(bound) != 1:
        raise ValueError('Lista de prisioneros no reconocida.')
    adapted = apply_edits(adapted, [(bound[0].closing, bound[0].closing,
                                     f'\nblockoverride "sort_dropdown" {{ {PRISON_SORT} = {{}} }}\n')])
    return (controls.sort_dropdown(lists, SORT, 'AACCourtSort', CRITERION) +
            controls.sort_dropdown(lists, PRISON_SORT, 'AACPrisonSort', PRISON_CRITERION) + adapted)


# Lo que la hoja repite de los puestos de la corte (window_court_positions.gui, no adaptado).
POSITION_SOURCE = 'game/gui/window_court_positions.gui'
POSITION_MARKERS = ('datamodel = "[CourtPositionsWindow.GetCourtOrCouncilPositionItems]"',
                    'datamodel = "[CourtPositionsWindow.GetDeniedCourtPositions]"', 'datamodel = "[CourtPositionItem.GetTasks]"',
                    'onclick = "[CourtPositionType.OpenAppointWindow( CourtPositionsWindow.CourtOwner.Self )]"',
                    'enabled = "[And( CourtPositionItem.IsAllowed, CourtPositionItem.IsEnabled )]"',
                    'onclick = "[CourtPosition.OpenReplaceWindow]"', 'onclick = "[PostCommand( CourtPositionType.ToggleAutomationCmd )]"',
                    'onclick = "[CourtPosition.OpenRevokeConfirmation]"', 'text = "[CourtPositionsWindow.TotalPaidSalaries]"',
                    "datacontext = \"[GetDecisionWithKey('recruit_court_position_decision')]\"",
                    'onclick = "[PostCommand( CourtPosition.ToggleTaskCmd( CourtPositionTaskType.Self ) )]"',
                    'datacontext = "[CourtPositionTaskItem.GetTask]"', 'visible = "[CourtPositionTaskItem.IsShown]"')


def check_positions(source: str) -> None:
    for marker in POSITION_MARKERS:
        if marker not in source:
            raise ValueError(f'Estructura nativa de los puestos de la corte no reconocida: {marker}')


def build(game: Path, hud: str, session: str, bindings: dict[str, str]) -> tuple[str, dict[str, str]]:
    check_positions((game / POSITION_SOURCE).read_text(encoding='utf-8-sig'))
    lists = (game / LISTS).read_text(encoding='utf-8-sig')
    return main_tab_sheet.build(SHEET, SOURCE, lambda source, ident: adapt_window(source, ident, lists), game, hud, session, bindings)


def contract() -> dict[str, object]:
    return main_tab_sheet.contract(SPEC, SHEET, tab_source='CourtWindow.IsShow…',
                                   shortcuts={'tabs': 'Ctrl+1…3 (nativo)',
                                              'open': 'Intro (persona: ficha F1; puesto: desplegar; tarea: activar)',
                                              'recruit': 'Ctrl+Intro sobre un invitado',
                                              'mass_actions': 'Alt+1…3 en Prisión (nativo, anunciado)'})
