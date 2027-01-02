"""Cambiar una ley (law_change_window, window_change_law.gui) con el motor de hojas (0.31.0, AACCG1): docs/leyes-0.31.0.md.

Se abre con Intro sobre una ley de la pestaña Leyes de Mi señorío (F2, Ctrl+3) y desde las ventanas de una república. Una
categoría por zona de la ventana:

- Leyes: las que se pueden elegir, con los títulos de la ventana (varios herederos, nombramiento, electivas, un heredero).
  Intro elige (GuiLaw.SetSelected); Mayús+V lee sus efectos y, si no se puede promulgar, el motivo.
- Ley elegida: nombre, efectos, coste y «Cambiar ley» o «Proponer ley». Ctrl+Intro las pulsa desde cualquier fila: los
  botones del juego ceden Intro. Promulgar abre la confirmación del juego, que lee la hoja game_dialog.
- Votación (repúblicas): la ley propuesta, qué sustituiría, los votos necesarios, el tiempo y el voto propio.
- Quién aprueba y quién se opone: vasallos poderosos o miembros de la asamblea, cada uno con lo que muestra su retrato.

Ningún dato de la votación se lee sin votación: su objeto sería nulo y And no cortocircuita. Sin lectura: la aspiración de la
casa de cada miembro de la asamblea y el menú de interacciones de asamblea de su tarjeta.
Apertura con latido: la raíz hereda sus _show/_hide de una plantilla.

0.31.1 (volcado ck3_20270102_091812, docs/leyes-0.31.0.md): al cerrarse, la ventana libera sus leyes y se desvanece unos 0,25 s. En
ese tiempo CK3 no vuelve a evaluar los `visible`, pero los ciclos (`state`) siguen corriendo: el de 0,2 s leyó la ley elegida, ya
liberada, y cerró el juego. Por eso:
- ningún ciclo que lata con la hoja quieta lee la ventana: lee variables (FACTS), que mantienen widgets cuyo `visible` lleva la
  condición nativa y cuyo ciclo solo escribe una constante;
- Escape y «Cancelar» callan la hoja (SHUT) y pulsan LawChangeWindow.Close 0,1 s después, con todos los ciclos parados.
"""
from __future__ import annotations

from pathlib import Path

import campaign_sheets
import courtier_item as card
import main_tab_sheet
from gui_expr import ACTIVE, has_items, num, size, tick, years
from gui_source import parse
from sheet_engine import Act, Category, Rows, Scalar, Sheet, Variant, sheet_options
from shortcut_diagnostics import get, join, set_value

SPEC = campaign_sheets.spec('law_change')
SOURCE = 'game/gui/window_change_law.gui'
ROOT = 'law_change_window'
NOTICES = ('', 'open', 'category', 'native', 'nativekey')
W = 'LawChangeWindow'
SELECTED = f'{W}.GetSelectedLaw'
GROUP = f'{W}.AccessLawGroup.GetLawGroup'
# --- qué parte de la ventana se ve ---
VOTING = f'{W}.HasVotingSession'
PROPOSED = f"And({VOTING}, {W}.IsTabShown( 'proposed_law' ))"
CHOOSING = f'Not({PROPOSED})'
CHANGEABLE = f'And({SELECTED}.CanManuallyChange, Not({VOTING}))'
BY_VOTE = f'{W}.ChangeWithVotingSession'
ENACTING = f'And({CHANGEABLE}, Not({BY_VOTE}))'
PROPOSING = f'And({CHANGEABLE}, {BY_VOTE})'
POWERFUL = f'And({W}.LawUsesPowerfulVassalApproval, GetPlayer.HasVassals)'
ASSEMBLY = f'And({SELECTED}.ShouldBeApproved, {W}.RulerHasAssembly)'


def when(condition: str, *parts: str) -> str:
    return f"Select_CString({condition}, {join(list(parts))}, '')"


def after(value: str) -> str:
    return f"Select_CString(EqualTo_string({value}, ''), '', Concatenate('. ', {value}))"


