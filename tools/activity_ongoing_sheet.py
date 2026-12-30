"""Actividad en curso y su conclusión (activity_window, Alt+A) con el motor de hojas (0.23.0, AACAO1).

La abre el juego con cada evento de la actividad, y el jugador con Alt+A o desde Actividades (Mayús+F9). Es la ventana común de
todas las actividades: festín, cacería, boda, funeral… Tiene tres estados:

- **Evento abierto** (`ActivityWindow.HasActiveEvent`): el juego oculta el resto y muestra el evento, que lee la superficie de
  eventos (insert_claim). La hoja no toma el foco: `aac_ao_event`, que escribe el latido de la ventana, la mantiene cerrada
  (`open_now`), y al resolverse el evento lo toma. `SheetSpec.raw` sigue siendo «la ventana está abierta»: de él salen la
  cesión ante ventanas nativas y meta_info. `_show` supone que hay un evento hasta que el latido dice que no: así la hoja no
  habla antes que él.
- **En curso**: qué haces y cuánto falta, fases, última acción, lugar, intención, personajes, invitados y registro.
- **Conclusión** (`Activity.IsComplete`): el texto final, sus efectos, artefactos y rasgos ganados y si lograste tu intención.
  Cuenta como otra vista (identity): se anuncia al llegar.

Las piezas propias de la cacería son las de su `activity_window_widgets` (hunt.txt): probabilidad de éxito con su desglose,
artefactos y rasgos. El desglose es un valor de guion que solo existe en una cacería: cuelga de un contenedor con esa condición.

Escape cierra la ventana de encima: su cierre cede mientras la intención, los invitados o el registro están abiertos (0.16.1).
"""
from __future__ import annotations

from pathlib import Path

import breakdown_parts
import campaign_sheets
import main_tab_sheet
from gui_expr import any_of, decimal, num, signed, tick
from sheet_engine import Act, Category, NestedRows, Rows, Scalar, Sheet, sheet_options
from shortcut_diagnostics import join, set_value

SPEC = campaign_sheets.spec('activity_ongoing')
SOURCE = 'game/gui/window_activity.gui'
ROOT = 'activity_window'
NOTICES = ('', 'open', 'category', 'native', 'nativekey')
W, A = 'ActivityWindow', 'Activity'
VALID, EVENT = f'{A}.IsValid', f'{W}.HasActiveEvent'
EVENT_FLAG = f'{SPEC.prefix}event'
COMPLETE = f'{A}.IsComplete'
ONGOING = f'Not({COMPLETE})'
SHORT = f'{A}.GetShortNameNoTooltip'
PHASE, PLANNED = f'{A}.GetCurrentPhase', 'PlannedActivityPhase'
PHASE_NAME = f'{PHASE}.GetPhase.GetName'
LOCATION = f'{PHASE}.GetLocation'
PARTICIPANT = f'{A}.IsParticipant( Character.Self )'
INTENT = 'Character.GetInvolvedActivityIntent'
ACHIEVED = 'Character.GetCompletedIntents'
INDEX_OF, CURRENT = f'{A}.GetPhaseIndexOf( {PLANNED}.Self )', f'{A}.GetCurrentPhaseIndex'
PULSE = 'ActivityPulseEffect'
HUNT = "EqualTo_string( ActivityType.GetKey, 'activity_hunt' )"
NERGE = f"GreaterThan_CFixedPoint( {A}.MakeScope.Var('nerge_activity').GetValue, '(CFixedPoint)0' )"
HUNT_VALUE = "GuiScope.SetRoot( Activity.MakeScope ).GetScriptValueBreakdown( 'hunt_success_chance_value' )"
COMPLETION = 'AccessLocalPlayerCachedData.AccessActivityData'
EFFECTS = 'LocalPlayerActivityData.GetCompletionEffectsString'
BD = breakdown_parts.Breakdowns(SPEC.prefix, ('hunt',))


def state(name: str) -> str:
    return f"And({ONGOING}, Character.HasActivityState( '{name}' ))"


