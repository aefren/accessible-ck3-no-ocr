"""Acciones importantes sin «_label» (alertas de la barra superior): su nombre legible (0.6.9; 1.13.2 todas).

Las acciones importantes de tipo «tutorial» (common/important_actions/*reactive_advice*.txt) solo definen la
clave de localización `<acción>`, `<acción>_desc` y `<acción>_click`: no existe `<acción>_label`. La alerta nativa no
usa la etiqueta (el icono lleva un tooltip), pero `GetLabel` devuelve la clave sin resolver y la hoja de Pistas la
leía tal cual («action_reactive_advice_puppets_label», run 6b4e6e37 del 23 de octubre de 2026). La GUI no tiene
funciones de texto para cortar el sufijo, así que se compara la etiqueta con cada clave conocida y se resuelve la
clave sin sufijo con Localize.

1.13.2 (sesión 3fe113f7, «action_being_raided_label»): no solo los consejos; otras diez alertas tampoco tienen
«_label» (ALERTS y SCOPED). Las de SCOPED nombran un gran proyecto (`[great_project.GetName]`) y Localize no recibe
el contexto: leen el tooltip nativo, que el motor resuelve. `action_laamp_support_expiring_legend` no tiene ninguna
clave, pero su check_create_action crea otra acción y nunca se muestra. `tests/test_lesson_sheet.py` comprueba las
tres listas contra los archivos del juego (acciones sin «_label» en la localización inglesa).
"""
from __future__ import annotations

from pathlib import Path
import re

from gui_expr import chain

# Intro sobre una alerta marca esta variable (0.6.9): la lección que se abra a continuación toma el foco (lesson_sheet).
WANT = 'aac_lc_want'
# 0.9.0: CK3 1.21.1 añade seis consejos (edificios, cola de construcción, mercaderes, compañía, patrocinio, república)
# y retira el de planificar viajes.
KEYS = (
    'action_reactive_advice_mercenaries', 'action_reactive_advice_succession', 'action_reactive_advice_bastards',
    'action_reactive_advice_protecting_against_hostile_schemes', 'action_reactive_advice_protect_against_factions',
    'action_reactive_advice_imprisoned', 'action_reactive_advice_county_control', 'action_reactive_advice_bankruptcy',
    'action_reactive_advice_rightful_liege', 'action_reactive_advice_bishop_endorsement',
    'action_reactive_advice_encyclopedia', 'action_reactive_advice_religion_rites',
    'action_reactive_advice_dynamic_culture', 'action_reactive_advice_fabricate_claim',
    'action_reactive_advice_education', 'action_reactive_advice_tooltip_modes', 'action_perk_bonus_cap_modes',
    'action_reactive_advice_varangian_adventure', 'action_reactive_advice_court_positions',
    'action_reactive_advice_artifact_inventory', 'action_reactive_advice_tours_picking_vassals',
    'action_reactive_advice_regency_for_liege', 'action_reactive_advice_regency_for_regent',
    'action_reactive_advice_set_future_regent', 'action_reactive_advice_house_unity',
    'action_reactive_advice_tax_collector', 'action_reactive_advice_legitimacy', 'action_reactive_advice_epidemics',
    'action_reactive_advice_plague_resistance', 'action_reactive_advice_tutorial_schemes',
    'action_reactive_advice_tutorial_war', 'action_reactive_advice_favorite_child',
    'action_reactive_advice_army_automation', 'action_reactive_advice_landless_adventurer',
    'action_reactive_advice_admin_gov', 'action_reactive_advice_admin_gov_troops',
    'action_reactive_advice_agent_scheme_rework', 'action_reactive_advice_laamp_contract_move',
    'action_reactive_advice_migration', 'action_reactive_advice_great_steppe', 'action_reactive_advice_kurultai',
    'action_reactive_advice_tributaries', 'action_reactive_advice_treasury',
    'action_reactive_advice_meritocratic_governor', 'action_reactive_advice_dynastic_cycle',
    'action_reactive_advice_merit_candidacy', 'action_reactive_advice_china_council',
    'action_reactive_advice_great_projects', 'action_reactive_advice_natural_disasters',
    'action_reactive_advice_women_in_china', 'action_reactive_advice_christian_situation',
    'action_reactive_advice_puppets', 'action_reactive_advice_clerical_regions',
    'action_reactive_advice_personal_beliefs', 'action_reactive_advice_ecclesiastical_ruler',
    'action_reactive_advice_welcome_to_japan', 'action_reactive_advice_soryo_intro',
    'action_reactive_advice_lead_your_soryo_bloc', 'action_reactive_advice_soryo_regent_become_shogun',
    'action_lesson_tgp_playtest_intro_mandala', 'action_reactive_advice_should_form_hybrid_culture',
    'action_reactive_advice_royal_court', 'action_reactive_advice_struggle', 'action_reactive_advice_building_needs',
    'action_reactive_advice_construction_queue', 'action_reactive_advice_merchant_introduction',
    'action_reactive_advice_company_direction', 'action_reactive_advice_sponsor_construction',
    'action_reactive_advice_republican_politics',
)
# 1.13.2: alertas sin «_label» que no son consejos, en el orden de los archivos.
ALERTS = (
    'action_nominate_successor', 'action_being_raided', 'action_upgrade_dominance', 'action_can_select_house_ambition',
    'action_elevate_republic_tier', 'action_merchant_company_purpose', 'action_increase_company_size',
    'action_landless_admin_escape_to_realm',
)
# Su nombre lee datos de un ámbito (`[great_project.GetName]`): sin contexto, Localize no lo resuelve.
SCOPED = ('action_targeted_by_mass_rite_conversion', 'action_targeted_by_grand_campaign')
BLOCK = re.compile(r'^(\w+)\s*=\s*\{(.*?)^\}', re.S | re.M)
TUTORIAL = re.compile(r'^\s*type\s*=\s*tutorial\b', re.M)


