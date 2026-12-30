"""«Cambiar personaje» en la partida: el vestíbulo que abre el menú de pausa, con el motor de hojas (0.25.0, AACSW1).

Es la misma ventana que «Elegir otro personaje» de una partida nueva (multiplayer_lobby.gui), pero abierta con la partida
empezada. CK3 la crea una vez, al cargar, y después solo la muestra y la oculta: los widgets del mod no volvían a tomar el
foco, y el mod dejaba apagadas sus teclas y el Escape del juego. Ahora la toma lobby_accessibility.claim, y esta hoja lee la
ventana en su orden:

- panel derecho: fecha, pestañas «Personaje» y «Gobernantes sin tierras», y la ficha del personaje elegido;
- la lista de gobernantes sin tierras, solo con su pestaña (sus dominios no están en las regiones de G);
- debajo: reglas, Ironman y logros, dificultad, los diseñadores de gobernante y Empezar;
- lo demás: personaje aleatorio, observar, multijugador, volver y los DLC.

Reutiliza la exploración por regiones (G), las reglas (Alt+R) y el inicio (Ctrl+Intro) del vestíbulo de una partida nueva, que
siguen en la superficie «lobby»: por eso la hoja no abre otra ventana en la pila de la compañera.

**Escape cierra la vista y sigue la partida con el personaje de antes** (sesión d7807172, desde el menú de pausa): el mismo
ReturnToMenu que en una partida nueva sale al menú principal no lo hace. La hoja solo lo dice si el juego deja volver y aún hay
personaje propio; al llegar desde una sucesión sin heredero no se sabe adónde lleva.
Intro es de la hoja: el botón Empezar se lo cede (campaign_start.adapt_types).

Los diseñadores y «Abrir para multijugador» llevan a ventanas sin lectura: se leen con su estado, sin acción. El filtro de la
lista solo lo cambia el desplegable del juego.

**Objetos nulos.** Los datos del personaje se leen dentro de su contexto y solo con uno elegido; sus condiciones se copian a
variables desde ahí (mirrors). Un ciclo corre una vez al crearse aunque su widget no se vea (sesión d7807172: el error de un texto
de la hoja al cargar la partida), y el vestíbulo de una partida nueva nace sin personaje: por eso los ciclos de aquí no empiezan
al crearse, sino cuando se cumple su condición (started, como domicile_guard.guarded).
"""
from __future__ import annotations

from bookmark_tooltip import conjunction
import character_list
from front_sheet import PAD, FrontSheet
from geography_gui import INGAME, NATIVE_VIEWS, equals
from gui_expr import YES, any_of, num, tick, years
from gui_source import apply_edits, parse
from gui_text import language_pad
import lobby_character_fields
import lobby_traits
from pause_menu_sheet import STATE, STATE_DETAIL, labelled
from sheet_engine import Act, Category, Rows, Scalar, Variant
from shortcut_diagnostics import get, join, set_value

SOURCE = 'game/gui/multiplayer_lobby.gui'
WINDOW = 'lobby'
PROTOCOL = 'AACSW1'
P = 'aac_sw_'
OUTBOX = 'aac_switch_outbox'
NOTE = 'aac_lobby_note'          # una marca de diagnóstico por apertura, en el mismo emisor
OUTBOXES = (OUTBOX, NOTE)
WIRE_PAD = language_pad(PAD)
NOTICES = ('', 'category', 'nativekey')
L = 'LobbyView'
SELECTED = f'{L}.HasSelectedPlayable'
OBSERVER = f'{L}.IsObserver'
CHARACTER = f'{L}.GetSelectedPlayable.GetCharacter'
HELPER = 'aac_lobby_helper'      # lobby_helper_window abierta: la abre el juego al terminar de mostrar el vestíbulo
OPEN_HELPER = "[OpenGameView( 'lobby_helper_window' )]"
CLOSE_HELPER = "[CloseGameView( 'lobby_helper_window' )]"
# Espejos: identidad y nombre del elegido, si se puede empezar, filtro de la lista y hoja lista para abrirse.
PERSON, NAME, CAN_START, FILTER, READY = (P + n for n in ('person_id', 'person_name', 'can_start', 'filter', 'ready'))
LIVE = conjunction(INGAME, equals(HELPER, 'yes'), equals('aac_window', WINDOW), f"EqualTo_string({get('aac_window_pending')}, '')",
                   f"Not({equals('aac_geo_open', 'yes')})", f"Not({equals('aac_visible_rules', 'yes')})")
