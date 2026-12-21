"""Indicaciones de teclado y transiciones accesibles del tutorial, a partir del PR 3 de mojsior.

El texto original se conserva. La clave del paso selecciona una fila adicional de aac_ui.
Una clave desconocida o un texto vacío no producen una fila.
"""
from __future__ import annotations

import re
from pathlib import Path

from gui_source import apply_edits, parse

PREFIX = 'AAC_TH_'
LESSONS = 'game/common/tutorial_lessons'

# Clave de la indicación del paso visible y si existe (en el contexto Tutorial de la ventana de la lección).
KEY = f"Concatenate('{PREFIX}', Tutorial.GetStepKey)"
HINT = f'Localize({KEY})'
HAS_HINT = f'And(Not(StringIsEmpty({HINT})), Not(EqualTo_string({HINT}, {KEY})))'

# Botón propio de los pasos de tooltips anidados: id de transición, clave de su texto y archivo de cada paso.
CONTINUE = 'aac_continue'
CONTINUE_TEXT = 'AAC_th_continue'
NESTED_TOOLTIPS = {
    'lesson_basics_quick_nested_tooltips': '00_tutorial_lessons_basics.txt',
    'lesson_basics_tooltips_in_tooltips': '00_tutorial_lessons_basics.txt',
    'lesson_china_nested_tooltips': '00_tutorial_lessons_china.txt',
}
LESSON_OUTPUTS = tuple(sorted({f'common/tutorial_lessons/{name}' for name in NESTED_TOOLTIPS.values()}))