# --- leyes que se pueden elegir (vbox_select_law_section) ---
LAW_NAME = 'Law.GetNameNoTooltip'
EFFECTS = after('Law.GetEffectDescription')
BLOCKED = 'And(Not(GuiLaw.IsEnacted), Not(GuiLaw.CanEnactOrPropose))'
MARKS = (when('GuiLaw.IsSelected', "', elegida'"), when('GuiLaw.IsEnacted', "', vigente'"))
COST = when('And(GuiLaw.HasCost, Not(GuiLaw.IsEnacted))', "'. Coste: '", 'GuiLaw.GetShortCostString')
SELECT = Act('GuiLaw.SetSelected', enabled='Not(GuiLaw.IsSelected)', reason="'Ya está elegida'",
             said=join(["'Elegida: '", LAW_NAME, COST]))
# Durante una votación la ventana apaga la ley que se está votando.
SELECT_VOTING = Act('GuiLaw.SetSelected', enabled=f'And(Not(GuiLaw.IsSelected), Not({W}.IsCurrentlyProposedLaw( GuiLaw.Self )))',
                    reason="Select_CString(GuiLaw.IsSelected, 'Ya está elegida', 'Es la ley que se está votando')",
                    said=join(["'Elegida: '", LAW_NAME]))


def choice(description: str) -> tuple[str, str]:
    """Texto y detalle sin votación. El motivo es el tooltip del botón de la ventana, que solo lo da para la elegida."""
    return (join([LAW_NAME, *MARKS, when(BLOCKED, "', no disponible'"), COST]),
            join([LAW_NAME, when(BLOCKED, "'. No disponible: '", description), EFFECTS]))


def laws(key: str, label: str | None, getter: str) -> tuple:
    model = f'{W}.{getter}'
    rows = Rows(key, model, "''", context='GuiLaw.GetLaw', available=CHOOSING, lazy=True, variants=(
        Variant(f'And(Not({VOTING}), Not({BY_VOTE}))', *choice('GuiLaw.GetCanEnactDescription'), SELECT),
        Variant(f'And(Not({VOTING}), {BY_VOTE})', *choice('GuiLaw.GetCanProposeDescription'), SELECT),
        Variant(VOTING, join([LAW_NAME, *MARKS, when(f'{W}.IsCurrentlyProposedLaw( GuiLaw.Self )', "', ley propuesta'")]),
                join([LAW_NAME, EFFECTS]), SELECT_VOTING)))
    header = (Scalar(key + '_header', label, f'And({CHOOSING}, {has_items(model)})'),) if label else ()
    return (*header, rows)


HOUSE = f'{W}.GetDynastyHouse'
HOUSE_UNITY = join(["'Unidad de la casa: '", num(f'{HOUSE}.GetHouseUnityValue'), "'. Etapa: '",
                    f'{HOUSE}.GetCurrentHouseUnityStage.GetNameNoTooltip'])
# Las pestañas solo existen durante una votación; Ctrl+1 y Ctrl+2 son las teclas del juego.
TAB_TEXT = (f"Select_CString({PROPOSED}, 'Pestaña Ley propuesta. Intro: ver otras leyes', "
            "'Pestaña Otras leyes. Intro: ver la ley propuesta')")
TABS = tuple(Act(f'{W}.OnTabChanged', enabled=shown, then=(f"{W}.SetTab( '{target}' )",), reread=False)
             for shown, target in ((PROPOSED, 'other_laws'), (CHOOSING, 'proposed_law')))
# La primera fila dice el título de la ventana: al abrir una hoja no se anuncia el nombre de la categoría.
HEADING = join([when(f'Not({VOTING})', "'Cambiar '", f'{GROUP}.GetName', "'. '"), "'Leyes disponibles. Intro: elegir'"])
CHOICE = Category('law_choice', "'Leyes'", (
    Scalar('voting_title', join(["'Votación: '", f'{W}.GetProposedLawGroup.GetName']), VOTING, lazy=True),
    Scalar('law_tabs', TAB_TEXT, VOTING, action=TABS, lazy=True),
    Scalar('choice_heading', HEADING, CHOOSING),
    *laws('partition', "'Varios herederos del señorío'", 'GetPartitionLaws'),
    *laws('appointment', "'Sucesión por nombramiento'", 'GetAppointmentLaws'),
    *laws('elective', "'Sucesión electiva'", 'GetElectiveLaws'),
    *laws('single_heir', "'Un solo heredero del señorío'", 'GetSingleHeirLaws'),
    *laws('other', None, 'GetOtherLaws'),
    Scalar('house_unity', HOUSE_UNITY, f'And({CHOOSING}, And({HOUSE}.IsValid, {HOUSE}.HasHouseUnity))', lazy=True),
))