class HuntBreakdown(NestedRows):
    """Desglose de la probabilidad: el valor de guion solo se evalúa en una cacería y con el desglose desplegado.

    Como EditingCards del planificador, la presencia en la raíz es solo la condición. El modelo va completo, sin datacontext: cada
    fila es otro ValueBreakdown, y desde ella «ValueBreakdown.GetSubValues» serían sus hijos y no la lista (se saltaba filas).
    """

    def __init__(self) -> None:
        super().__init__('hunt_breakdown', f'{HUNT_VALUE}.GetSubValues', breakdown_parts.TEXT, 'ValueBreakdown.GetSubValues',
                         breakdown_parts.TEXT, numbered=False)

    def present(self, sheet: Sheet) -> str:
        return f"And({HUNT}, {BD.open('hunt')})"

    def widgets(self, sheet: Sheet, session: str) -> str:
        return f'''widget = {{ name = aac_ao_hunt_scope size = {{ 1 1 }} alwaystransparent = yes
        visible = "[{self.present(sheet)}]"
        {NestedRows.widgets(self, sheet, session)}
    }}'''


def achieved(key: str) -> Rows:
    return Rows(key, ACHIEVED, join(["'Intención lograda: '", 'ActivityIntent.GetName']), 'ActivityIntent.GetDescription',
                context='ActivityIntentData.GetType', available=f'And({COMPLETE}, {PARTICIPANT})')


