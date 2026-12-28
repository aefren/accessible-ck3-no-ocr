"""Cinco ventanas de interacción con una lista propia, con el motor de hojas (0.15.0, AACIC1).

Revocar título, conceder títulos, chantaje (y exponer un secreto), exigir un puesto del consejo y pedir un puesto de la
corte (docs/elegir-y-sucesion-0.15.0.md). Las cinco cuelgan de CharacterInteractionConfirmationWindow, como la ventana
común, y repiten sus piezas (interaction_parts); cada una añade su lista y su botón de enviar (CanSendOffer y
GetSendOfferTooltip de su propio contexto). Una sola hoja con una variante por ventana, como llamar a la guerra
(war_choice_sheet): las mismas claves de lista, y los datos fijos que cada ventana tiene.

Orden, el de la ventana: la interacción y a quién; la descripción; la lista (Intro hace el clic y relee la fila, porque
solo el juego sabe si suma, quita o cambia; el cursor se queda); lo propio (nuevo dominio, títulos recientes, gobierno);
los efectos (Ctrl+1…3 nativos); las opciones; la respuesta; el coste; «Revocar título: Ctrl+Intro» (el botón nativo cede
Intro). Consejo y corte no muestran efectos.
"""
from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import campaign_sheets
import interaction_parts as parts
import main_tab_sheet
from gui_expr import YES, num
from sheet_engine import Act, Category, Rows, Scalar, Sheet, Variant, sheet_options
from shortcut_diagnostics import join

SPEC = campaign_sheets.spec('interaction_choice')
NOTICES = ('', 'open', 'category', 'native', 'nativekey')
W = parts.W
optional = parts.optional
NO = "'(bool)no'"
REVOKE, GRANT = 'RevokeTitlesInteractionWindow', 'GrantTitlesInteractionWindow'
BLACKMAIL = 'BlackmailInteractionWindow'
COUNCIL, COURT = 'CouncilTaskInteractionWindow', 'CourtTaskInteractionWindow'
RECIPIENT = f'{W}.GetRecipient'
IDENTITY = join([f'{W}.GetSendName', "'/'", f'UIntToString({RECIPIENT}.GetID)'])
# Sin efectos en la ventana (consejo y corte) no hay pestaña a la que saltar: el valor vigilado no cambia nunca.
NO_JUMP = ("'none'", "'heading'")


def variant(window: str, content: tuple, *, options: str = NO, label: str = f'{W}.GetSendName',
            jump: tuple[str, str] = NO_JUMP, tail: tuple = (), heading: Scalar | None = None) -> Sheet:
    """La hoja de una ventana: encabezado, lo suyo, las opciones, respuesta y coste (tail) y enviar."""
    send, enabled, reason = f'{window}.Send', f'{window}.CanSendOffer', f'{window}.GetSendOfferTooltip'
    category = Category('interaction_choice', label, (
        heading or parts.heading(), *content, parts.options(options), *tail,
        parts.send(label, YES, enabled, reason)))
    return Sheet(
        **sheet_options(SPEC), root=window, root_widget='aac_interaction_choice_sheet', identity=IDENTITY,
        categories=(category,), tabs=(), fixed_count=1, notices=NOTICES,
        confirm=(parts.send_act(send, label, enabled, reason),), ceded=(f'[{send}]',), jumps=(jump,), linked=True)


# --- revocar y conceder títulos ---
def domain(window: str) -> Scalar:
    """«Nuevo dominio: 5/6, por encima del límite». Mayús+V: el tooltip del límite."""
    size, limit = f'{window}.GetResultingDomainSize', f'{W}.GetPuppetOrActor.GetDomainLimit'
    return Scalar('domain', join(["Localize('GRANT_REVOKE_TITLES_NEW_DOMAIN_LABEL')", "' '", num(size), "'/'", num(limit),
                                  optional(f'GreaterThan_int32({size}, {limit})', "', por encima del límite'")]),
                  detail=f'{window}.GetDomainLimitTooltip')


# GRANT_REVOKE_VIEW_WRONG_HOLDING_TYPE: el icono de aviso de la fila, con la condición de la ventana.
WRONG_HOLDING = ('And(Not(Title.HoldingCanBeHeldBy( GetPlayer )), '
                 'Not(And(IsLandlessAdventurer( GetPlayer ), IsHerder( Title.GetHolder ))))')
