"""Ventana de sucesión (window_succession_event.gui) con el motor de hojas (0.15.0, AACSU1).

Aparece sola al morir, abdicar o retirarse el gobernante, y también al llegar la fecha final (docs/elegir-y-sucesion-0.15.0.md).
El archivo tiene dos raíces con el mismo contexto SuccessionEventWindow: la ventana (succession_event_window) y la de elegir
otro destino (succession_select_destiny_window), que se abre encima. Cada una lleva su variante de la hoja, con el mismo
foco, buzón y teclas: la primera calla mientras la segunda está abierta (IsSelectDestinyOpen), se oculte o no por debajo.

- Sucesión: qué ha pasado, quién ha muerto y cuánto se jugó, el heredero y los botones. «Continuar como …» es Ctrl+Intro
  desde cualquier fila (los botones nativos ceden Intro); los demás, Intro sobre su fila.
- Títulos: los heredados y los perdidos, por heredero. La ventana los pone en pestañas animadas; la hoja, en categorías
  (Re Pág y Av Pág), sin tocar las pestañas.
- Linaje: los personajes jugados. La misma ventana se abre desde el juego solo para consultar el linaje (IsLineage): Escape
  la cierra. En la sucesión no hay Escape nativo y no se anuncia.
- Elegir otro destino: los candidatos con su interés y los destinos al azar. El juego no dice quién hay tras un destino al
  azar: la hoja solo lee su tipo.

El candidato, el heredero o la dinastía pueden faltar: sus datos cuelgan de contenedores visibles solo cuando existen (lazy).
"""
from __future__ import annotations

from pathlib import Path

import campaign_sheets
import list_text
import main_tab_sheet
from gui_expr import YES, has_items, num, size, years
from gui_source import apply_edits, parse
from interaction_parts import optional
from sheet_engine import Act, Category, NestedRows, Rows, Scalar, Sheet, Variant, sheet_options, window_output
from shortcut_diagnostics import get, join, set_value

SPEC = campaign_sheets.spec('succession')
SOURCE = 'game/gui/window_succession_event.gui'
MAIN_ROOT, DESTINY_ROOT = 'succession_event_window', 'succession_select_destiny_window'
NOTICES = ('', 'open', 'category', 'native', 'nativekey')
W = 'SuccessionEventWindow'
DEAD, HEIR = f'{W}.GetDeadCharacter', f'{W}.GetPlayerHeir'
SUCCESSION, LINEAGE = f'{W}.IsSuccession', f'{W}.IsLineage'
DESTINY_OPEN = f'{W}.IsSelectDestinyOpen'
HAS_HEIR = f'And({SUCCESSION}, {HEIR}.IsValid)'
NO_HEIR = f'And({SUCCESSION}, Not({HEIR}.IsValid))'
PLAYING = f'And({SUCCESSION}, Not({W}.IsEndDateReached))'
# onclick nativos cuyos botones heredan Intro o cambian de ventana.
CONTINUE = "PdxGuiTriggerAllAnimations('ruler_transition_reset')"
TOGGLE, CONFIRM = f'{W}.ToggleSelectDestinyOpen', f'{W}.ConfirmSelectDestinyCharacter'
CEDED = (f'[{CONTINUE}]', f'[{TOGGLE}]', f'[{CONFIRM}]')
CLOSE_RANDOM = "GetVariableSystem.Clear( 'random_destiny_expanded' )"
CLERICAL = "GetPlayer.GetGovernment.IsType('ecclesiastical_government')"


def name(character: str) -> str:
    return f'{character}.GetShortUINameNotMeNoTooltip'


def person(character: str) -> str:
    """LEGACY_NAME: «Ylva, 28 años»."""
    return join([name(character), "', '", years(f'{character}.GetAge')])