# --- la ley elegida (vbox_law_desc y los botones) ---
SUBNAME = when('Law.HasSubName', "'. '", 'Law.GetSubName')
LAW_CONTEXT = f'{SELECTED}.GetLaw'
CANNOT = ', no disponible. Mayús+V lee el motivo'


def reason(description: str) -> str:
    """Motivo del botón; el juego puede no dar ninguno (la ley vigente)."""
    return (f"Select_CString(EqualTo_string({description}, ''), "
            f"Select_CString({SELECTED}.IsEnacted, 'Es la ley vigente', 'No se puede cambiar'), {description})")


ENACT_REASON, PROPOSE_REASON = reason(f'{SELECTED}.GetCanEnactDescription'), reason(f'{SELECTED}.GetCanProposeDescription')


def button_tooltip(can: str, description: str, why_not: str) -> str:
    """Mayús+V sobre el botón: con la ley disponible, el tooltip tal cual; el motivo de relleno solo si no se puede."""
    return f'Select_CString({SELECTED}.{can}, {SELECTED}.{description}, {why_not})'


ENACT = Act(f'{SELECTED}.Enact', enabled=f'{SELECTED}.CanEnact', reason=ENACT_REASON, reread=False,
            said=join(["'Promulgando '", f'{LAW_CONTEXT}.GetNameNoTooltip']))
PROPOSE = Act(f'{SELECTED}.Propose', enabled=f'{SELECTED}.CanPropose', reason=PROPOSE_REASON, reread=False,
              said=join(["'Proponiendo '", f'{LAW_CONTEXT}.GetNameNoTooltip']))
CHOSEN = Category('law_selected', "'Ley elegida'", (
    Scalar('selected_name', join([LAW_NAME, SUBNAME, f"Select_CString({SELECTED}.IsEnacted, ', vigente', '')"]), context=LAW_CONTEXT),
    Scalar('selected_effects', join(["'Efectos: '", 'Law.GetEffectDescription']), context=LAW_CONTEXT),
    Scalar('clan', "Localize('LAW_CHANGE_WINDOW_CLAN_DESC')",
           f"And(Not({VOTING}), And(Not({SELECTED}.CanManuallyChange), GetPlayer.GetGovernment.IsType( 'clan_government' )))"),
    Scalar('selected_cost', join(["'Coste: '", f'{SELECTED}.GetShortCostString']), CHANGEABLE, f'{SELECTED}.GetCostDescription'),
    Scalar('enact', f"Select_CString({SELECTED}.CanEnact, 'Cambiar ley: Ctrl+Intro', 'Cambiar ley{CANNOT}')", ENACTING,
           button_tooltip('CanEnact', 'GetCanEnactDescription', ENACT_REASON), lazy=True),
    Scalar('propose', f"Select_CString({SELECTED}.CanPropose, 'Proponer ley: Ctrl+Intro', 'Proponer ley{CANNOT}')", PROPOSING,
           button_tooltip('CanPropose', 'GetCanProposeDescription', PROPOSE_REASON), lazy=True),
), CHOOSING)

# --- votación en curso (vbox_ongoing_voting_session y widget_ongoing_session_voting) ---
SESSION_CONTEXT = f'{W}.GetVotingSession'
CAN_VOTE = 'VotingSession.CanVote( GetPlayer.Self )'


def vote(key: str, label: str, command: str, voted: str) -> Scalar:
    """Un voto se puede cambiar mientras dura la votación: Intro, no Ctrl+Intro."""
    return Scalar(key, join([f"'{label}'", when(f'{W}.{voted}( GetPlayer )', "', tu voto'"),
                             f"Select_CString({CAN_VOTE}, '. Intro: votar', ', no disponible')"]), PROPOSED,
                  context=SESSION_CONTEXT, lazy=True,
                  action=Act(f'PostCommand( {W}.{command} )', enabled=CAN_VOTE, reason="'No puedes votar'",
                             said=f"'Voto enviado: {label}'"))