CATEGORIES = (
    Category('activity', "'Actividad'", (
        Scalar('title', join([f'{A}.GetNameNoTooltip', f"Select_CString({COMPLETE}, ': conclusión', '')"])),
        # --- en curso: el texto de estado de la barra inferior ---
        Scalar('state_travel', join(["'Vas de camino. Actividad: '", SHORT]), state('travel'), lazy=True),
        Scalar('state_passive', f"Select_CString(Or( ActivityType.IsOpenInvite, EqualTo_int32( {A}.GetNumWaitingForCharacters, '(int32)0' ) ), "
                                f"Concatenate('Esperando a que empiece la fase: ', {PHASE_NAME}), "
                                f"Concatenate('Esperando a los invitados. Faltan: ', IntToString({A}.GetNumWaitingForCharacters)))",
               state('passive'), lazy=True),
        Scalar('state_active', join(["'En marcha: '", PHASE_NAME]), state('active'), lazy=True),
        Scalar('time', join([f"Select_CString({A}.IsCurrentPhaseActive, 'La fase termina en ', 'La fase empieza en ')",
                             f'{A}.GetEstimatedProgressPhaseDate.GetTimeToDate']),
               f'And({ONGOING}, IsValidDate( {A}.GetProgressPhaseDate ))', lazy=True),
        # --- conclusión ---
        Scalar('conclusion', f'{A}.GetConclusionDescription( GetPlayer )', COMPLETE, lazy=True),
        Scalar('effects', f"Select_CString(StringIsEmpty( {EFFECTS} ), 'Sin efectos.', Concatenate('Efectos: ', {EFFECTS}))", COMPLETE,
               context=COMPLETION, lazy=True),
        Rows('artifacts', f"{A}.MakeScope.GetList( 'artifact_rewards' )", join(["'Artefacto obtenido: '", 'Artifact.GetNameNoTooltip']),
             context='Scope.Artifact', available=f'And({COMPLETE}, {HUNT})'),
        Rows('traits', f"{A}.MakeScope.GetList( 'trait_rewards' )", join(["'Rasgo obtenido: '", 'Trait.GetNameNoTooltip( GetPlayer )']),
             context='Scope.Trait', available=f'And({COMPLETE}, {HUNT})'),
        achieved('achieved'),
        Scalar('failed', join(["'Intención no lograda: '", 'ActivityIntent.GetName']),
               f'And({COMPLETE}, And({PARTICIPANT}, IsDataModelEmpty( {ACHIEVED} )))', 'ActivityIntent.GetDescription', context=INTENT, lazy=True),
        # --- cacería ---
        Scalar('hunt', f"Select_CString({NERGE}, 'Gran cacería nómada: su progreso especial no tiene lectura todavía', "
                       + join(["'Probabilidad de éxito: '", decimal(f"{A}.MakeScope.Var( 'hunt_success_chance' ).GetValue"), "' %'", BD.hint('hunt')]) + ')',
               HUNT, lazy=True, action=BD.act('hunt')),
        HuntBreakdown(),
        # --- intención, fases y marcha ---
        Scalar('intent', join(["'Tu intención: '", 'ActivityIntent.GetName', "'. Intro: cambiar'"]), f'And({ONGOING}, {PARTICIPANT})',
               'ActivityIntent.GetDescription', context=INTENT, lazy=True,
               action=Act("ToggleGameViewData( 'activity_intent_selection', GetPlayer )", enabled=f'Not( {EVENT} )', reread=False)),
        Scalar('phases_label', "'Fases:'", ONGOING),
        Rows('phases', f'{A}.GetPlannedPhases',
             join([f'{PLANNED}.GetPhase.GetName', f"Select_CString(EqualTo_int32( {INDEX_OF}, {CURRENT} ), ', actual', "
                                                  f"Select_CString(LessThan_int32( {INDEX_OF}, {CURRENT} ), ', pasada', ', próxima'))"]),
             join([f'{PLANNED}.GetPhase.GetName', "'. '", f'{PLANNED}.GetPhase.GetDescription( {A}.Self )']), available=ONGOING),
        Scalar('pulse', join(["'Última acción: '", f'{PULSE}.GetTitle', "'. '", f'{PULSE}.GetEffectText']),
               f'And({ONGOING}, {W}.GetLastWeeklyPulseEffectData.IsValid)', context=f'{W}.GetLastWeeklyPulseEffectData', lazy=True),
        Scalar('next_pulse', join(["'Próxima acción posible en '", num(f'Subtract_int32( DaysPerWeek, GetTicksSinceLastProgress( {A}.GetID, DaysPerWeek ) )'),
                                   "' días'"]), f'And({ONGOING}, {A}.IsCurrentPhaseActive)', lazy=True),
        Scalar('location', join(["'Lugar: '", f'{LOCATION}.GetBaronyNameExplicitlyNoTooltip', "'. Intro: mover la cámara'"]), ONGOING, lazy=True,
               action=Act(f'{LOCATION}.PanCameraTo', said=join(["'Cámara en '", f'{LOCATION}.GetBaronyNameExplicitlyNoTooltip']))),
        Scalar('characters_label', "'Personajes en la escena:'", f'And({ONGOING}, DataModelHasItems( {W}.GetCharacters ))'),
        Rows('characters', f'{W}.GetCharacters',
             join(['Character.GetUINameNoTooltip', "Select_CString(EqualTo_string( ActivityWindowCharacter.GetLabel, '' ), '', "
                                                   "Concatenate(', ', ActivityWindowCharacter.GetLabel))",
                   f"Select_CString(Character.IsLocalPlayer, '', Concatenate(', opinión ', {signed('Character.GetOpinionOf( GetPlayer )')}))"]),
             'Character.GetRelationToStringExtended( GetPlayer )', context='ActivityWindowCharacter.GetCharacter', person=True, available=ONGOING),
        Scalar('guests', join(["'Lista de invitados: '", num(f'GetDataModelSize( {A}.GetAttendingCharacters )'), "'. Intro: abrir'"]),
               action=Act(f"ToggleGameViewData( 'activity_guest_list', {A}.Self )", reread=False)),
        Scalar('log', join(["'Registro de la actividad. Entradas: '", num(f'GetDataModelSize( {A}.GetLogEntries )'), "'. Intro: abrir'"]),
               action=Act(f"ToggleGameViewData( 'activity_log', {A}.Self )", reread=False)),
        Scalar('close', f"Select_CString({COMPLETE}, 'Terminar. Intro', 'Cerrar esta vista. Intro. La actividad sigue')",
               action=Act(f'{W}.Close', reread=False)),
    )),
)
OPTIONS = sheet_options(SPEC)
OPTIONS['opened'] = f"And({OPTIONS['opened']}, Not(GetVariableSystem.HasValue('{EVENT_FLAG}', 'yes')))"


class OngoingSheet(Sheet):
    def window_widgets(self, session: str) -> str:
        # Ningún widget de la hoja existe hasta que hay una actividad: el ciclo de un widget corre una vez al crearse.
        return f'''widget = {{ name = aac_ao_scope size = {{ 1 1 }} alwaystransparent = yes
        visible = "[{VALID}]"
        {super().window_widgets(session)}
    }}'''


SHEET = OngoingSheet(
    **OPTIONS, root=W, root_widget='aac_activity_ongoing_sheet',
    identity=join([f'UIntToString({A}.GetID)', f"Select_CString({COMPLETE}, '/fin', '/curso')"]),
    categories=CATEGORIES, tabs=(), fixed_count=1, notices=NOTICES, valid=f'And({VALID}, Not({EVENT}))', linked=True,
    shared_keys=('confirm', 'confirm_2'))
