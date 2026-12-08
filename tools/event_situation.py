"""Bloque de la Situación en los eventos de pantalla completa (0.10.4, docs/situaciones-eventos-0.10.4.md).

Los eventos de una Situación (el ciclo dinástico de China, la Iglesia cristiana, güelfos y gibelinos, la Gran Estepa)
añaden bajo la descripción el widget `situation_info` (`event_window_widgets/event_window_widget_situation_info*.gui`):
«You are in the Unaligned of The Dynastic Cycle.» y unos iconos con su nombre («Tension Era», «Unaligned»). Como en la
Contienda (`event_accessibility.struggle`), un widget propio en la raíz de cada variante escribe ese texto en
`aac_event_extra`, que la fila de descripción lee tras la narración.

Solo se lee lo que la ventana nativa ya evalúa a la vista (los nombres de los iconos y la frase de inicio), más la
descripción de la fase o la era, cuyo objeto existe siempre que el icono se ve. Los tooltips con variables de script
(poder del movimiento, líder del movimiento) se dejan fuera: el juego solo los evalúa al pasar el ratón.

`Localize` no recibe el contexto de datos del widget (gui_text.py): las claves con contexto se copian de la
localización nativa a `aac_events_l_<idioma>.yml` con los objetos cambiados por variables capturadas antes.
"""
from __future__ import annotations

import re
from pathlib import Path

from gui_expr import any_of
from gui_source import apply_edits, parse
from shortcut_diagnostics import get, join, set_value

DIRECTORY = 'gui/event_window_widgets'
SITUATION = 'Situation'
PLAYER = 'Character.Self'
GROUP = f'Situation.GetParticipantGroupByCharacter({PLAYER})'
PHASE = 'Situation.GetTopSubRegion.GetCurrentPhase'
BREAK = "Localize('double_line_break')"

# Variables que las claves reescritas leen en lugar de los objetos.
CAPTURES = (
    ('aac_sit_name', 'Situation.GetName'),
    ('aac_sit_group', f'{GROUP}.GetName'),
    ('aac_sit_phase', f'{PHASE}.GetName'),
)

# Claves nativas con contexto: archivo de localización (con {language}) y expresiones que se sustituyen.
# Las expresiones se buscan sin tener en cuenta los espacios (la localización escribe «( Character.Self )»).
REPLACEMENTS = {
    r'Situation\.GetParticipantGroupByCharacter\(\s*Character\.Self\s*\)\.GetName': "GetVariableSystem.Get('aac_sit_group')",
    r'Situation\.GetName': "GetVariableSystem.Get('aac_sit_name')",
    r'SituationPhase\.GetName': "GetVariableSystem.Get('aac_sit_phase')",
    r"Character\.Custom\(\s*'GetMyMovement'\s*\)": "GetVariableSystem.Get('aac_sit_movement')",
}
LOCALIZATION = {
    'SITUATION_START_EVENT_DESC': 'situations/situations_l_{language}.yml',
    'GG_SITUATION_START_EVENT_DESC': 'situations/situation_guelph_ghibelline_l_{language}.yml',
    'GG_INFO_WINDOW_CURRENT_PHASE': 'situations/situation_guelph_ghibelline_l_{language}.yml',
    'DYNASTIC_CYCLE_WINDOW_CURRENT_ERA': 'situations/situation_dynastic_cycle_l_{language}.yml',
    'DYNASTIC_CYCLE_EVENT_MY_MOVEMENT_HEADER': 'situations/situation_dynastic_cycle_l_{language}.yml',
    'CHRISTIAN_CHURCH_EVENT_CURRENT_CHAPTER': 'dlc/pam/pam_christian_situation_l_{language}.yml',
}


def own(key: str) -> str:
    return f"Localize('AAC_EVENT_{key}')"


def member_of(keys: tuple[str, ...]) -> str:
    """El jugador está en uno de estos grupos: la misma condición que el visible de cada icono nativo."""
    return any_of([f"ObjectsEqual({GROUP}, Situation.GetTopParticipantGroupByKey('{key}').Self)" for key in keys])


DYNASTIC_MOVEMENTS = ('expansion_movement', 'advancement_movement', 'conservative_movement',
                      'pro_hegemon_movement', 'undecided_movement', 'hegemon_ruler', 'other_rulers')
CHURCH_GROUPS = ('christian_clerical_main_power_rulers', 'christian_regular_main_power_rulers',
                 'christian_clerical_secondary_powers_rulers', 'christian_regular_secondary_powers_rulers',
                 'christian_clerical_heretic_rulers', 'christian_regular_heretic_rulers')