# El vestíbulo es de la hoja aunque haya encima una ventana del mod (las regiones, las reglas).
AWAKE = conjunction(INGAME, equals(HELPER, 'yes'))
RETURNS = f'And({L}.CanGoBack, GetPlayer.IsValid)'
LANDLESS_TAB = "PdxGuiTabs.IsTabSet( 'landless_rulers' )"
LIST = 'GetLobbyHelper.GetCharacterList'
# La hoja crea los widgets de cada fila. En el buscador son 100 con tres líneas y sus rasgos; aquí es una línea y, sin filtro ni
# búsqueda con el teclado, no habría otra manera de llegar a los demás.
LIMIT = 300
MOUSE = "', solo con el ratón'"
FIELDS = {f.key: f for f in lobby_character_fields.FIELDS}
ESTATE = "Character.GetDomicile.GetType.IsDomicileType('{}')"


def settled(kind: str) -> str:
    return f'And(Character.HasDomicile, {ESTATE.format(kind)})'


def field(label: str, key: str) -> str:
    """Dato de la ficha del vestíbulo de una partida nueva (lobby_character_fields)."""
    return join([label, FIELDS[key].value])


# (clave, texto, detalle, condición en el contexto del personaje), en el orden de la ventana.
CARD = (
    ('person', join(['Character.GetUINameNotMeNoTooltip', "', '", years('Character.GetAge'),
                     "Select_CString(Character.IsLocalPlayer, Concatenate('. ', Localize('MULTIPLAYER_LOBBY_PLAYED_BY_YOU')), '')"]),
     lobby_character_fields.tooltip(), None),
    ('liege', field("'Señor: '", 'liege'), "''", FIELDS['liege'].available),
    ('heir', field("'Heredero: '", 'heir'), "''", FIELDS['heir'].available),
    ('traits', field("'Rasgos: '", 'traits'), FIELDS['trait_descriptions'].value, None),
    ('rite', field("'Rito: '", 'rite'), "''", None),
    ('culture', field("'Cultura: '", 'culture'), "''", None),
    ('house', join([FIELDS['house'].value.join(("Concatenate('Casa: ', ", ')')),
                    "Select_CString(Character.IsLegitimateMemberOfHouse, '', ', bastardo')"]),
     "Select_CString(LessThan_int32(Character.GetDynastyHeadRelationFrame('(bool)no'), '(int32)9'), Character.GetDynastyHeadTooltip, '')",
     FIELDS['house'].available),
    ('title', 'Character.GetPrimaryTitle.GetNameNoTooltip', "''", 'Character.HasLandedTitles'),
    ('government', field("'Gobierno: '", 'government'), "''", 'And(Character.HasLandedTitles, Character.GetGovernment.IsValid)'),
    ('camp', join(["'Campamento en '", 'Character.GetCapitalLocation.GetNameNoTooltip']), "''",
     "Character.GetGovernment.IsType('landless_adventurer_government')"),
    ('yurt', join(["'Yurta en '", 'Character.GetCapitalLocation.GetNameNoTooltip']), "''",
     "Character.GetGovernment.IsType('nomad_government')"),
    ('estate', join(["'Finca en '", 'Character.GetCapitalLocation.GetNameNoTooltip']), "''",
     f"Or({settled('estate')}, {settled('east_asian_estate')})"),
    ('manor', join(["'Mansión en '", 'Character.GetCapitalLocation.GetNameNoTooltip']), "''", settled('japanese_manor')),
    ('company', join(["Select_CString(IsLandlessMerchant( Character ), Localize('merchant_domicile_name'), Localize('republic_domicile_name'))",
                      "' en '", 'Character.GetCapitalLocation.GetNameNoTooltip']), "''", settled('merchant_company')),
    ('difficulties', field("'Dificultades: '", 'difficulty_info'), "''", FIELDS['difficulty_info'].available),
)