VOTES_NEEDED = join(["'Votos necesarios para aprobar: '", num(f'{W}.GetApprovalThreshold'), "' ('", num(f'{W}.GetApprovalThresholdPercent'), "'%)'"])
BALLOT = Category('law_proposed', "'Ley propuesta'", (
    Scalar('proposed_name', join([LAW_NAME, SUBNAME]), PROPOSED, context=f'{W}.GetProposedLaw', lazy=True),
    Scalar('substituted', join(["'Si se aprueba, sustituye a '", f'{W}.GetCurrentLaw.GetLaw.GetNameNoTooltip']), PROPOSED, lazy=True),
    Scalar('proposed_effects', join(["'Efectos: '", 'Law.GetEffectDescription']), PROPOSED, context=f'{W}.GetProposedLaw', lazy=True),
    vote('approve', 'Aprobar', 'ApproveProposal', 'HasVotedApprove'),
    vote('reject', 'Rechazar', 'RejectProposal', 'HasVotedReject'),
    Scalar('votes_to_pass', VOTES_NEEDED, PROPOSED, lazy=True),
    Scalar('time_left', join(["'Tiempo de votación restante: '", 'VotingSession.GetTimeRemaining']), PROPOSED,
           context=SESSION_CONTEXT, lazy=True),
), PROPOSED)

# --- quién aprueba y quién se opone ---
APPROVING, DISSENTING = f'{W}.GetApprovingMembers', f'{W}.GetDissentingMembers'
RELATION = 'Character.GetRelationToString(GetPlayer)'
PERSON = join(['Character.GetUINameNoTooltip', "', '", years('Character.GetAge'), card.dead(),
               when(f"Not(EqualTo_string({RELATION}, ''))", "', '", RELATION), *card.portrait()])
# F1 está una capa por debajo: su ficha solo toma el foco si esta ventana se cierra (como los pretendientes).
# El cierre pasa por SHUT, como Escape: «yes» calla la hoja y pide cerrar; «done», ya cerrada. Solo lo vacía la ventana siguiente
# al crearse (y realm_laws.CHANGE antes de abrirla): si lo vaciara la toma del foco, un Escape anterior a ella reanudaría los ciclos
# de una ventana que se cierra (0.31.2, sesión 4d588648, un error en error.log).
SHUT = 'aac_cg_shut'
CLOSE = (f"GetVariableSystem.Set( '{SHUT}', 'yes' )",)


def members(key: str, model: str, label: str, said: str, why: str, available: str, context: 'tuple[str, ...] | None' = None) -> tuple:
    return (Scalar(key + '_count', join([f"'{label}: '", num(size(model))]), available),
            Rows(key + '_rows', model, join([PERSON, "'. '", said]), join([*card.portrait_detail(), "'. '", why]),
                 context=context, person=True, person_then=CLOSE, available=available))


SUPPORT_WHY = ("'Aprueba cualquier cambio de la ley de sucesión porque tiene una opinión positiva de ti, se siente intimidado por ti "
               "o está encarcelado.'")
OPPOSE_WHY = ("'Impide cualquier cambio de la ley de sucesión. Para que lo apruebe tiene que tener una opinión positiva de ti, "
              "sentirse intimidado por ti o estar encarcelado.'")
VASSALS = Category('law_vassals', "'Aprobación de vasallos poderosos'", (
    Scalar('vassals_rule', "'Todos los vasallos poderosos deben aprobar para cambiar cualquier ley de sucesión.'"),
    *members('vassals_for', APPROVING, 'Aprueban', "'Aprueba'", SUPPORT_WHY, POWERFUL),
    *members('vassals_against', DISSENTING, 'Se oponen', "'Se opone'", OPPOSE_WHY, POWERFUL),
), POWERFUL)
PROPOSER = f'{W}.IsProposer( Character.Self )'
REJECTS = f'Or({W}.HasVotedReject( Character.Self ), {W}.WouldVoteReject( Character.Self ))'
LAW_OPINION = f'Character.GetAiLawApprovalDesc( {LAW_CONTEXT} )'
THRESHOLD = Category('law_assembly', "'Asamblea'", (
    Scalar('votes_needed', VOTES_NEEDED, ASSEMBLY, lazy=True),
    *members('assembly_for', APPROVING, 'Aprueban', f"Select_CString({PROPOSER}, 'Proponente', 'Aprueba')", LAW_OPINION, ASSEMBLY),
    *members('assembly_against', DISSENTING, 'No aprueban',
             f"Select_CString({PROPOSER}, 'Proponente', Select_CString({REJECTS}, 'Se opone', 'Sin decidir'))", LAW_OPINION, ASSEMBLY),
), ASSEMBLY)
CATEGORIES = (CHOICE, CHOSEN, BALLOT, VASSALS, THRESHOLD)