# Pasos de las lecciones guiadas (tutorial rápido y completo, China y guerra).
STEPS: dict[str, str] = {
    'lesson_basics_welcome': 'welcome', 'lesson_china_introduction': 'start',
    'lesson_basics_quick_camera': 'camera', 'lesson_basics_camera': 'camera', 'lesson_china_camera': 'camera',
    'lesson_basics_quick_zoom': 'zoom', 'lesson_china_zoom': 'zoom',
    **{step: 'tooltips' for step in NESTED_TOOLTIPS},
    **{f'{step}_complete': 'tooltips_done' for step in NESTED_TOOLTIPS},
    'lesson_basics_paused_intro': 'paused',
    'lesson_basics_quick_characters': 'open_f1', 'lesson_basics_characters': 'open_f1',
    'lesson_china_characters': 'open_f1', 'lesson_basics_marriage_concept_1': 'open_f1',
    **{step: 'f1_parts' for step in (
        'lesson_basics_quick_this_is_you_1', 'lesson_basics_quick_this_is_you_3', 'lesson_basics_quick_skills',
        'lesson_basics_quick_your_domain_1', 'lesson_basics_quick_your_domain_2', 'lesson_basics_quick_your_domain_3',
        'lesson_basics_quick_relationships', 'lesson_basics_skills', 'lesson_basics_traits_1', 'lesson_basics_traits_2',
        'lesson_china_this_is_you_1', 'lesson_china_this_is_you_3', 'lesson_china_skills', 'lesson_china_house',
        'lesson_china_realm', 'lesson_china_titles', 'lesson_china_relationships')},
    **{step: 'marry' for step in (
        'lesson_basics_quick_this_is_you_2', 'lesson_basics_quick_marriage_window', 'lesson_china_this_is_you_2',
        'lesson_china_marriage_window')},
    'lesson_basics_quick_realm': 'open_f2',
    **{step: 'vassals' for step in (
        'lesson_basics_quick_vassals', 'lesson_basics_quick_vassals_2', 'lesson_basics_vassals_concept',
        'lesson_basics_vassals_concept_complete_2')},
    'lesson_basics_succession_laws': 'succession', 'lesson_basics_succession_laws_complete_2': 'succession',
    'lesson_basics_quick_council_1': 'council', 'lesson_basics_council_concept': 'council',
    'lesson_basics_quick_council_2': 'council_tasks', 'lesson_basics_council_tasks': 'council_tasks',
    'lesson_basics_quick_council_3': 'fabricate',
    'lesson_basics_quick_resources_1': 'resources', 'lesson_basics_resources_1': 'resources',
    'lesson_china_resources_1': 'resources',
    'lesson_basics_quick_resources_time': 'unpause', 'lesson_basics_pausing_3': 'unpause',
    'lesson_china_unpause': 'unpause', 'lesson_basics_pausing_2': 'speeds',
    **{step: 'map' for step in (
        'lesson_basics_web_of_titles', 'lesson_basics_realm', 'lesson_basics_map_modes', 'lesson_basics_landed_titles',
        'lesson_basics_holdings_and_buildings')},
    'lesson_basics_lifestyles_1': 'lifestyle_open',
    'lesson_basics_lifestyles_2': 'lifestyle_focus', 'lesson_basics_lifestyles_no_GUI_highlight': 'lifestyle_focus',
    'lesson_basics_interacting_1': 'interact_heir', 'lesson_basics_interacting_2': 'send_gift',
    'lesson_basics_interacting_3': 'messages', 'lesson_basics_marriage_final_notes': 'messages',
    **{step: 'dynasty' for step in (
        'lesson_basics_many_lives_2', 'lesson_basics_many_lives_2_no_GUI_highlight', 'lesson_basics_renown',
        'lesson_basics_renown_no_GUI_highlight', 'lesson_basics_renown_no_GUI_highlight_2')},
    'lesson_basics_marriage_concept_2': 'find_spouse', 'lesson_basics_marriage_concept_2_b': 'find_spouse',
    **{step: 'choose_spouse' for step in (
        'lesson_basics_find_spouse_concept', 'lesson_basics_choosing_a_spouse',
        'lesson_basics_choosing_a_spouse_no_GUI_highlight')},
    'lesson_basics_say_yes': 'send_proposal', 'lesson_basics_said_yes': 'send_proposal',
    'lesson_basics_de_jure_cbs': 'dejure_map', 'lesson_basics_de_jure_cbs_complete_1': 'dejure_map',
    'lesson_basics_buildings': 'build', 'lesson_basics_buildings_no_GUI_highlight': 'build',
    'lesson_basics_schemes_concept': 'intrigue', 'lesson_basics_schemes_concept_complete': 'intrigue',
    'lesson_basics_schemes_sway_complete': 'intrigue', 'lesson_basics_schemes_sway': 'sway',
    'lesson_basics_hooks': 'hooks', 'lesson_basics_hooks_complete': 'vassal_contract',
    'lesson_basics_levies': 'military', 'lesson_basics_levies_complete': 'military',
    'lesson_basics_rally_points': 'rally',
    'lesson_declare_war_step_1': 'declare_war', 'lesson_declare_war_step_1_complete': 'declare_war',
    'lesson_declare_war_step_2': 'declare_war',
    'lesson_raise_troops_step_1': 'raise', 'lesson_raise_troops_step_2': 'raise',
    'lesson_army_movement_step_1': 'army_move',
    **{step: 'battle' for step in (
        'lesson_army_purpose_step_1', 'lesson_battle_mechanics_step_1', 'lesson_siege_mechanics_step_1')},
    'lesson_warscore_step_1': 'warscore', 'lesson_warscore_step_2': 'warscore',
    'lesson_winning_wars_step_1': 'win_war', 'lesson_losing_wars_step_1': 'lose_war',
    **{step: 'final' for step in (
        'lesson_basics_quick_done', 'lesson_china_done', 'lesson_war_final_notes_victory_step_1',
        'lesson_war_final_notes_defeat_step_1', 'lesson_war_final_notes_white_peace_step_1',
        'lesson_war_final_notes_invalidated_step_1', 'lesson_guided_final_notes_mission_step_1')},
    'lesson_china_liege_introduction': 'liege', 'lesson_china_open_estate': 'estate',
    **{step: 'estate_steps' for step in (
        'lesson_china_estate_intro', 'lesson_china_estate_build_list', 'lesson_china_estate_manor',
        'lesson_china_estate_manor_selected', 'lesson_china_estate_close')},
    'lesson_china_admin_open': 'government', 'lesson_china_decisions_open': 'decisions',
    'lesson_china_decisions': 'study',
    'lesson_china_schemes_open': 'china_schemes', 'lesson_china_schemes_list': 'china_schemes',
}

# Consejos reactivos: la ventana que el paso pide abrir (is_widgetid_open, has_map_mode, is_game_view_open), en orden
# de preferencia. Un paso sin ninguna de estas ventanas no lleva indicación.
WIDGETS: dict[str, str] = {
    'character_window': 'open_f1', 'my_realm_window': 'realm', 'my_realm_domain_body': 'realm',
    'realm_panel_contents': 'realm', 'tab_vassals': 'vassals', 'realm_panel_top_laws': 'laws',
    'diarchy_window': 'diarchy', 'open_future_diarchy_tutorial_uses_this': 'diarchy',
    'military_view': 'military', 'menatarms_view': 'military', 'council_window': 'council',
    'court_positions_subtab_tutorial_uses_this': 'court', 'intrigue_window': 'intrigue', 'my_own_schemes': 'intrigue',
    'faction_panel_potential_factions': 'factions', 'decisions_panel_decisions_scrollarea': 'decisions',
    'activity_panel': 'activities', 'war_overview_window': 'war_overview',
    'royal_court_window_tutorial_uses_this': 'royal_court', 'royal_court_throne_room_view_tutorial_uses_this': 'royal_court',
    'royal_court_grandeur_view_tutorial_uses_this': 'royal_court', 'court_artifact_tab_open_tutorial_uses_this': 'royal_court',
    'window_tgp_dynastic_cycle': 'situations', 'dynastic_cycles_groups_tab_contents': 'situations',
    'dynastic_cycles_eras_tab_contents': 'situations', 'window_the_great_steppe': 'situations',
    'catalysts_sub_window': 'situations', 'window_pam_christian_church': 'situations',
    'christian_church_tab_overview': 'situations', 'christian_church_tab_participants': 'situations',
    'holding_view': 'holding', 'holding_view_buildings_area': 'holding', 'district_view': 'holding',
    'culture_window': 'culture', 'innovations_area_tutorial_uses_this': 'culture',
    'faith_window': 'faith', 'faith_creation_window': 'faith', 'window_personal_beliefs': 'beliefs',
    'dynasty_house_view': 'house', 'trade_market_window': 'trade',
    'trade_routes_tab_content_tutorial_uses_this': 'trade', 'epidemics_window': 'epidemics',
    'epidemic_in_focus': 'epidemics', 'title_view_window': 'title_view',
    'clerical_regions': 'map_mode', 'religions': 'map_mode', 'holy_orders': 'map_mode',
    'build_queue_window': 'queue', 'legends_window': 'not_read', 'travel_planner_window': 'not_read',
    'confederation_window': 'not_read', 'great_project': 'not_read', 'plan_great_project': 'not_read',
    'tab_projects': 'not_read', 'cardinals_window': 'not_read', 'inventory_view': 'royal_court',
}