def design(kind: str) -> str:
    return f"GetLobbyHelper.CanTryStartLandlessDesigning( Character.Self, '{kind}' )"


REPUBLIC = "Character.GetGovernment.HasMechanic( 'republic' )"
# Diseñadores de gobernante: (clave, etiqueta, habilitado, motivo o descripción nativos, visible).
DESIGNERS = (
    ('design', "Localize('RULER_DESIGNER_OPEN')", f'{L}.CanTryStartRulerDesigning( Character.Self )',
     f'{L}.GetTryStartRulerDesigningDesc( Character.Self )', None),
    *((f'design_{key}', label, enabled, f"GetLobbyHelper.GetTryStartLandlessDesigningDesc( Character.Self, '{kind}' )", shown)
      for key, kind, label, enabled, shown in (
          ('merchant', 'merchant', "'Crear un mercader'", design('merchant'), 'CanMakeMerchantCharacter'),
          ('adventurer', 'landless_adventurer', "'Crear un aventurero sin tierras'", design('landless_adventurer'), 'CanMakeLandlessCharacter'),
          ('noble', 'noble_family', "'Crear una familia noble'", f"And(Character.CanDesignNobleFamily, {design('noble_family')})",
           f'And(CanMakeNobleFamilyCharacter, Not({REPUBLIC}))'),
          ('republic', 'republic', "'Crear una casa de una república'", design('republic'), f'And(CanMakeMerchantCharacter, {REPUBLIC})'))),
)
BETTER = FIELDS['dlc_recommendation']


def flag(key: str) -> str:
    return equals(P + 'has_' + key, 'yes')


def card(key: str, text: str, detail: str, condition: str | None) -> Scalar:
    available = SELECTED if condition is None else f'And({SELECTED}, {flag(key)})'
    return Scalar(key, text, available, detail, lazy=True, context=CHARACTER)


def designer(key: str, label: str, enabled: str, reason: str, shown: str | None) -> Scalar:
    text = join([label, f"Select_CString({enabled}, '', ', no disponible')", MOUSE])
    return card(key, text, reason, shown)


START = "Localize('JOMINI_MULTIPLAYER_GUI_START')"
START_TEXT = join([START, "', tecla Control Intro'", f"Select_CString({equals(CAN_START, 'yes')}, '', ', no disponible')"])
FLAGS = tuple((key, condition) for key, condition in (
    *((c[0], c[3]) for c in CARD), *((d[0], d[4]) for d in DESIGNERS), ('better', BETTER.available)) if condition)


def tab(key: str, name: str) -> Scalar:
    """Pestaña del panel: Intro la abre, como el clic. El cambio de pestaña mueve el cursor (JUMPS) y lo anuncia."""
    text = join([f"Localize('lobby_tab_{name}')", "', pestaña'", f"Select_CString(PdxGuiTabs.IsTabSet( '{name}' ), ', seleccionada', '')"])
    return Scalar(key, text, "HasDlcFeature( 'landless_playable' )", action=Act(f"PdxGuiTabs.SetTabByKey( '{name}' )", reread=False))