# Condiciones de la ventana que necesita el ciclo de la hoja, cada una en su variable. Las compuestas van antes que sus partes.
FACTS = {
    'proposed': PROPOSED, 'voting': VOTING, 'manual': f'{SELECTED}.CanManuallyChange', 'by_vote': BY_VOTE, 'powerful': POWERFUL,
    'assembly': ASSEMBLY, 'unity': f'And({HOUSE}.IsValid, {HOUSE}.HasHouseUnity)',
    **{f'has_{g}': has_items(f'{W}.{g}') for g in ('GetPartitionLaws', 'GetAppointmentLaws', 'GetElectiveLaws', 'GetSingleHeirLaws',
                                                 'GetOtherLaws', 'GetApprovingMembers', 'GetDissentingMembers')}}


def fact(key: str) -> str:
    return f'aac_cg_is_{key}'


def from_facts(statements: str) -> str:
    """Las mismas sentencias con las variables en lugar de la ventana; falla si algo la sigue leyendo."""
    for key, native in FACTS.items():
        statements = statements.replace(native, f"GetVariableSystem.HasValue('{fact(key)}', 'yes')")
    if W in statements or 'GuiLaw' in statements:
        raise ValueError('El ciclo de la ventana de cambio de ley leería una ventana que puede estar cerrándose.')
    return statements


class LawChangeSheet(Sheet):
    """Ctrl+Intro pulsa el botón que muestra la ventana; cada uno solo existe cuando el juego lo muestra."""

    claims_once = True

    def variables(self) -> tuple[str, ...]:
        return super().variables() + (SHUT, *map(fact, FACTS))

    def claim_extra(self) -> list[tuple[str, str]]:
        return [(fact(key), f"Select_CString({native}, 'yes', '')") for key, native in FACTS.items()]

    def precompute(self, event: str = 'on_finish') -> str:
        # Con Re Pág y Av Pág (onclick) la ventana está abierta: se lee el dato del momento.
        statements = super().precompute(event)
        return from_facts(statements) if event == 'on_finish' else statements

    def jump_statements(self) -> str:
        return from_facts(super().jump_statements())

    def window_widgets(self, session: str) -> str:
        widgets = super().window_widgets(session)
        # El ciclo de trabajo espera a que las variables estén al día: su _show normal corre a los 0,01 s.
        quick = f'state = {{ name = _show duration = 0.01 next = {self.p}work_step'
        if widgets.count(quick) != 1:
            raise ValueError('Ciclo de trabajo de la hoja de cambio de ley no reconocido.')
        widgets = widgets.replace(quick, quick.replace('0.01', '0.2'))
        for key, native in FACTS.items():
            for value, condition in (('yes', native), ('', f'Not({native})')):
                name = f"{fact(key)}_{value or 'no'}"
                widgets += f'''widget = {{ name = {name} size = {{ 1 1 }} alwaystransparent = yes
        visible = "[{condition}]"
        {tick(name, set_value(fact(key), f"'{value}'"))}
    }}'''
        # Al callar la hoja se sigue latiendo: sin latido el HUD la daría por atascada con la ventana aún abierta (blocked), y otra
        # ley abierta enseguida no se leería. El foco se suelta por el camino normal, al desaparecer la ventana.
        widgets += f'''widget = {{ name = aac_cg_keep size = {{ 1 1 }} alwaystransparent = yes
        visible = "[And({ACTIVE}, And({self.focus}, Not(IsPauseMenuShown)))]"
        {tick('aac_cg_keep', set_value(self.v('alive'), "'yes'"))}
    }}'''
        return widgets + f'''widget = {{ name = aac_cg_closer size = {{ 1 1 }} alwaystransparent = yes
        state = {{ name = aac_cg_born trigger_on_create = yes duration = 0.01 {set_value(SHUT, "''")} }}
        state = {{ name = aac_cg_close trigger_when = "[GetVariableSystem.HasValue('{SHUT}', 'yes')]" duration = 0.1
            {set_value(SHUT, "'done'")}
            {set_value(self.v('char'), "''")}
            on_finish = "[{W}.Close]" }}
    }}'''

    @property
    def acts(self) -> tuple[Act, ...]:
        return (*super().acts, ENACT, PROPOSE)

    def confirm_buttons(self) -> str:
        def shown(name: str, condition: str, content: str) -> str:
            return f'''widget = {{ name = {self.p}{name} size = {{ 1 1 }} alwaystransparent = yes
        visible = "[{condition}]"
        {content}
    }}'''
        refusal = f"Select_CString({VOTING}, 'Hay una votación en curso', 'Esta ley no se puede cambiar así: mira en Ley elegida')"
        unable = Act("GetVariableSystem.Clear( 'aac_cg_none' )", enabled="'(bool)no'", reason=refusal)
        return '\n'.join((
            shown('confirm_enact', ENACTING, self.ctrl_buttons(f'{self.p}enact_key', self.live, (ENACT,))),
            shown('confirm_propose', PROPOSING, self.ctrl_buttons(f'{self.p}propose_key', self.live, (PROPOSE,))),
            shown('confirm_none', f'Not({CHANGEABLE})', self.ctrl_buttons(f'{self.p}none_key', self.live, (unable,)))))