# LEGACY_REIGN y LEGACY_REIGN_TT, con el LegacyItem del contexto.
REIGN = join(["'. Jugado: '", num('LegacyItem.GetStartDate.GetYear'), "' a '", num('LegacyItem.GetEndDate.GetYear'),
              "' ('", 'LegacyItem.GetReignLength', "')'"])
REIGN_DETAIL = join(["'Jugado entre '", 'LegacyItem.GetStartDate.GetString', "' y '", 'LegacyItem.GetEndDate.GetString'])
CONTINUE_AS = join(["'Continuar como '", name(f'{W}.GetContinueAsCharacter')])
RETIRED = f"{DEAD}.MakeScope.Var('retired_as_house_head').IsSet"


def button(key: str, label: str, shown: str, action: str, *, enabled: str = YES, detail: str = "''", reason: str = "''",
           then: tuple[str, ...] = ()) -> Scalar:
    """Un botón de la ventana como fila: Intro hace su clic. No se relee: abre otra ventana o cierra esta."""
    text = label if enabled == YES else join([label, optional(f'Not({enabled})', "', no disponible'")])
    return Scalar(key, text, shown, detail, lazy=True, action=Act(action, then=then, enabled=enabled, reason=reason, reread=False))


SUMMARY = Category('succession', "'Sucesión'", (
    # Todo cuelga de su condición: la variable del retirado y los textos solo tienen sentido con un gobernante caído.
    # GetDeadDesc va en la misma fila porque depende de GetDeadCharacter.IsAlive, y la ventana solo lo consulta en la
    # sucesión: como «visible» de otra fila lo evaluarían Arriba y Abajo también al consultar el linaje, sin fallecido.
    Scalar('header', join([f"Select_CString(And(Not({W}.IsEndDateReached), {RETIRED}), "
                           f"Localize('SUCCESSION_EVENT_WINDOW_HEADING_RETIRED'), {W}.GetHeader)",
                           optional(f'And(Not({W}.IsEndDateReached), Not({DEAD}.IsAlive))', join(["'. '", f'{W}.GetDeadDesc']))]),
           SUCCESSION, lazy=True),
    # SUCCESSION_EVENT_WINDOW_HEADING_LINEAGE.
    Scalar('lineage_header', join(["'Linaje de '", name(HEIR)]), LINEAGE, lazy=True),
    Scalar('heir_description', f'{W}.GetHeirDesc', PLAYING, lazy=True),
    # SUCCESSION_EVENT_WINDOW_END_DATE_DESC, rehecho con sus funciones.
    Scalar('end_description', join([
        "'Se ha alcanzado la fecha de finalización del juego. '", f"{DEAD}.Custom('GameOverMessageInterfaceDuration')", "' '",
        f"{DEAD}.Custom('GameOverMessageInterfaceSplendor')", "'. '", f"{DEAD}.Custom('GameOverMessageNotableAchievements')"]),
           f'And({SUCCESSION}, {W}.IsEndDateReached)', lazy=True),
    Scalar('dead', join([person('LegacyItem.GetCharacter'), REIGN]), SUCCESSION, REIGN_DETAIL, lazy=True,
           context=f'{W}.GetDeadCharacterLegacy'),
    Scalar('heir', join(["'Puedes seguir jugando como '", person(HEIR),
                         optional(f"Not(EqualTo_string({HEIR}.GetSuccessionRelation( {DEAD} ), ''))",
                                  join(["', '", f'{HEIR}.GetSuccessionRelation( {DEAD} )'])),
                         optional(f'{HEIR}.IsAtWar', "', en guerra'"),
                         optional(f'Not({HEIR}.GetPlayerHeir.IsValid)', "', sin heredero propio'")]), HAS_HEIR, lazy=True),
    # SUCCESSION_NO_HEIR (con el gobernante muerto; una sola fila, por lo mismo) y SUCCESSION_DYNASTY_INFO.
    Scalar('dynasty', join([optional(f'Not({DEAD}.IsAlive)', join(["'Sin heredero: tu linaje se ha extinguido tras '",
                                                                   f'{W}.GetPlayedLength', "'. '"])), 'Dynasty.GetName', "', '", num(f'{W}.GetStartDate.GetYear'), "' a '", num(f'{W}.GetEndDate.GetYear'),
                            "'. Miembros: '", num('Dynasty.GetNumberOfMembers'), "', jugados: '", num(f'{W}.GetNumberOfPlayed'),
                            "'. '", 'Dynasty.GetPrestigeLevelName', "'. Casas: '", num(size('Dynasty.GetDynastyHouses'))]),
           NO_HEIR, lazy=True, context=f'{DEAD}.GetDynasty'),
    Scalar('continue', join([CONTINUE_AS, "': Ctrl+Intro'"]), HAS_HEIR, lazy=True),
    button('destiny', f"Select_CString({CLERICAL}, Localize('SUCCESSION_EVENT_RETURN_TO_DYNASTY'), "
                      "Localize('SUCCESSION_EVENT_WINDOW_SELECT_DESTINY'))", HAS_HEIR, TOGGLE,
           enabled=f'{W}.HasSelectDestinyCharacters', reason="Localize('SUCCESSION_EVENT_WINDOW_SELECT_DESTINY_NO_OPTIONS_TT')",
           detail=f"Select_CString({CLERICAL}, Localize('SUCCESSION_EVENT_RETURN_TO_DYNASTY_TT'), "
                  f"Select_CString({W}.HasSelectDestinyCharacters, Localize('SUCCESSION_EVENT_WINDOW_SELECT_DESTINY_TT'), "
                  "Localize('SUCCESSION_EVENT_WINDOW_SELECT_DESTINY_NO_OPTIONS_TT')))"),
    button('change', "Localize('SUCCESSION_EVENT_WINDOW_CHANGE_CHARACTER')", f'And({NO_HEIR}, {W}.CanChangeCharacter)',
           f'{W}.ChooseNewCharacter'),
    button('observer', "Localize('SUCCESSION_EVENT_WINDOW_OBSERVER')", f'And({NO_HEIR}, {W}.CanChangeCharacter)',
           f'{W}.GoToObserver'),
    button('menu', f'{W}.GetExitName', NO_HEIR, f'{W}.GoToMenu', detail=f'{W}.GetExitTooltip'),
))