REVOKE_SHEET = variant(REVOKE, (
    Scalar('description', f'{REVOKE}.GetRevokeTitleDescription'),
    parts.title_rows('titles', extra=optional(WRONG_HOLDING, "', tu gobierno no puede tener esa posesión'")),
    domain(REVOKE),
    *parts.effects_simple(),
), options=f'{W}.HasOptions', jump=parts.effects_jump(), tail=(parts.answer(), parts.cost()))

GT = 'GovernmentType'
GOVERNMENTS = f'{GRANT}.CanSelectGovernmentType'
FILTERED = f'{GRANT}.HasTimedFilter'
DEFAULT_LABEL = "'Gobierno predeterminado'"
GRANT_SHEET = variant(GRANT, (
    Scalar('description', f'{GRANT}.GetGrantTitleDescription'),
    Scalar('no_titles', "Localize('GRANT_TITLES_NO_TITLES')", f'Not({GRANT}.HasTitles)'),
    parts.title_rows('titles'),
    Scalar('recent', join(["Localize('GRANT_REVOKE_TITLES_FILTER_LABEL')",
                           f"Select_CString({FILTERED}, ', activado', ', desactivado')"]),
           detail=f'{GRANT}.GetTimedFilterTooltip',
           action=Act(f'{GRANT}.OnTimedFilter', said=f"Select_CString({FILTERED}, 'Desactivado', 'Activado')")),
    domain(GRANT),
    Scalar('government_label', "Localize('GRANT_AS_GOVERNMENT_TYPE')", GOVERNMENTS),
    # El primer elemento es un GovernmentType no válido (el predeterminado): cada variante lee solo lo que existe.
    Rows('governments', f'{GRANT}.GetAvailableGrantGovernments', "''", available=GOVERNMENTS, lazy=True, variants=(
        Variant(f'{GT}.IsValid',
                join([f'{GT}.GetNameNoTooltip',
                      optional(f'{GRANT}.IsGovernmentTypeSelected( {GT}.Self )', "', elegido'"),
                      optional(f'Not({GRANT}.IsGovernmentTypeValid( {GT}.Self ))', "', no disponible'")]),
                f'{GRANT}.GetGovernmentTypeIsValidDesc( {GT}.Self )',
                Act(f'{GRANT}.SelectGovernmentType( {GT}.Self )', enabled=f'{GRANT}.IsGovernmentTypeValid( {GT}.Self )',
                    reason=f'{GRANT}.GetGovernmentTypeIsValidDesc( {GT}.Self )',
                    said=join(["'Elegido: '", f'{GT}.GetNameNoTooltip']))),
        Variant(f'Not({GT}.IsValid)',
                join([DEFAULT_LABEL, optional(f'{GRANT}.IsDefaultGovernmentTypeSelected', "', elegido'")]),
                "Localize('GRANT_AS_GOVERNMENT_TYPE_NONE_TOOLTIP')",
                Act(f'{GRANT}.SelectDefaultGovernmentType', said=join(["'Elegido: '", DEFAULT_LABEL]))))),
    *parts.effects_simple(extra=f'{GRANT}.GetExtraAcceptEffectDescription'),
), jump=parts.effects_jump())

# --- chantaje y exponer un secreto ---
BS = 'BlackmailSecretItem'
IS_BLACKMAIL = f'{BLACKMAIL}.IsBlackmail'
SECRET_LABEL = f"Select_CString({IS_BLACKMAIL}, {W}.GetSendName, Localize('INTRIGUE_WINDOW_SECRET_EXPOSE'))"
SECRET_TITLE = f"Select_CString({IS_BLACKMAIL}, {W}.GetSendName, Localize('INTRIGUE_WINDOW_EXPOSE_TITLE'))"
SECRET_ANSWER = replace(parts.answer(), available=f'And({IS_BLACKMAIL}, {W}.ShouldShowAnswer)')
BLACKMAIL_SHEET = variant(BLACKMAIL, (
    Scalar('description', f'{BLACKMAIL}.GetDescription'),
    Scalar('no_secrets', "Localize('BLACKMAIL_NO_SECRETS')", f'Not({BLACKMAIL}.HasSecrets)'),
    Rows('secrets', f'{BLACKMAIL}.GetSecretItems', join([
        f'{BS}.GetSecret.GetName', optional(f'{BS}.IsSelected', "', elegido'"),
        optional(f'Not({BS}.IsEnabled)', "', no disponible'"),
        optional(f'And({IS_BLACKMAIL}, {BS}.IsWeakHook)', "', daría un anzuelo débil'"),
        optional(f'And({IS_BLACKMAIL}, {BS}.IsStrongHook)', "', daría un anzuelo fuerte'")]), f'{BS}.GetTooltip',
         action=Act(f'{BS}.OnClick', enabled=f'{BS}.IsEnabled', reason=f'{BS}.GetTooltip')),
    *parts.effects(YES),
), label=SECRET_LABEL, jump=parts.effects_jump(), tail=(SECRET_ANSWER,),
    heading=Scalar('heading', join([SECRET_TITLE, "', de '", parts.name(RECIPIENT)]), detail=f'{W}.GetInteractionTooltip'))