SHEET = LawChangeSheet(
    **sheet_options(SPEC), root=W, root_widget='aac_law_change_sheet', identity="'law'", valid=f"EqualTo_string({get(SHUT)}, '')",
    categories=CATEGORIES, tabs=(), fixed_count=len(CATEGORIES), notices=NOTICES,
    ceded=(f'[{SELECTED}.Enact]', f'[{SELECTED}.Propose]'),
    # Ctrl+1 y Ctrl+2 (nativos) o el fin de una votación cambian lo que se ve: el cursor va a una fila que existe.
    jumps=((f"Select_CString({PROPOSED}, 'proposed', 'other')", f"Select_CString({VOTING}, 'law_tabs', 'choice_heading')",
            "'law_choice'"),))
VARIABLES = SHEET.variables() + (main_tab_sheet.seen(SHEET),)
MARKERS = (
    f'onclick = "[{W}.Close]"', *(f'datamodel = "[{W}.{g}]"' for g in (
        'GetPartitionLaws', 'GetAppointmentLaws', 'GetElectiveLaws', 'GetSingleHeirLaws', 'GetOtherLaws', 'GetApprovingMembers',
        'GetDissentingMembers')),
    'onclick = "[GuiLaw.SetSelected]"', f'datacontext = "[{LAW_CONTEXT}]"', f'datacontext = "[{W}.GetProposedLaw]"',
    f'visible = "[And( {W}.LawUsesPowerfulVassalApproval, GetPlayer.HasVassals )]"', f'enabled = "[{SELECTED}.CanEnact]"',
    f'visible = "[And( {SELECTED}.CanManuallyChange, Not( {W}.HasVotingSession ) )]"', f'visible = "[Not( {BY_VOTE} )]"')


def adapt_window(source: str, session: str) -> str:
    """Escape y «Cancelar» pulsan el mismo LawChangeWindow.Close 0,1 s después, cuando la hoja ya no lee nada.

    0.31.2: el latido para al pedir el cierre y no al acabar el fundido, para que Mi señorío responda antes.
    """
    def closers(block) -> list:
        return [p for p in block.properties if p.key == 'onclick' and p.value == f'[{W}.Close]'] + [
            p for child in block.children for p in closers(child)]
    found = closers(parse(source))
    if len(found) != 2:
        raise ValueError('Botones de cierre de la ventana de cambio de ley no reconocidos.')
    extra = [(p.start, p.end, f'''onclick = "[{CLOSE[0]}]"''') for p in found]
    return main_tab_sheet.adapt_beating(source, SHEET, ROOT, MARKERS, session, extra, states=False,
                                        condition=f"EqualTo_string({get(SHUT)}, '')")


def build(game: Path, hud: str, session: str, bindings: dict[str, str]) -> tuple[str, dict[str, str]]:
    return main_tab_sheet.build(SHEET, SOURCE, adapt_window, game, hud, session, bindings, beating=True, fresh=True)


def contract() -> dict[str, object]:
    return main_tab_sheet.contract(SPEC, SHEET, tab_source=None, shortcuts={
        'open': 'Intro (elegir la ley; sobre un vasallo o miembro, su ficha, que cierra esta ventana)',
        'confirm': 'Ctrl+Intro (Cambiar ley o Proponer ley; la confirmación la lee la hoja de diálogos)',
        'tabs': 'Ctrl+1 y Ctrl+2 (nativos, solo durante una votación)', 'close': 'Escape (nativo, vuelve a Mi señorío)'})