INHERITED, LOST = f'{W}.GetInheritedTitles', f'{W}.GetLostTitles'
LOST_ITEM = 'SuccessionEventWindowLostTitlesItem'
TITLES = Category('titles', "'Títulos'", (
    Scalar('inherited_label', join(["Localize('SUCCESSION_INHERITED_TITLES')", "': '", num(size(INHERITED))]), has_items(INHERITED)),
    Rows('inherited', INHERITED, 'Title.GetNameNoTooltip'),
    Scalar('lost_label', join(["'Títulos perdidos en la sucesión: '", num(f'{W}.GetNumberOfLostTitles')]), f'{W}.HasLostTitles'),
    # Cada heredero con los títulos que se lleva; el juego los pliega, la hoja los enseña al bajar.
    NestedRows('lost', LOST, join([f'{LOST_ITEM}.GetHeir.GetUINameNoTooltip', "', títulos: '", num(size(f'{LOST_ITEM}.GetTitles'))]),
               f'{LOST_ITEM}.GetTitles', 'Title.GetNameNoTooltip', available=f'{W}.HasLostTitles'),
), empty="'Sin títulos.'")


def legacy_detail(lifestyle: bool, reign: bool = True) -> str:
    """Los iconos de hbox_legacy_status. Los nombres de la casa y de la fe fundadas pueden faltar: solo se dice que existen.

    0.21.0: sin «reign», los del personaje actual (Linaje): su reinado no ha terminado y no hay fecha final que leer."""
    item = 'LegacyItem'
    dreaded = f"GreaterThanOrEqualTo_CFixedPoint({item}.GetDread, GetDefine('NCharacter', 'BOLD_LEVEL_INTIMIDATED'))"
    return join([
        *([REIGN_DETAIL, "'. Fama: '"] if reign else ["'Fama: '"]), f'GetPrestigeLevelName({item}.GetPrestigeLevel)', "'. Devoción: '",
        f'GetPietyLevelName({item}.GetPietyLevel)',
        *(["'. Estilo de vida: '", f'{item}.GetLifestyle.GetName'] if lifestyle else []),
        optional(f'{item}.GetFoundedHouse.IsValid', "'. Fundó una casa'"), optional(f'{item}.GetFoundedFaith.IsValid', "'. Fundó una fe'"),
        optional(f'{item}.WasCulturalHead', "'. Líder cultural'"), optional(dreaded, "'. Personaje temido'"),
        optional(f'{item}.HasFoughtInWar', join(["'. Guerras: '", num(f'{item}.GetTotalNumberOfWars')])),
        optional(f'DataModelHasItems({item}.GetActivitiesHosted)',
                 join(["'. Actividades celebradas: '", num(f'{item}.GetNumActivitiesHosted')])),
        optional(f'DataModelHasItems({item}.GetActivitiesAttended)',
                 join(["'. Actividades a las que asistió: '", num(f'{item}.GetNumActivitiesAttended')]))])