# --- exigir un puesto en el consejo ---
TASK_ITEM, TASK, COUNCILLOR = 'CouncilTaskInteractionItem', 'ActiveCouncilTask', 'Character'
SKILL = f'{COUNCIL}.GetSkillItemForPosition( CouncilPositionType.Self )'
MINE = f'ObjectsEqual( {COUNCILLOR}.Self, GetPlayer )'
POST = join([f'{TASK}.GetPositionName',
             optional(f'ObjectsEqual( {TASK}.Self, {COUNCIL}.GetSelectedTask )', "', elegido'"),
             # skill_icon_label: la habilidad del jugador para ese puesto.
             optional(f'{TASK}.HasMainSkill', join(["', tu '", f'{SKILL}.GetName', "' '", num(f'{SKILL}.GetValue')]))])


def post(condition: str, text: str) -> Variant:
    return Variant(condition, join([POST, "'. '", text]), 'CouncilPositionType.GetCouncillorModifierDescFor( GetPlayer )',
                   Act(f'{TASK_ITEM}.Select', enabled=f'Not({MINE})', reason=text))


COUNCIL_SHEET = variant(COUNCIL, (
    Scalar('position', join(["'Puesto elegido: '", f'{COUNCIL}.GetSelectedTask.GetPositionName']),
           f'{COUNCIL}.HasSelectedTask', lazy=True),
    Scalar('position_none', "Localize('COUNCIL_TASK_INTERACTION_WINDOW_SELECT_TASK')", f'Not({COUNCIL}.HasSelectedTask)'),
    # El consejero puede faltar (puesto vacante): su nombre solo se lee en la variante que lo tiene.
    Rows('posts', f'{COUNCIL}.AccessPositions', "''", lazy=True,
         context=(f'{TASK_ITEM}.GetActiveCouncilTask', f'{TASK}.GetPositionType', f'{TASK}.GetCouncillor'), variants=(
             post(f'Not({COUNCILLOR}.IsValid)', "Localize('COUNCIL_TASK_INTERACTION_VACANT')"),
             post(f'And({COUNCILLOR}.IsValid, Not({MINE}))', join(["'Actual: '", f'{COUNCILLOR}.GetUINameNoTooltip'])),
             post(MINE, "Localize('COUNCIL_TASK_INTERACTION_CURRENT_YOU')"))),
), tail=(parts.answer(), parts.cost()))

# --- pedir un puesto en la corte ---
COURT_ITEM, POSITION = 'CourtTaskInteractionItem', 'CourtPositionType'
# La ventana muestra la aptitud de quien ocuparía el puesto: el destinatario si es de tu corte; si no, tú.
APTITUDE = (f'Select_CString(ObjectsEqual( GetPlayer.Self, {RECIPIENT}.GetLiege.Self ), '
            f'{RECIPIENT}.GetCourtPositionAptitude( {POSITION}.Self ), '
            f'{W}.GetPuppetOrActor.GetCourtPositionAptitude( {POSITION}.Self ))')
COURT_SHEET = variant(COURT, (
    # COURT_TASK_INTERACTION_WINDOW_SELECTED_TASK, rehecho con sus funciones.
    Scalar('position', join(["'Puesto elegido: '", f'{COURT}.GetSelectedPosition.CalcTriggeredNameNoTooltip( {COURT}.GetCourtOwner.Self )']),
           f'{COURT}.HasSelectedPosition', lazy=True),
    Scalar('position_none', "Localize('COURT_TASK_INTERACTION_WINDOW_SELECT_TASK')", f'Not({COURT}.HasSelectedPosition)'),
    Rows('posts', f'{COURT}.AccessPositions', join([
        f'{COURT_ITEM}.GetPositionName',
        optional(f'ObjectsEqual( {POSITION}.Self, {COURT}.GetSelectedPosition )', "', elegido'"),
        "', aptitud '", APTITUDE, "', salario '", f'{POSITION}.GetEmployerSalaryTextFor( GetPlayer )']),
         f'{POSITION}.GetEmployerSalaryBreakdownFor( GetPlayer )', context=f'{COURT_ITEM}.GetCourtPosition',
         action=Act(f'{COURT_ITEM}.Select')),
), options=f'{W}.HasOptions', tail=(parts.answer(),))