# Párrafos de cada variante, en el orden de la ventana; una cadena vacía no se oye (la compañera junta párrafos).
VARIANTS: dict[str, tuple[str, ...]] = {
    'event_window_widget_situation_info.gui': (own('SITUATION_START_EVENT_DESC'),),
    'event_window_widget_situation_info_dynastic_cycle.gui': (
        own('SITUATION_START_EVENT_DESC'),
        own('DYNASTIC_CYCLE_WINDOW_CURRENT_ERA'),
        f'{PHASE}.GetType.GetDesc',
        f"Select_CString({member_of(DYNASTIC_MOVEMENTS)}, {own('DYNASTIC_CYCLE_EVENT_MY_MOVEMENT_HEADER')}, '')"),
    'event_window_widget_situation_info_christian_church.gui': (
        own('SITUATION_START_EVENT_DESC'),
        own('CHRISTIAN_CHURCH_EVENT_CURRENT_CHAPTER'),
        f"Select_CString({member_of(CHURCH_GROUPS)}, Character.Custom('GetMyChurchPowerNoTooltip'), '')"),
    'event_window_widget_situation_info_guelph_ghibelline.gui': (
        own('GG_SITUATION_START_EVENT_DESC'),
        own('GG_INFO_WINDOW_CURRENT_PHASE'),
        f'{PHASE}.GetType.GetDesc'),
    'event_window_widget_situation_info_the_great_steppe.gui': (
        own('SITUATION_START_EVENT_DESC'),
        "Localize('THE_GREAT_STEPPE_SITUATION_INFO_FERTILITY_TITLE')",
        "Localize('THE_GREAT_STEPPE_SITUATION_INFO_SEASONS_TITLE')",
        "Localize('THE_GREAT_STEPPE_SITUATION_INFO_MIGRATION_TITLE')"),
}
OUTPUTS = tuple(f'{DIRECTORY}/{name}' for name in VARIANTS)
# Lo que cada variante nativa debe seguir enseñando para que la tabla sea fiel (además del hash del contrato).
NATIVE_TEXTS = {
    'event_window_widget_situation_info.gui': ('SITUATION_START_EVENT_DESC', 'SITUATION_INFO_WIDGET_DEBUG'),
    'event_window_widget_situation_info_dynastic_cycle.gui': ('DYNASTIC_CYCLE_WINDOW_CURRENT_ERA', "Character.Custom('GetMyMovement')",
                                                              *DYNASTIC_MOVEMENTS),
    'event_window_widget_situation_info_christian_church.gui': ('CHRISTIAN_CHURCH_EVENT_CURRENT_CHAPTER', 'GetMyChurchPowerNoTooltip',
                                                                *CHURCH_GROUPS),
    'event_window_widget_situation_info_guelph_ghibelline.gui': ('GG_SITUATION_START_EVENT_DESC', 'GG_INFO_WINDOW_CURRENT_PHASE'),
    'event_window_widget_situation_info_the_great_steppe.gui': ('THE_GREAT_STEPPE_SITUATION_INFO_FERTILITY_TITLE',
                                                                'THE_GREAT_STEPPE_SITUATION_INFO_SEASONS_TITLE',
                                                                'THE_GREAT_STEPPE_SITUATION_INFO_MIGRATION_TITLE'),
}


def text(relative: str) -> str:
    """Texto de la variante: párrafos separados por un salto doble."""
    parts = VARIANTS[Path(relative).name]
    return join([p for part in parts for p in (part, BREAK)][:-1])


def adapt(source: str, relative: str, owned: str) -> str:
    """Añade a la raíz de la variante el widget que escribe `aac_event_extra` mientras el evento tiene el foco.

    `owned` es la condición de evento enfocado del adaptador (la misma que usa la Contienda). El estado se despacha con
    TriggerAnimation porque Select_CString no cortocircuita: fuera del evento propio no se evalúa ningún objeto.
    """
    name = Path(relative).name
    for native in NATIVE_TEXTS[name]:
        if native not in source:
            raise ValueError(f'La variante de situación cambió: {relative} ({native})')
    root = parse(source).children[0]
    movement = ("\n            " + set_value('aac_sit_movement', "Character.Custom('GetMyMovement')", 'on_start')
                if 'dynastic_cycle' in name else '')
    captures = '\n            '.join(set_value(key, getter, 'on_start') for key, getter in CAPTURES)
    dispatch = f"Select_CString({owned}, 'aac_event_situation_set', 'aac_event_situation_noop')"
    widget = f'''widget = {{ name = aac_event_situation_info size = {{ 1 1 }} alwaystransparent = yes
        datacontext = "[EventWindowCustomWidgetSituationInfo.GetSituation]"
        datacontext = "[GetPlayer]"
        state = {{ name = aac_event_situation_wait trigger_on_create = yes duration = 0.05 next = aac_event_situation_step on_finish = "[NOP]" }}
        state = {{ name = aac_event_situation_step duration = 0.01 next = aac_event_situation_wait
            on_finish = "[PdxGuiWidget.TriggerAnimation({dispatch})]" }}
        state = {{ name = aac_event_situation_set duration = 0.001
            {captures}{movement}
            {set_value('aac_event_extra', text(relative), 'on_start')} }}
        state = {{ name = aac_event_situation_noop duration = 0.001 on_start = "[NOP]" }}
    }}'''
    return apply_edits(source, [(root.closing, root.closing, '\n' + widget)])


def localization_lines(game: Path, language: str) -> list[str]:
    """Claves AAC_EVENT_<clave> copiadas de la localización nativa con el contexto cambiado por variables."""
    lines = []
    for key, pattern in LOCALIZATION.items():
        source = game / 'game/localization' / language / pattern.format(language=language)
        matches = re.findall(r'^\s*' + key + r':(?:[0-9]+)?\s*(".*")\s*$', source.read_text(encoding='utf-8-sig'), re.MULTILINE)
        if len(matches) != 1:
            raise ValueError(f'Localización de situación no única: {language}/{key}')
        value = matches[0]
        for expression, replacement in REPLACEMENTS.items():
            value = re.sub(expression, replacement, value)
        if re.search(r'\bSituation(?:Phase)?\.|Character\.', value):
            raise ValueError(f'Contexto de situación no adaptado: {language}/{key}')
        lines.append(f' AAC_EVENT_{key}:0 {value}')
    return lines


def localization_sources(language: str) -> list[str]:
    return sorted({f'game/localization/{language}/' + p.format(language=language) for p in LOCALIZATION.values()})