ANCESTOR = join([person('LegacyItem.GetCharacter'), REIGN])
LINEAGE_ROWS = Category('lineage', "'Linaje'", (
    Rows('legacy', f'{W}.GetLegacy', "''", lazy=True, variants=(
        Variant('LegacyItem.GetLifestyle.IsValid', ANCESTOR, legacy_detail(True)),
        Variant('Not(LegacyItem.GetLifestyle.IsValid)', ANCESTOR, legacy_detail(False)))),
), empty="'Aún no hay personajes jugados.'")

# --- elegir otro destino ---
DC = 'DestinyCharacter'
CHOSEN = f'{W}.GetSelectedDestinyCharacter'
SELECTED = f'EqualTo_string({DC}.GetTypeName, {CHOSEN}.GetTypeName)'
HAS_CHOICE = f'{CHOSEN}.GetCharacter.IsValid'
CHOICE = (f"Select_CString({W}.IsSelectedDestinyCharacterRandom, Concatenate('Continuar como ', {CHOSEN}.GetTypeName), "
          f'{CONTINUE_AS})')
CHOOSE_FIRST = "'Elige antes un destino.'"
# Los tres aspectos más interesantes (widget_destiny_character): una lista que se lee como un texto cuando el candidato
# tiene el foco (list_text, como los rasgos de un matrimonio).
INTEREST = 'aac_su_i'
INTEREST_FOCUS = f'{INTEREST}_focus'
INTEREST_OWNER = 'UIntToString(Character.GetID)'
INTEREST_COLUMNS = (list_text.Column('names', 'ValueBreakdown.GetName'),)
INTEREST_MODEL = "DataModelFirst(ValueBreakdown.GetSubValuesDescending, '(int32)3')"
BREAKDOWN = f"Character.GetDestinyScriptedValueBreakdown( 'destiny_score_interest', {DEAD}, {HEIR} )"


def interest_reader(sheet: Sheet, focused: str) -> str:
    """Dentro del candidato enfocado (que existe): marca quién es y lee sus aspectos en el contexto del desglose."""
    pending = f'And({focused}, Not(EqualTo_string({get(INTEREST_FOCUS)}, {INTEREST_OWNER})))'
    mark = set_value(INTEREST_FOCUS, f'Select_CString({pending}, {INTEREST_OWNER}, {get(INTEREST_FOCUS)})')
    gate = f'And({sheet.live}, EqualTo_string({get(INTEREST_FOCUS)}, {INTEREST_OWNER}))'
    return f'''state = {{ name = {INTEREST}_mark trigger_on_create = yes trigger_when = "[{pending}]" duration = 0.01 {mark} }}
        widget = {{ size = {{ 1 1 }} alwaystransparent = yes datacontext = "[{BREAKDOWN}]"
            widget = {{ name = {INTEREST}_reader size = {{ 1 1 }} alwaystransparent = yes
                {list_text.reader(INTEREST, INTEREST_MODEL, INTEREST_OWNER, gate, INTEREST_COLUMNS)}
            }}
        }}'''