SHEET = REVOKE_SHEET
VARIABLES = SHEET.variables() + (main_tab_sheet.seen(SHEET),)


def markers(window: str, *extra: str) -> tuple[str, ...]:
    return (f'onclick = "[{window}.Send]"', f'enabled = "[{window}.CanSendOffer]"',
            f'tooltip = "[{window}.GetSendOfferTooltip]"',
            f'datacontext = "[{window}.GetCharacterInteractionConfirmationWindow]"', *extra)


WINDOWS = (
    ('game/gui/interaction_revoke_title.gui', 'revoke_titles_interaction_window',
     markers(REVOKE, f'text = "[{REVOKE}.GetRevokeTitleDescription]"', 'vbox_list_interaction_title_selection = {',
             'vbox_character_interaction_effects_simple = {', 'vbox_interaction_options = {', 'text_multi_on_decline_summary = {',
             f'visible = "[{W}.HasCost]"', f'tooltip = "[{REVOKE}.GetDomainLimitTooltip]"', 'IsHerder( Title.GetHolder )'),
     REVOKE_SHEET),
    ('game/gui/interaction_grant_titles.gui', 'grant_titles_interaction_window',
     markers(GRANT, f'text = "[{GRANT}.GetGrantTitleDescription]"', 'vbox_list_interaction_title_selection = {',
             'vbox_character_interaction_effects_simple = {', f'onclick = "[{GRANT}.OnTimedFilter]"',
             f'checked = "[{GRANT}.HasTimedFilter]"', f'datamodel = "[{GRANT}.GetAvailableGrantGovernments]"',
             f'onclick = "[{GRANT}.SelectGovernmentType( GovernmentType.Self )]"',
             f'onclick = "[{GRANT}.SelectDefaultGovernmentType]"', f'text = "[{GRANT}.GetExtraAcceptEffectDescription]"'),
     GRANT_SHEET),
    ('game/gui/interaction_blackmail.gui', 'blackmail_interaction_window',
     markers(BLACKMAIL, f'datamodel = "[{BLACKMAIL}.GetSecretItems]"', f'onclick = "[{BS}.OnClick]"',
             f'enabled = "[{BS}.IsEnabled]"', f'text = "[{BS}.GetSecret.GetName]"', 'vbox_character_interaction_effects = {',
             'INTRIGUE_WINDOW_SECRET_EXPOSE'),
     BLACKMAIL_SHEET),
    ('game/gui/interaction_council_task.gui', 'council_task_interaction_window',
     markers(COUNCIL, f'datamodel = "[{COUNCIL}.AccessPositions]"', f'onclick = "[{TASK_ITEM}.Select]"',
             'datacontext = "[ActiveCouncilTask.GetCouncillor]"', 'text = "COUNCIL_TASK_INTERACTION_VACANT"',
             'enabled = "[Not( ObjectsEqual( Character.Self, GetPlayer ) )]"'),
     COUNCIL_SHEET),
    ('game/gui/interaction_court_task.gui', 'court_task_interaction_window',
     markers(COURT, f'datamodel = "[{COURT}.AccessPositions]"', f'onclick = "[{COURT_ITEM}.Select]"',
             f'text = "[{COURT_ITEM}.GetPositionName]"', 'text = "[CourtPositionType.GetEmployerSalaryTextFor( GetPlayer )]"',
             'vbox_interaction_options = {'),
     COURT_SHEET),
)
SOURCE = WINDOWS[0][0]


def build(game: Path, hud: str, session: str, bindings: dict[str, str]) -> tuple[str, dict[str, str]]:
    return main_tab_sheet.build_windows(SHEET, WINDOWS, game, hud, session, bindings, fresh=True)


def contract() -> dict[str, object]:
    return main_tab_sheet.contract(SPEC, SHEET, tab_source=None, shortcuts={
        'open': 'Intro (elegir o quitar un título, elegir un secreto o un puesto, alternar una opción)',
        'effects': 'Ctrl+1…3 (nativo: efectos al aceptar, bajo veto, al rechazar)',
        'confirm': 'Ctrl+Intro (enviar; el botón nativo cede Intro)', 'close': 'Escape (nativo)'})