CHARACTER_ROWS = (
    Scalar('date', join(['GetCurrentDate.GetString', "'. '",
                         f"Select_CString(EqualTo_string({get(NAME)}, ''), 'Ningún personaje elegido', Concatenate('Elegido: ', {get(NAME)}))",
                         "'. Ctrl+Intro: empezar con el personaje elegido. G: elegir en el mapa'",
                         f"Select_CString({RETURNS}, '. Escape: volver a la partida', '')"])),
    tab('tab_character', 'character'), tab('tab_landless', 'landless_rulers'),
    Scalar('nobody', join([f"Select_CString({OBSERVER}, Localize('FRONTEND_OBSERVER_DESC'), Localize('MULTIPLAYER_GUI_CLICK_TO_SELECT'))",
                           "'. G: elegir en el mapa'"]), f'Not({SELECTED})'),
    *(card(*c) for c in CARD),
)

BUILDING = f'{LIST}.IsBuildingList'
SHOWN = f'{LIST}.NumberOfShownCharacters'
RULER = join(['Character.GetNameNoTooltip', "', '", years('Character.GetAge'), "', salud '", character_list.HEALTH_STATE])
HOME = join(["'. '", 'Character.GetDomicile.GetType.GetNameNoTooltip', "': '", 'Character.GetDomicile.GetLocation.GetNameNoTooltip',
             "'. Seguidores: '", num('GetDataModelSize( Character.GetCourt )')])
RULER_DETAIL = join([field("'Gobierno: '", 'government'), field("'. Cultura: '", 'culture'), field("'. Rito: '", 'rite'), "'. '",
                     'CharacterListItem.GetUnselectableReason'])
CHOOSE = Act("CharacterListItem.OnClick('character')", enabled='CharacterListItem.IsSelectable',
             reason='CharacterListItem.GetUnselectableReason', reread=False)
LANDLESS_ROWS = (
    Scalar('landless_count', f"Select_CString({BUILDING}, 'Cargando la lista', " + join([
        num(SHOWN), "' personajes de '", num(f'{LIST}.GetTotalNumber'),
        f"Select_CString(GreaterThan_int32({SHOWN}, '(int32){LIMIT}'), '. Se leen los 300 primeros', '')"]) + ')'),
    Scalar('landless_filter', join(["Localize('lobby_landless_government_filter')", "': '", get(FILTER), MOUSE]),
           detail="Localize('lobby_landless_government_filter_tt')"),
    Rows('landless_rulers', f"DataModelFirst( {LIST}.GetList, '(int32){LIMIT}' )", "''", context=character_list.ROW_CONTEXT, lazy=True,
         available=f'And({LANDLESS_TAB}, Not({BUILDING}))', variants=(
             Variant('Character.HasDomicile', join([RULER, HOME]), RULER_DETAIL, CHOOSE),
             Variant('Not(Character.HasDomicile)', RULER, RULER_DETAIL, CHOOSE))),
)

GAME_ROWS = (
    Scalar('rules', labelled('GAME_RULES', hotkey='Alt+R'), action=Act('OpenGameRules', reread=False)),
    Scalar('state', STATE, detail=STATE_DETAIL),
    Scalar('difficulty', join(['GuiGameRule.GetRule.GetName', "': '", 'GuiGameRule.GetSetting.GetName']),
           context=('AccessGameRules', "JominiGameRules.AccessNamedGameRule('difficulty')")),
    *(designer(*d) for d in DESIGNERS),
    card('better', BETTER.value, "''", BETTER.available),
    Scalar('start', START_TEXT, SELECTED, f'{L}.GetControlToolTip( Character.GetPlayable )', lazy=True, context=CHARACTER),
    Scalar('start_nobody', START_TEXT, f'Not({SELECTED})'),
)

