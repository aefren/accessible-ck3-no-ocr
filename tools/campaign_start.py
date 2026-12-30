"""Inicio por Ctrl+Intro mediante las acciones y condiciones originales de CK3."""
from __future__ import annotations

from bookmark_tooltip import conjunction
from geography_gui import INGAME, NATIVE_VIEWS, UNCLAIMED, equals, lobby_active, lobby_phase
from gui_source import apply_edits, parse
from semantic_gui import SemanticControl, publisher
from shortcut_diagnostics import get, set_value
from window_navigation import active

SHORTCUT = '_ctrl_return'
BOOKMARK_WINDOWS = ('bookmarks', 'character')
LOBBY_WINDOWS = ('lobby', 'geography', 'lobby_character')
MODIFIER = 'And(IsCtrlDown, Not(Or(IsAltDown, IsShiftDown)))'
# Otros receptores de Ctrl+Intro admitidos en la superficie: el de los personajes
# del tutorial solo se habilita con aac_window = 'tutorial', excluyente con las
# ventanas de BOOKMARK_WINDOWS (tutorial.play_items).
SHARED = ('aac_tutorial_play_key',)


def context(session: str, window: str) -> str:
    # And/Select_CString no garantizan cortocircuito en las expresiones GUI.
    # El frontend carece del gestor de ventanas de partida: ni siquiera
    # consultar IsGameViewOpen desde un receptor deshabilitado es seguro.
    if window in BOOKMARK_WINDOWS:
        owner = conjunction(active(window), equals('aac_character_session', session))
        if window == 'bookmarks':
            # Una selección previa sigue viva al navegar hasta Iniciar tutorial.
            owner = conjunction(owner, f"Not({equals('aac_bookmarks_focus', 'show_tutorial')})")
        phase: tuple[str, ...] = ('Not(HasGameStartedForTheFirstTime)',)
    elif window in LOBBY_WINDOWS:
        owner = conjunction(lobby_active(session), equals('aac_window', window))
        # 0.25.0: el vestíbulo de «Cambiar personaje» se abre con la partida empezada (lobby_phase).
        phase = (lobby_phase(), *NATIVE_VIEWS)
    else:
        raise ValueError('Superficie de inicio desconocida.')
    return conjunction(owner, 'Not(GameIsMultiplayer)', *phase,
        f"EqualTo_string({get('aac_window_pending')}, '')",
        f"EqualTo_string({get('aac_lc_request')}, '')",
        f"EqualTo_string({get('aac_geo_action')}, '')",
        f"EqualTo_string({get('aac_inspect_mode')}, '')")