def game_keys(game: Path) -> tuple[str, ...]:
    """Acciones de tipo tutorial de la instalación, en el orden de los archivos."""
    found: list[str] = []
    for path in sorted((game / 'game/common/important_actions').glob('*.txt')):
        text = path.read_text(encoding='utf-8-sig')
        found += [m.group(1) for m in BLOCK.finditer(text) if TUTORIAL.search(m.group(2))]
    return tuple(found)


LOC_KEY = re.compile(r'^\s*([\w.\-]+):\d*\s+"(.*)"', re.M)
DATA = re.compile(r'\[[^\]|]*\.')


def game_unlabeled(game: Path) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Acciones que no son consejos y no tienen «_label» en inglés: (nombre sin datos, nombre con datos de un ámbito).

    Se omiten las que tampoco tienen nombre (no se muestran: action_laamp_support_expiring_legend).
    """
    texts: dict[str, str] = {}
    for path in sorted((game / 'game/localization/english').rglob('*.yml')):
        for match in LOC_KEY.finditer(path.read_text(encoding='utf-8-sig')):
            texts.setdefault(match.group(1), match.group(2))
    plain: list[str] = []
    scoped: list[str] = []
    for path in sorted((game / 'game/common/important_actions').glob('*.txt')):
        for match in BLOCK.finditer(path.read_text(encoding='utf-8-sig')):
            key = match.group(1)
            if TUTORIAL.search(match.group(2)) or f'{key}_label' in texts or key not in texts:
                continue
            (scoped if DATA.search(texts[key]) else plain).append(key)
    return tuple(plain), tuple(scoped)


def readable(label: str, tooltip: str | None = None) -> str:
    """Etiqueta de la acción: el nombre localizado de una acción sin «_label», el tooltip si su nombre lee un ámbito, o
    la propia etiqueta."""
    pairs = [(f"EqualTo_string({label}, '{key}_label')", f"Localize('{key}')") for key in (*KEYS, *ALERTS)]
    if tooltip:
        pairs += [(f"EqualTo_string({label}, '{key}_label')", tooltip) for key in SCOPED]
    return chain(pairs, label)