DLC = 'DlcItem.GetDlc'
OTHER_ROWS = (
    Scalar('random', "Localize('MULTIPLAYER_LOBBY_CHOOSE_RANDOM_CHARACTER')", action=Act('SetRandomPlayableObserverCharacter', reread=False)),
    Scalar('observe', f"Select_CString({OBSERVER}, Localize('JOMINI_MULTIPLAYER_GUI_DISABLE_OBSERVE'), Localize('JOMINI_MULTIPLAYER_GUI_OBSERVE'))",
           detail="Localize('LOBBY_OBSERVER_MODE_TOOLTIP')",
           action=Act("CloseGameView( 'find_title' )", then=(f'{L}.ToggleObserve',), reread=False)),
    Scalar('multiplayer', join(["Localize('JOMINI_MULTIPLAYER_GUI_HOST_BUTTON')", "Select_CString(JominiIsHostOrLocal, '', ', no disponible')", MOUSE]),
           # LOBBY_MULTIPLAYER_TOOLTIP pide LobbyView, y Localize no recibe el contexto: se arma con lo que contiene.
           'Not(HasHostError)', join([f'{L}.GetOpenMultiplayerToolTip', "' '",
                                      "SelectLocalization( CanGetAchievements, 'ACHIEVEMENTS_WILL_BE_DISABLED_MULTIPLAYER', '' )"])),
    Scalar('back', join(["Localize('JOMINI_MULTIPLAYER_GUI_SESSION_BACK')", "', tecla Escape'",
                         f"Select_CString({L}.CanGoBack, Select_CString({RETURNS}, '. Vuelve a la partida', ''), ', no disponible')"]), detail=f'{L}.GetGoBackToolTip'),
    Rows('dlc', 'GetLobbyHelper.GetDlcCollection.GetDlcs',
         join([f'{DLC}.GetName', "', '", f"SelectLocalization({DLC}.IsEnabled, 'DLC_ENABLED_SHORT', 'DLC_DISABLED_SHORT')"]), f'{DLC}.GetDesc'),
)
CATEGORIES = (
    Category('character', "Localize('FRONTEND_SWITCH_CHARACTER')", CHARACTER_ROWS),
    Category('landless', "Localize('lobby_tab_landless_rulers')", LANDLESS_ROWS, available=LANDLESS_TAB),
    Category('game', "Localize('GAME_RULES')", GAME_ROWS),
    Category('other', "'Otros botones'", OTHER_ROWS),
)
# La pestaña primero: elegir un gobernante vuelve a «Personaje» (jomini_preselected_changed) y manda el personaje.
WHO = f"Select_CString({SELECTED}, 'person', 'nobody')"
JUMPS = (
    (f"Select_CString({LANDLESS_TAB}, 'landless', 'character')", f"Select_CString({LANDLESS_TAB}, 'landless_count', {WHO})",
     f"Select_CString({LANDLESS_TAB}, 'landless', 'character')"),
    (join(["'s'", f"Select_CString({OBSERVER}, 'observer', '')", get(PERSON)]), WHO, "'character'"),
)
SHEET = FrontSheet(
    shown=LIVE, prefix=P, root=L, focus='switch_character', window=WINDOW, protocol=PROTOCOL, outbox=OUTBOX,
    root_widget='aac_switch_character_sheet', identity=get(READY), opened=LIVE, categories=CATEGORIES, tabs=(),
    fixed_count=len(CATEGORIES), notices=NOTICES, jumps=JUMPS)
# Lo que cada apertura deja vacío, además del estado de la hoja (FrontSheet.reset).
FRESH = (PERSON, NAME, CAN_START, READY, NOTE, *(P + 'has_' + key for key, _ in FLAGS), 'aac_traits_owner', 'aac_traits_state')


def within(name: str, condition: str, content: str, context: str = '') -> str:
    """Contenido que solo existe con su condición (como Scalar.lazy)."""
    bound = f'datacontext = "[{context}]"' if context else ''
    return f'''widget = {{ name = {name} size = {{ 1 1 }} alwaystransparent = yes
        visible = "[{condition}]" {bound}
        {content}
    }}'''