def build(session: str, window: str, selected: str, allowed: str, tooltip: str,
          actions: tuple[str, ...], source: str, datacontext: str = '') -> tuple[str, dict[str, dict[str, object]]]:
    """La ausencia de personaje se atiende fuera del contexto Character."""
    prefix = f'aac_start_{window}'
    scope = context(session, window)
    idle = conjunction(scope, MODIFIER, f"Not({equals('aac_start_busy', 'yes')})",
                       f"Not({equals('aac_start_held', 'yes')})")
    controls: dict[str, dict[str, object]] = {}
    status = SemanticControl(window, 'start_status', 'text', "'Empezar'", source,
                             value=get('aac_start_message'))
    controls[status.identity] = status.contract()
    voice = publisher(status, session, focus_expression=conjunction(scope,
        equals('aac_start_notice', 'yes'), equals('aac_start_window', window)))
    # El nombre estable permite correlacionar el intento con key_input y AAC5.
    def request(gate: str, message: str, start: bool) -> str:
        capture = set_value('aac_start_allowed', f"Select_CString({gate}, 'yes', '')", 'onclick')
        values = [('aac_start_held', "'yes'"), ('aac_start_window', f"'{window}'"),
                  ('aac_start_message', message), ('aac_semantic_signature', "''"),
                  ('aac_difficulty_notice', "''"), ('aac_bm_pending', "''"),
                  ('aac_start_notice', "''" if start else "'yes'")]
        if start:
            values.append(('aac_start_busy', "'yes'"))
        for name, value in values:
            capture += '\n' + set_value(name,
                f"Select_CString({equals('aac_start_allowed', 'yes')}, {value}, {get(name)})", 'onclick')
        outcome = 'activate' if start else 'notice'
        marker = f"Concatenate('help help AAC_START1|{session}|{window}|{outcome}|', Concatenate(Select_CString({equals('aac_start_allowed', 'yes')}, 'accepted', 'rejected'), '|AAC_END|'))"
        capture += f'\nonclick = "[ExecuteConsoleCommand({marker})]"'
        if start:
            capture += f'''\nonclick = "[PdxGuiWidget.AccessParent.TriggerAnimation(Select_CString({equals('aac_start_allowed', 'yes')}, '{prefix}_native', '{prefix}_noop'))]"'''
        return capture

    missing = conjunction(idle, f'Not({selected})')
    valid = conjunction(idle, selected, allowed)
    blocked = conjunction(idle, selected, f'Not({allowed})')
    native = '\n'.join(f'on_start = "{action}"' for action in actions)
    selected_context = f'datacontext = "[{datacontext}]"' if datacontext else ''
    return f'''widget = {{ name = {prefix}_controller size = {{ 1 1 }} alwaystransparent = yes
        state = {{ name = {prefix}_release trigger_when = "[Not(IsCtrlDown)]" duration = 0.01
            {set_value('aac_start_held', "''")} }}
        button = {{ name = {prefix}_missing size = {{ 1 1 }} alpha = 0
            shortcut = {SHORTCUT} enabled = "[{missing}]"
            {request(missing, "'No hay ningún personaje seleccionado. Selecciona uno antes de empezar.'", False)} }}
        widget = {{ name = {prefix}_selected size = {{ 1 1 }} alwaystransparent = yes
            visible = "[{selected}]" {selected_context}
            button = {{ name = {prefix}_blocked size = {{ 1 1 }} alpha = 0
                shortcut = {SHORTCUT} enabled = "[{blocked}]"
                {request(blocked, f"Concatenate('No se puede empezar. ', {tooltip})", False)} }}
            button = {{ name = {prefix}_activate size = {{ 1 1 }} alpha = 0
                shortcut = {SHORTCUT} enabled = "[{valid}]"
                {request(valid, "''", True)} }}
            state = {{ name = {prefix}_native duration = 0.01 {native} }}
            state = {{ name = {prefix}_noop duration = 0.01 on_start = "[NOP]" }}
        }}
        {voice}
    }}''', controls


def adapt_bookmarks(source: str, session: str) -> tuple[str, dict[str, dict[str, object]]]:
    tree = parse(source)
    root = next(b for b in tree.children if b.get('name') == 'frontend_bookmarks')
    button = next(b for b in root.descendants() if b.get('name') == 'start_button')
    actions = tuple(p.value for p in button.properties if p.key == 'onclick')
    expected = ('[GameSetup.StartGame]', *(f"[PdxGuiTriggerAllAnimations('{name}')]" for name in (
        'bookmarks_game_start', 'bookmarks_game_start_selected_character',
        'bookmarks_hide_any_character', 'start_game_audio')))
    if actions != expected or button.get('enabled') != '[GameSetup.CanStart]':
        raise ValueError('Contrato de Empezar en destacados modificado.')
    content, contracts = '', {}
    for window in BOOKMARK_WINDOWS:
        widget, entries = build(session, window, 'GameSetup.HasSelectedCharacter', 'GameSetup.CanStart',
                                'GameSetup.PlayTooltip', actions, 'game/gui/frontend_bookmarks.gui:2049')
        content += widget
        contracts.update(entries)
    show = next(b for b in root.children if b.kind == 'state' and b.get('name') == '_show')
    reset = '\n'.join(set_value(name, "''", 'on_start') for name in
                      ('aac_start_busy', 'aac_start_held', 'aac_start_notice', 'aac_start_message'))
    return apply_edits(source, [(root.closing, root.closing, content),
                               (show.closing, show.closing, reset)]), contracts