def choose(enabled: str, label: str, then: tuple[str, ...] = ()) -> Act:
    """SelectDestinyCharacter elige, o quita si ya estaba elegido (SUCCESSION_UNSELECT_DESTINY_CHARACTER)."""
    return Act(f'{W}.SelectDestinyCharacter( {DC}.Self )', then=then, enabled=enabled,
               reason="'No disponible.'", said=join([f"Select_CString({SELECTED}, 'Quitado: ', 'Elegido: ')", label]))


RELATION = f'Character.GetSuccessionRelation( {DEAD} )'
CANDIDATE = join([
    f'{DC}.GetTypeName', "': '", person('Character'), optional(f"Not(EqualTo_string({RELATION}, ''))", join(["', '", RELATION])),
    optional(f'ObjectsEqual( Character.Self, {W}.GetFavoriteChildCharacter )', "', tu descendiente favorito'"),
    f"Select_CString(Character.HasLandedTitles, ', con tierras', Concatenate('. ', Localize('will_become_adventurer')))",
    "'. Dificultad: '", "Character.Custom('CharacterDifficulty')", optional(SELECTED, "', elegido'"),
    "'. Aspectos interesantes: '",
    list_text.value(INTEREST, INTEREST_OWNER, 'names', "'ninguno'", "'no se pudieron leer'")])
CANDIDATES = NestedRows(
    'candidates', f'{W}.GetMainDestinyCharacters', CANDIDATE, None, detail=f'{DC}.GetTypeTooltip', context=f'{DC}.GetCharacter',
    visible='Character.IsValid', lazy=True, numbered=False, action=choose('Character.IsAlive', person('Character')),
    focused_unfolded=interest_reader, ready=list_text.settled(INTEREST, INTEREST_OWNER))
RANDOM = f'{W}.GetRandomDestinyCharacters'
EXISTS = f'{DC}.GetCharacter.IsValid'
DESTINY = Category('destiny', "Localize('choose_destiny_header_text')", (
    Scalar('destiny_header', "Localize('choose_destiny_header_text')", detail="Localize('SUCCESSION_EVENT_WINDOW_SELECT_DESTINY_TT')"),
    CANDIDATES,
    Scalar('random_label', "Localize('SUCCESSION_EVENT_WINDOW_RANDOM_DESTINY')", has_items(RANDOM),
           "Localize('SUCCESSION_EVENT_WINDOW_RANDOM_DESTINY_TT')"),
    Rows('random', RANDOM, join([f'{DC}.GetTypeName', optional(SELECTED, "', elegido'"), optional(f'Not({EXISTS})', "', no disponible'")]),
         f'{DC}.GetTypeTooltip', action=choose(EXISTS, f'{DC}.GetTypeName', (CLOSE_RANDOM,))),
    Scalar('confirm', f"Select_CString({HAS_CHOICE}, Concatenate({CHOICE}, ': Ctrl+Intro'), {CHOOSE_FIRST})"),
    button('cancel', "Localize('SUCCESSION_EVENT_WINDOW_CANCEL_SELECT_DESTINY')", YES, TOGGLE, then=(CLOSE_RANDOM,),
           detail="Localize('SUCCESSION_EVENT_WINDOW_CANCEL_SELECT_DESTINY_TT')"),
))


def variant(categories: tuple[Category, ...], identity: str, valid: str, confirm: Act) -> Sheet:
    return Sheet(
        **sheet_options(SPEC), root=W, root_widget='aac_succession_sheet', identity=identity, categories=categories, tabs=(),
        fixed_count=len(categories), notices=NOTICES, confirm=(confirm,), ceded=CEDED, valid=valid)