CREATED = 'trigger_on_create = yes'
VARIABLES_ONLY = (P + 'observe_wait', P + 'announcer_wait')


def started(content: str, condition: str) -> str:
    """Los ciclos empiezan al cumplirse la condición, no al crearse el widget; _show los reanuda. Siguen como estaban los dos que
    solo leen variables y si hay personaje elegido, y que ya abrieron la hoja en la partida."""
    when = f'trigger_when = "[{condition}]"'
    result = content.replace(CREATED, when)
    for name in VARIABLES_ONLY:
        result = result.replace(f'name = {name} {when}', f'name = {name} {CREATED}')
    return result


def cycle(name: str, statements: str, condition: str = '', duration: str = '0.05') -> str:
    """Ciclo de estados. Con condición tiene dos arranques: trigger_when y el `_show` de su propio `visible` (el de un padre no
    llega a los hijos). De estos ciclos sale READY, sin el que la hoja no se abre."""
    if not condition:
        return f'''widget = {{ name = {name}_cycle size = {{ 1 1 }} alwaystransparent = yes
        {tick(name, statements, duration)}
    }}'''
    return started(f'''widget = {{ name = {name}_cycle size = {{ 1 1 }} alwaystransparent = yes
        visible = "[{condition}]"
        {tick(name, statements, duration)}
    }}''', condition)


def assign(values: list[tuple[str, str]]) -> str:
    return '\n'.join(set_value(k, v) for k, v in values)


def mirrors() -> str:
    """Datos del personaje elegido que la hoja consulta fuera de su contexto. READY va el último: abre la hoja."""
    person = [(PERSON, 'UIntToString(Character.GetID)'),
              (NAME, join(['Character.GetUINameNotMeNoTooltip', "', '", years('Character.GetAge')])),
              *((P + 'has_' + key, f"Select_CString({condition}, 'yes', '')") for key, condition in FLAGS), (READY, "'lobby'")]
    nobody = [(PERSON, "''"), (NAME, "''"), (READY, "'lobby'")]
    allowed = f'And( {L}.CanControl( Character.GetPlayable ), Character.IsRuler )'
    playing = any_of([SELECTED, OBSERVER])

    def mirror(name: str, condition: str, values: list[tuple[str, str]], context: str = '') -> str:
        return within(P + name, condition, cycle(P + name, assign(values), f'And({AWAKE}, {condition})'), context)

    return '\n'.join((
        mirror('mirror_person', SELECTED, person, CHARACTER),
        mirror('mirror_nobody', f'Not({SELECTED})', nobody),
        # Con el observador el botón nativo se evalúa sin personaje: aquí, con el mismo contexto.
        mirror('mirror_start', playing, [(CAN_START, f"Select_CString({allowed}, 'yes', '')")], CHARACTER),
        mirror('mirror_start_off', f'Not({playing})', [(CAN_START, "''")])))


def away() -> str:
    """Elegir a otro en las regiones mueve el cursor antes de volver: la hoja lo lee una vez (d7807172: la fecha y, 0,14 s después,
    el elegido)."""
    regions = f"And({AWAKE}, {equals('aac_geo_open', 'yes')})"
    return within(P + 'away', regions, cycle(P + 'away', SHEET.jump_statements(), regions, '0.2'))


def widgets(session: str) -> str:
    """La hoja y su aviso, solo con ella viva y sin otra vista del juego encima; sus espejos siguen con las regiones abiertas."""
    sheet = started('\n'.join((SHEET.window_widgets(session), SHEET.hud_widgets(session))), LIVE)
    traits = within(P + 'traits', SELECTED, lobby_traits.observer(LIVE), CHARACTER)
    return '\n'.join((within(P + 'scope', conjunction(LIVE, *NATIVE_VIEWS), sheet + traits),
                      within(P + 'awake', conjunction(AWAKE, *NATIVE_VIEWS), mirrors() + away())))