def adapt_types(source: str, session: str) -> tuple[str, dict[str, dict[str, object]]]:
    tree = parse(source)
    button = next(b for b in tree.descendants()
                  if any(p.key == 'onclick' and p.value == '[LobbyView.Ready]' for p in b.properties))
    actions = tuple(p.value for p in button.properties if p.key == 'onclick')
    expected = ("[CloseGameView( 'find_title' )]", '[LobbyView.Control( Character.GetPlayable )]', '[LobbyView.Ready]')
    if actions != expected or button.get('visible') != '[Not( IsPreparationLobby )]':
        raise ValueError('Contrato de Empezar en mapa modificado.')
    native_enabled = 'And( LobbyView.CanControl( Character.GetPlayable ), Character.IsRuler )'
    prop = next(p for p in button.properties if p.key == 'enabled')
    if prop.value != f'[And({native_enabled}, GameIsMultiplayer)]':
        raise ValueError('Protección anterior de Empezar no reconocida.')
    scope = f'Or({context(session, "lobby")}, Or({context(session, "geography")}, {context(session, "lobby_character")}))'
    # 0.25.0: en la partida, con el vestíbulo tomado, Intro es de la hoja y se empieza con Ctrl+Intro (switch_character_sheet).
    # Si el mod no llega a tomarlo, el botón queda como en el juego: su Intro es una salida.
    single = f'Or({UNCLAIMED}, And(Not({INGAME}), And({scope}, Not({equals("aac_start_busy", "yes")}))))'
    enabled = f'And({native_enabled}, Or(GameIsMultiplayer, {single}))'
    return apply_edits(source, [(prop.start, prop.end, f'enabled = "[{enabled}]"')]), {}


def adapt_lobby(source: str, session: str) -> tuple[str, dict[str, dict[str, object]]]:
    tree = parse(source)
    edits, contracts = [], {}
    actions = ("[CloseGameView( 'find_title' )]", '[LobbyView.Control( Character.GetPlayable )]', '[LobbyView.Ready]')
    for window in LOBBY_WINDOWS:
        # 0.25.0: el observador empieza sin personaje; el botón nativo se evalúa entonces con el mismo contexto vacío.
        widget, entries = build(session, window, 'Or(LobbyView.HasSelectedPlayable, LobbyView.IsObserver)',
            'And(Not(IsPreparationLobby), And( LobbyView.CanControl( Character.GetPlayable ), Character.IsRuler ))',
            'LobbyView.GetControlToolTip( Character.GetPlayable )', actions,
            'game/gui/multiplayer_types.gui:2111', 'LobbyView.GetSelectedPlayable.GetCharacter')
        # El navegador es modal: sus receptores deben residir dentro de él.
        name = 'aac_lobby_bridge' if window == 'lobby' else 'aac_geography_controller'
        parent = next(b for b in tree.descendants() if b.get('name') == name)
        edits.append((parent.closing, parent.closing, widget))
        contracts.update(entries)
    return apply_edits(source, edits), contracts


def finish_surface(source: str) -> str:
    """Ceder Ctrl+Intro; un movimiento posterior retira el aviso sin cambiar foco."""
    edits = []
    for button in parse(source).descendants():
        keys = [p.value for p in button.properties if p.key == 'shortcut']
        if not keys or (button.get('name') or '').startswith('aac_start_'):
            continue
        if SHORTCUT in keys and button.get('name') not in SHARED:
            raise ValueError('Ctrl+Intro tiene otro receptor en la superficie.')
        accessible = (button.get('name') or '').startswith('aac_')
        confirm = any(key in ('confirm', 'confirm_2') for key in keys)
        if accessible or confirm:
            prop = next((p for p in button.properties if p.key == 'enabled'), None)
            old = prop.value[1:-1] if prop and prop.value.startswith('[') else ("'(bool)no'" if prop and prop.value == 'no' else "'(bool)yes'")
            gate = conjunction(f"Not({equals('aac_start_busy', 'yes')})", old) if accessible else old
            if confirm:
                gate = f'And(Not(IsCtrlDown), {gate})'
            enabled = f'enabled = "[{gate}]"'
            edits.append((prop.start, prop.end, enabled) if prop else (button.closing, button.closing, enabled))
        first = next((p for p in button.properties if p.key == 'onclick'), None)
        if first and (button.get('name') or '').startswith('aac_'):
            edits.append((first.start, first.start, set_value('aac_start_notice', "''", 'onclick') + '\n'))
    return apply_edits(source, edits)