VARIABLES = SHEET.variables() + BD.variables + (EVENT_FLAG, main_tab_sheet.seen(SHEET))
FINISH = 'blockoverride "close_activity_onclick"'
HEADER_CLOSE = 'blockoverride "button_close"'
CLOSE = f'onclick = "[{W}.Close]"'
MARKERS = (f'datacontext = "[{W}.GetActivity]"', FINISH, HEADER_CLOSE, 'text = "[Activity.GetConclusionDescription( GetPlayer )]"',
           f'datacontext = "[{COMPLETION}]"', 'datamodel = "[Character.GetCompletedIntents]"', f'datacontext = "[{W}.GetLastWeeklyPulseEffectData]"',
           "onclick = \"[ToggleGameViewData( 'activity_intent_selection', GetPlayer )]\"",
           "onclick = \"[ToggleGameViewData( 'activity_guest_list', Activity.Self )]\"", "onclick = \"[ToggleGameViewData( 'activity_log', Activity.Self )]\"")
# Ventanas que se abren encima de esta o del planificador y se cierran con el mismo Escape.
CHILD_OPEN = any_of([f"GetVariableSystem.HasValue('{prefix}open', 'yes')" for prefix in ('aac_ii_', 'aac_gu_', 'aac_lo_')])


def close_after(source: str, header: str) -> int:
    """Final del onclick de cierre del blockoverride «header» (hay dos cierres: el de la cabecera y «Terminar»)."""
    if source.count(header) != 1:
        raise ValueError(f'Cierre nativo de la actividad no reconocido: {header}')
    start = source.index(header)
    at = source.index(CLOSE, start)
    if at - start > 200:
        raise ValueError(f'Cierre nativo de la actividad no reconocido: {header}')
    return at + len(CLOSE)


def beat() -> str:
    """Latido de la ventana: hay un evento, y la ventana está abierta (main_tab_sheet.watch la cierra si deja de latir)."""
    statements = '\n'.join((
        set_value(EVENT_FLAG, f"Select_CString({EVENT}, 'yes', '')"),
        set_value(SHEET.v('open'), "'yes'"), set_value(main_tab_sheet.seen(SHEET), "'yes'")))
    return f'''widget = {{ name = aac_ao_beat_scope size = {{ 1 1 }} alwaystransparent = yes
        visible = "[{VALID}]"
        widget = {{ name = aac_ao_beat size = {{ 1 1 }} alwaystransparent = yes
            {tick('aac_ao_beat', statements)}
        }}
    }}'''


def adapt_window(source: str, session: str) -> str:
    block = main_tab_sheet.root_block(source, ROOT)
    header, finish = close_after(source, HEADER_CLOSE), close_after(source, FINISH)
    # Entre _show y el primer latido se supone que hay un evento: lo hay casi siempre que el juego abre la ventana.
    supposed = [(at, at, '\n' + set_value(EVENT_FLAG, "'yes'", 'on_start')) for state_ in block.children
                if state_.kind == 'state' and state_.get('name') == '_show' for at in (state_.closing,)]
    return main_tab_sheet.adapt_root(source, SHEET, ROOT, MARKERS, session, [
        *main_tab_sheet.lifecycle(source, ROOT, SHEET.v('open')), *supposed, (block.closing, block.closing, '\n' + beat()),
        (header, header, f' enabled = "[Not({CHILD_OPEN})]"'),
        # «Terminar» hereda Intro de button_primary: con la hoja delante, Intro es de la fila enfocada.
        (finish, finish, f' enabled = "[{SHEET.ceded_guard()}]"')])


def build(game: Path, hud: str, session: str, bindings: dict[str, str]) -> tuple[str, dict[str, str]]:
    return main_tab_sheet.build(SHEET, SOURCE, adapt_window, game, hud, session, bindings, beating=True)


def contract() -> dict[str, object]:
    return main_tab_sheet.contract(SPEC, SHEET, tab_source=None, shortcuts={
        'window': 'Alt+A (nativo)', 'open': 'Intro (cambiar la intención, invitados, registro, ficha de un personaje)', 'close': 'Escape (nativo)'})