def filter_mirror() -> str:
    """El filtro elegido solo lo sabe el elemento activo de su desplegable (como character_list_controls.sort_dropdown)."""
    named = 'GovernmentType.IsValid'
    return '\n' + '\n'.join((
        within(P + 'filter_named', named, cycle(P + 'filter_named', set_value(FILTER, 'GovernmentType.GetNameNoTooltip'))),
        within(P + 'filter_any', f'Not({named})', cycle(P + 'filter_any', set_value(FILTER, "Localize('any_filter_option')"))))) + '\n'


MARKERS = ('onclick = "[SetRandomPlayableObserverCharacter]"', 'onclick = "[LobbyView.ToggleObserve]"', 'text = "[GetCurrentDate.GetString]"',
           "PdxGuiTabs.AddTab( 'character' )", "PdxGuiTabs.AddTabIf( 'landless_rulers', HasDlcFeature( 'landless_playable' ) )",
           "onclick = \"[CharacterListItem.OnClick('character')]\"", 'enabled = "[CharacterListItem.IsSelectable]"',
           'datacontext = "[LobbyHelperWindow.GetCharacterList]"', "text = \"[PdxGuiTabItem.LocalizeTab( 'lobby_tab' )]\"")


def edits(source: str) -> list[tuple[int, int, str]]:
    """Marca de la ventana auxiliar en la raíz del vestíbulo y espejo del filtro. La raíz sí recibe _show y _hide."""
    for marker in MARKERS:
        if source.count(marker) != 1:
            raise ValueError(f'Estructura nativa del vestíbulo no reconocida: {marker}')
    tree = parse(source)
    SHEET.check_shortcuts(tree)
    root = next(b for b in tree.children if b.kind == 'JominiMultiplayerLobby')
    states = {b.get('name'): b for b in root.children if b.kind == 'state'}
    clicks = {name: [p.value for p in state.properties if p.key == 'on_finish'] for name, state in states.items()}
    if OPEN_HELPER not in clicks.get('_show', []) or CLOSE_HELPER not in clicks.get('_hide', []):
        raise ValueError('La ventana auxiliar del vestíbulo ya no se abre y se cierra con él.')
    active = [b for b in tree.descendants() if b.kind == '"dropdown_active_item_properties"']
    if len(active) != 1:
        raise ValueError('Filtro de gobernantes sin tierras no reconocido.')
    return [(states['_show'].closing, states['_show'].closing, '\n' + set_value(HELPER, "'yes'") + '\n'),
            (states['_hide'].closing, states['_hide'].closing, '\n' + set_value(HELPER, "''", 'on_start') + '\n'),
            (active[0].closing, active[0].closing, filter_mirror())]


def adapt(source: str) -> str:
    return apply_edits(source, edits(source))


def contract() -> dict[str, object]:
    return dict(enabled=True, protocol=PROTOCOL, surface=WINDOW, source=SOURCE, root='JominiMultiplayerLobby',
                open='Intro en Cambiar personaje del menú de pausa (o la tecla 3)',
                categories={c.key: 'fixed' for c in SHEET.categories}, notices=list(NOTICES),
                shortcuts={'items': 'Arriba/Abajo', 'categories': 'Re Pág/Av Pág', 'open': 'Intro (pestaña, gobernante, reglas, aleatorio, observar)',
                           'map': 'G (regiones)', 'rules': 'Alt+R', 'start': 'Ctrl+Intro', 'close': 'Escape (nativo, vuelve a la partida)'},
                script_effects=False, human_validation=False)


def sheet_entry() -> dict[str, object]:
    """Entrada de «sheets» del manifiesto: lo que la compañera necesita para leer la hoja (campaign_sheets.manifest_entry)."""
    data = contract()
    return dict(protocol=PROTOCOL, focus='switch_character', contract='switch_character', source='native-lobby-window/', layer='front',
                categories=data['categories'], notices=data['notices'])