# Instrucciones de ratón sin una condición de ventana reconocida.
STEPS.update({
    **dict.fromkeys(('lesson_basics_domain_2', 'lesson_china_liege_introduction_good_job',
                     'ra_favorite_child_2', 'reactive_advice_puppets_4'), 'interactions'),
    'reactive_advice_tooltip_modes_step_1': 'tooltip_modes',
    'reactive_advice_tooltip_modes_step_2': 'tooltip_modes',
    'ra_migration_1': 'migration', 'ra_migration_3': 'migration',
    'ra_great_steppe_5': 'situations', 'ra_kurultai_2': 'council',
    'ra_christian_situation_2b': 'situations',
    'ra_christian_situation_college_of_cardinals': 'not_read',
    'ra_inspiration_court_view': 'inspiration',
    'reactive_advice_trade_route_planner_adding_markets': 'markets',
    'reactive_advice_trade_route_planner_carried_goods': 'goods',
    'reactive_advice_distribution_route_planner_needs': 'needs',
})


def step_hints(game: Path) -> dict[str, str]:
    """Cada paso recibe una clave de catálogo o una cadena vacía si no necesita indicación."""
    hints: dict[str, str] = {}
    for path in sorted((game / LESSONS).glob('*.txt')):
        source = path.read_text(encoding='utf-8-sig', errors='replace')
        for lesson in parse(source).children:
            for step in lesson.children:
                if not step.get('text'):
                    continue
                body = source[step.opening:step.closing]
                gates = re.findall(r'(?:is_widgetid_open|has_map_mode|is_game_view_open)\s*=\s*"?([A-Za-z0-9_]+)', body)
                hint = STEPS.get(step.kind) or next((WIDGETS[w] for w in gates if w in WIDGETS), '')
                hints.setdefault(step.kind, 'th_' + hint if hint else '')
    return hints


def adapt_lessons(source: str, file_name: str) -> str:
    """Añade «Continuar sin ratón» a los pasos de tooltips anidados del archivo, con el destino de su transición nativa."""
    tree = parse(source)
    edits = []
    for step_key in (k for k, name in NESTED_TOOLTIPS.items() if name == file_name):
        blocks = [b for lesson in tree.children for b in lesson.children if b.kind == step_key]
        if len(blocks) != 1:
            raise ValueError(f'Paso de tooltips anidados no reconocido: {step_key}')
        step = blocks[0]
        body = source[step.opening:step.closing]
        targets = re.findall(r'trigger_transition\s*=\s*\{.*?button_id\s*=\s*"next".*?target\s*=\s*(\w+)', body, re.S)
        if targets != [f'{step_key}_complete'] or 'is_tooltip_with_name_open' not in body:
            raise ValueError(f'Transición nativa de {step_key} no reconocida: {targets}')
        edits.append((step.closing, step.closing, f'''
		# Accessible CK3 (No OCR): keyboard alternative to nested tooltips.
		gui_transition = {{
			button_id = "{CONTINUE}"
			button_text = "{CONTINUE_TEXT}"
			target = {targets[0]}
		}}
	'''))
    return apply_edits(source, edits)


def write(game: Path, output: Path, enabled: bool) -> None:
    """El inventario es fijo. Las sondas mantienen las lecciones sin modificar."""
    for relative in LESSON_OUTPUTS:
        source = game / 'game' / relative
        path = output / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        if enabled:
            adapted = adapt_lessons(source.read_text(encoding='utf-8-sig'), source.name)
            path.write_text(adapted, encoding='utf-8-sig')
        else:
            path.write_bytes(source.read_bytes())