NOT_CONTINUING = (f"Select_CString({LINEAGE}, 'Esta ventana solo muestra el linaje. Escape la cierra.', "
                  "'No hay heredero con el que continuar.')")
SHEET = variant((SUMMARY, TITLES, LINEAGE_ROWS), f"Select_CString({LINEAGE}, 'linaje', 'sucesion')", f'Not({DESTINY_OPEN})',
                Act(CONTINUE, enabled=HAS_HEIR, reason=NOT_CONTINUING, said=CONTINUE_AS, reread=False))
DESTINY_SHEET = variant((DESTINY,), "'destino'", DESTINY_OPEN,
                        Act(CONFIRM, enabled=HAS_CHOICE, reason=CHOOSE_FIRST, said=CHOICE, reread=False))
VARIANTS = ((MAIN_ROOT, SHEET, f'And(Or({SUCCESSION}, {LINEAGE}), Not({DESTINY_OPEN}))'), (DESTINY_ROOT, DESTINY_SHEET, DESTINY_OPEN))
VARIABLES = tuple(dict.fromkeys((*SHEET.variables(), *DESTINY_SHEET.variables(), main_tab_sheet.seen(SHEET),
                                 *list_text.names(INTEREST, INTEREST_COLUMNS), INTEREST_FOCUS)))
MARKERS = (*(f'onclick = "{click}"' for click in CEDED), f'text = "[{W}.GetHeader]"', f'text = "[{W}.GetDeadDesc]"',
           f'text = "[{W}.GetHeirDesc]"', f'datamodel = "[{INHERITED}]"', f'datamodel = "[{LOST}]"', f'datamodel = "[{W}.GetLegacy]"',
           f'datamodel = "[{W}.GetMainDestinyCharacters]"', f'datamodel = "[{RANDOM}]"', f'onclick = "[{W}.GoToObserver]"',
           f'onclick = "[{W}.ChooseNewCharacter]"', f'onclick = "[{W}.GoToMenu]"',
           f'onclick = "[{W}.SelectDestinyCharacter( {DC}.Self )]"', "MakeScope.Var('retired_as_house_head').IsSet")


def adapt_window(source: str, session: str) -> str:
    """Latido condicionado y variante de la hoja en cada raíz; la ventana no tiene _hide que marque el cierre."""
    missing = [m for m in MARKERS if m not in source]
    if missing:
        raise ValueError(f'Estructura nativa de la sucesión no reconocida: {missing}')
    SHEET.check_shortcuts(parse(source))
    edits = []
    for root, sheet, shown in VARIANTS:
        block = main_tab_sheet.root_block(source, root)
        edits.append((block.closing, block.closing,
                      '\n' + main_tab_sheet.beat(sheet, shown) + '\n' + sheet.window_widgets(session)))
    return apply_edits(source, edits)


def build(game: Path, hud: str, session: str, bindings: dict[str, str]) -> tuple[str, dict[str, str]]:
    return main_tab_sheet.adapt_hud(hud, SHEET, session, beating=True, fresh=True), \
        window_output(SHEET, game, SOURCE, adapt_window, session, bindings)


def contract() -> dict[str, object]:
    result = main_tab_sheet.contract(SPEC, SHEET, tab_source=None, shortcuts={
        'open': 'Intro (elegir otro destino, observar, otro personaje, salir; elegir un candidato)',
        'confirm': 'Ctrl+Intro (continuar como el heredero o el destino elegido; los botones nativos ceden Intro)',
        'close': 'Escape (nativo, solo al consultar el linaje)'})
    # La segunda raíz tiene su propia categoría, con el mismo protocolo.
    result['categories'] = {c.key: c.tab or 'fixed' for s in (SHEET, DESTINY_SHEET) for c in s.categories}
    return result
