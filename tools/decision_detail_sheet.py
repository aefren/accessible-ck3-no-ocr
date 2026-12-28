"""Detalle de una decisión (decisiondetail_view, vista decision_detail) para tomar decisiones (0.3.5; opciones en 0.7.6).

Segunda hoja pequeña de F8: título, descripción, efectos, requisitos, coste y el botón de la ventana. Se abre desde F8
(DecisionsViewItem.OnSelect), desde una pista o desde otras ventanas; su raíz fija aac_dd_open en sus _show/_hide
nativos (como F1), porque decision_detail no se observa en ningún IsGameViewOpen del juego.

0.7.6 (docs/decisiones-opciones-0.7.6.md): las decisiones con lista de opciones (Aislar capital, Entrar en
aislamiento y 65 más, controlador decision_option_list_controller) se leen y se eligen. La lista solo existe dentro
del widget propio de la decisión (decision_view_widgets/*.gui, creado por el juego en custom_widgets_container con el
contexto DecisionViewWidgetOptionList): sus productores, resolutores e Intro se generan en esos archivos (como
settings_sheet con los tipos de ajuste) y se enlazan con la hoja por variables. Un espejo en el widget anota su
presencia (aac_dd_opts: el título de la decisión), su rótulo y lo que muestra además de la lista.

Decisión del jugador (7 de noviembre de 2026): **Intro elige la opción** enfocada y **Ctrl+Intro pulsa el botón de la
ventana** desde cualquier fila («Elegir una acción» o tomar la decisión), en todas las decisiones. Los botones nativos
se ceden (enabled) mientras la hoja tiene el foco; «Atrás» es una fila con Intro. Al cambiar de vista (siguiente paso
o Atrás), el cursor salta a los efectos o a las opciones y los lee.

0.15.0 (docs/elegir-y-sucesion-0.15.0.md): también los once selectores de select_scope_object (personaje, condado, rito,
dogma, lugar sagrado, ruta, mercado, artefacto, edificio, categoría de bienes y monopolio). Cada archivo lleva la misma
lista «options» con los tipos de su widget (SELECT_WIDGETS). Las decisiones sin segundo paso (mejorar una ciudad…) muestran
el widget en la vista por defecto, la única que tienen: la lista también está presente ahí (WIDGET_VIEW).
"""
from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import campaign_sheets
import main_tab_sheet
from gui_expr import chain, tick
from gui_source import apply_edits, parse
from sheet_engine import Act, Category, NestedRows, Scalar, Sheet, sheet_options
from shortcut_diagnostics import get, join, set_value

SPEC = campaign_sheets.spec('decision_detail')
SOURCE = 'game/gui/window_decisions_detail.gui'
ROOT = 'decisiondetail_view'
NOTICES = ('', 'open', 'category', 'native', 'nativekey')
D = 'DecisionDetailView'
DEFAULT = f'{D}.IsDefaultWidgetShown'
VALID = f'{D}.GetDecision.IsValid'
# Botón visible (decision_detail_buttons): «siguiente paso» en la vista propia, si no el de confirmar.
NEXT_STEP = f'And(Not({DEFAULT}), {D}.HasNextStep)'
CONFIRM = f'[{D}.Confirm]'
TOGGLE = f'[{D}.ToggleCustomWidgetState]'

# --- lista de opciones (widgets de decision_view_widgets) ---
WIDGETS = 'game/gui/decision_view_widgets'
ENTRIES = 'DecisionViewWidgetOptionList.GetEntries'
# Presencia, rótulo y vista del widget de opciones, escritos por su espejo.
OPTS, OPT_LABEL, OPT_VIEW = 'aac_dd_opts', 'aac_dd_optlabel', 'aac_dd_optview'
# archivo → (clave del rótulo de la lista o None, lo que el widget muestra además: 'description', 'effects' o '').
# Todos declaran «Required controller: decision_option_list_controller». activity_debug es de depuración y no se toca.
OPTION_WIDGETS = {
    'decision_view_widget_option_list_generic.gui': ('SELECT_VALID_OPTION', 'description'),
    'decision_view_widget_decision_option_list_controller.gui': (None, ''),
    'decision_view_widget_generic_multichoice_with_effects.gui': ('GENERIC_CHOOSE_OPTION', 'effects'),
    'decision_view_widget_unity_steer_house_direction.gui': ('STEER_HOUSE_UNITY_SELECT_DIRECTION_TITLE', 'effects'),
    'decision_view_widget_pay_tribute.gui': ('PAY_TRIBUTE_DECISION_SELECT_TRIBUTE_TITLE', ''),
    'decision_view_widget_pay_homage.gui': ('PAY_HOMAGE_DECISION_SELECT_GIFT_TITLE', ''),
    'decision_view_widget_petition_liege.gui': ('PETITION_LIEGE_DECISION_SELECT_PETITION_TITLE', ''),
    'decision_view_widget_petition_head_of_faith.gui': ('SELECT_VALID_OPTION', ''),
    'decision_view_widget_commission_artifact.gui': ('COMMISSION_ARTIFACT_DECISION_SELECT_ARTIFACT_TITLE', ''),
    'decision_view_widget_convert_to_mandala.gui': ('CONVERT_TO_MANDALA_DECISION_SELECT_DECREE_TITLE', ''),
    'decision_view_widget_fp3_foundation_ending.gui': ('select_one_of_the_available_option_step_one_top_text', ''),
}
WIDGET_MARKERS = ('Required controller: decision_option_list_controller', f'datamodel = "[{ENTRIES}]"',
                  'onclick = "[DecisionViewWidgetOptionList.OnSelect(Entry.Self)]"', 'enabled = "[Entry.IsEnabled]"',
                  'text = "[Entry.GetName]"')
# Vista que muestra el widget: la propia o, en una decisión sin segundo paso, la única que hay (la de por defecto).
WIDGET_VIEW = f'Or(Not({DEFAULT}), Not({D}.HasNextStep))'
# La vista que se ve es una lista de opciones (el espejo del widget anotó el título de la decisión).
OPTIONS = f'And({WIDGET_VIEW}, EqualTo_string({get(OPTS)}, {D}.GetTitle))'


def view_is(view: str) -> str:
    return f"And({OPTIONS}, GetVariableSystem.HasValue('{OPT_VIEW}', '{view}'))"


class DecisionOptions(NestedRows):
    """Opciones de la decisión: una lista de un nivel cuyos widgets van en el archivo del widget, no en la ventana.

    La presencia sale del espejo (OPTIONS), evaluable en la raíz; todo lo demás (navegación, resolutores de marcas,
    productores e Intro) necesita DecisionViewWidgetOptionList y Entry y se genera con file_widgets.
    """

    def present(self, sheet: Sheet) -> str:
        return OPTIONS

    def widgets(self, s: Sheet, session: str) -> str:
        return ''

    def file_widgets(self, s: Sheet, session: str) -> str:
        return NestedRows.widgets(self, s, session)


OPTION_TEXT = join(['Entry.GetName', "Select_CString(Entry.IsSelected, ', seleccionada', '')",
                    "Select_CString(Entry.IsEnabled, '', ', no disponible')"])
OPTION_LIST = DecisionOptions(
    'options', ENTRIES, OPTION_TEXT, None, detail='Entry.GetTooltip',
    action=Act('DecisionViewWidgetOptionList.OnSelect(Entry.Self)', enabled='Entry.IsEnabled',
               reason="Concatenate('No disponible. ', Entry.GetTooltip)",
               said="Concatenate('Seleccionada: ', Entry.GetName)"))

# --- selectores de un objeto (controlador select_scope_object, 0.15.0) ---
SO, SCOPE_ENTRY = 'DecisionViewWidgetSelectScopeObject', 'SelectScopeObjectEntry'
SELECT_ENTRIES = f'{SO}.GetEntries'
SCOPE = f'{SCOPE_ENTRY}.GetScopeObject'
# El dogma y la relación se escriben en la ventana con una clave de localización, que fuera de su contexto fallaría: se
# rehacen con sus funciones.
RELATION = 'Character.GetRelationToString(GetPlayer)'
# archivo → (datacontext de la fila en el widget nativo, texto de la fila). Solo lo que muestra la fila: los personajes pueden
# estar muertos (antepasados) y el dueño o la categoría de un monopolio pueden faltar, así que no se leen.
SELECT_WIDGETS = {
    'decision_view_widget_select_character.gui': (f'{SCOPE}.GetCharacter', join([
        'Character.GetUINameNoTooltip',
        f"Select_CString(EqualTo_string({RELATION}, ''), '', Concatenate(', ', {RELATION}))"])),
    'decision_view_widget_select_realm_county.gui': (f'{SCOPE}.Title', 'Title.GetNameNoTierNoTooltip'),
    'decision_view_widget_select_rite.gui': (f'{SCOPE}.Rite', 'Rite.GetNameNoTooltip'),
    'decision_view_widget_select_tenet.gui': (f'{SCOPE}.TenetType', 'TenetType.GetName(GetPlayer.GetRite)'),
    'decision_view_widget_select_holy_site.gui': (f'{SCOPE}.HolySite', 'HolySite.GetNameNoTooltip'),
    'decision_view_widget_select_trade_route.gui': (f'{SCOPE}.TradeRoute', 'TradeRoute.GetNameNoTooltip'),
    'decision_view_widget_select_trade_market.gui': (f'{SCOPE}.TradeMarket', 'TradeMarket.GetNameNoTooltip'),
    'decision_view_widget_select_artifact.gui': (f'{SCOPE}.Artifact', 'Artifact.GetNameNoTooltip'),
    'decision_view_widget_select_building.gui': (f'{SCOPE}.BuildingType', 'BuildingType.GetNameNoTooltip'),
    'decision_view_widget_select_trade_good_category.gui': (f'{SCOPE}.TradeGoodCategoryType',
                                                            'TradeGoodCategory.GetNameNoTooltip'),
    'decision_view_widget_select_trade_monopoly.gui': (f'{SCOPE}.TradeMonopoly', join([
        "Select_CString(StringIsEmpty(TradeMonopoly.GetName), '', Concatenate(TradeMonopoly.GetName, '. '))",
        "'Mercado: '", 'TradeMonopoly.GetTradeMarket.GetNameNoTooltip'])),
}
SELECT_MARKERS = ('Required controller: select_scope_object', f'datamodel = "[{SELECT_ENTRIES}]"',
                  f'onclick = "[{SO}.OnSelect(', f'enabled = "[{SCOPE_ENTRY}.IsEnabled]"')
# Los selectores no llevan rótulo en la ventana: los presentan la descripción de la decisión y esta indicación del juego.
SELECT_LABEL, SELECT_VIEW = 'SELECT_VALID_OPTION', 'description'
WIDGET_FILES = (*OPTION_WIDGETS, *SELECT_WIDGETS)


def selector(name: str) -> DecisionOptions:
    """La lista «options» de un widget selector: nombre, seleccionada y disponible; Intro elige como el clic."""
    context, label = SELECT_WIDGETS[name]
    return DecisionOptions(
        'options', SELECT_ENTRIES,
        join([label, f"Select_CString({SCOPE_ENTRY}.IsSelected, ', seleccionada', '')",
              f"Select_CString({SCOPE_ENTRY}.IsEnabled, '', ', no disponible')"]), None,
        detail=f'{SCOPE_ENTRY}.GetTooltip', context=context,
        action=Act(f'{SO}.OnSelect({SCOPE_ENTRY}.Self)', enabled=f'{SCOPE_ENTRY}.IsEnabled',
                   reason=f"Concatenate('No disponible. ', {SCOPE_ENTRY}.GetTooltip)",
                   said=join(["'Seleccionada: '", label])))


BUTTON = (f"Select_CString({NEXT_STEP}, Concatenate({D}.GetNextStepButtonLabel, ', Control Intro'), "
          f"Concatenate({D}.GetConfirmText, Select_CString({D}.CanConfirm, ', Control Intro', "
          f"Concatenate('. No disponible. ', {D}.GetConfirmTooltip))))")
# Ctrl+Intro desde cualquier fila: el botón visible. El primero que actúa es el siguiente paso; sin él, confirmar.
# Sin ninguno habilitado se dice el motivo de la primera Act (act_buttons): el tooltip del botón de confirmar.
CONFIRM_ACTS = (
    Act(f'{D}.ToggleCustomWidgetState', enabled=NEXT_STEP, reread=False,
        reason=f"Concatenate('No se puede tomar la decisión. ', {D}.GetConfirmTooltip)"),
    Act(f'{D}.Confirm', enabled=f'And(Not({NEXT_STEP}), {D}.CanConfirm)',
        said=f"Concatenate('Decisión tomada: ', {D}.GetTitle)"),
)
IMPORTANT = 'Decision.IsImportantForPlayer'
CATEGORIES = (
    Category('decision', "'Decisión'", (
        Scalar('title', f'{D}.GetTitle'),
        Scalar('description', f'{D}.GetDescription', f"Or({DEFAULT}, {view_is('description')})"),
        Scalar('effects', join(["Localize('DECISION_DETAIL_EFFECTS')", "': '", f'{D}.GetEffectDescription']),
               f"And({D}.HasEffect, Or({DEFAULT}, {view_is('effects')}))"),
        Scalar('requirements', join(["Localize('DECISION_DETAIL_REQUIREMENTS')", "': '", f'{D}.GetRequirementsDescription']),
               f'And({DEFAULT}, {D}.HasRequirements)'),
        Scalar('prompt', get(OPT_LABEL), f"And({OPTIONS}, Not(EqualTo_string({get(OPT_LABEL)}, '')))"),
        OPTION_LIST,
        Scalar('unread', "'Esta decisión tiene opciones sin lectura todavía.'", f'And(Not({DEFAULT}), Not({OPTIONS}))'),
        Scalar('cost', f'{D}.GetCostDescription', f'{D}.HasCost'),
        Scalar('back', "Localize('BACK_LABEL')", f'And({DEFAULT}, {D}.HasNextStep)',
               action=Act(f'{D}.ToggleCustomWidgetState', reread=False)),
        Scalar('button', BUTTON, detail=f'{D}.GetConfirmTooltip'),
        Scalar('important', join(["Localize('DECISIONS_VIEW_MAJOR_TOGGLE')",
                                  f"Select_CString({IMPORTANT}, ': marcada', ': sin marcar')"]),
               context=f'{D}.GetDecision',
               action=Act('Decision.OnToggleImportantForPlayer', said=f"Select_CString({IMPORTANT}, 'Desmarcada', 'Marcada')")),
    )),
)
# Al pasar a la vista por defecto (Elegir una acción) se leen los efectos de la opción elegida; al volver (Atrás), la
# lista de opciones.
DEFAULT_TARGET = chain([(f'{D}.HasEffect', "'effects'"), (f'{D}.HasRequirements', "'requirements'"),
                        (f'{D}.HasCost', "'cost'")], "'button'")
VIEW_JUMP = (f"Select_CString({DEFAULT}, 'default', 'custom')",
             f"Select_CString({DEFAULT}, {DEFAULT_TARGET}, Select_CString({OPTIONS}, 'options/first', 'title'))")


def sheet(options: DecisionOptions = OPTION_LIST) -> Sheet:
    """La hoja con la lista de opciones de un widget: las mismas claves y variables, con otro modelo de datos."""
    categories = tuple(replace(c, segments=tuple(options if s is OPTION_LIST else s for s in c.segments)) for c in CATEGORIES)
    return Sheet(
        **sheet_options(SPEC), root=D, root_widget='aac_decision_detail_sheet', identity=f'{D}.GetDecision.GetKey',
        categories=categories, tabs=(), fixed_count=1, notices=NOTICES, confirm=CONFIRM_ACTS, ceded=(CONFIRM, TOGGLE),
        jumps=(VIEW_JUMP,), valid=VALID)


SHEET = sheet()
# aac_dd_open es <prefijo>open, ya entre las variables del motor (como aac_cs_open en F1).
VARIABLES = SHEET.variables() + (OPTS, OPT_LABEL, OPT_VIEW)
MARKERS = (f'onclick = "{CONFIRM}"', f'onclick = "{TOGGLE}"', f'text = "[{D}.GetTitle]"',
           f'text = "[{D}.GetDescription]"', 'type decision_confirm_button = button_primary',
           'onclick = "[Decision.OnToggleImportantForPlayer]"', 'checked = "[Decision.IsImportantForPlayer]"',
           'text = "DECISIONS_VIEW_MAJOR_TOGGLE"', 'button_standard_back = {')


def adapt_window(source: str, session: str) -> str:
    return main_tab_sheet.adapt_dialog(source, SHEET, ROOT, MARKERS, session)


def mirror(label: str | None, view: str) -> str:
    """Anota que la vista mostrada es esta lista. El ciclo corre una vez al crearse aunque no se vea: cada valor comprueba
    su condición dentro de la sentencia (CLAUDE.md, 0.4.1)."""
    shown = f'And({VALID}, {WIDGET_VIEW})'
    statements = '\n'.join((
        set_value(OPTS, f'Select_CString({shown}, {D}.GetTitle, {get(OPTS)})'),
        set_value(OPT_LABEL, f"Select_CString({shown}, {f'Localize({chr(39)}{label}{chr(39)})' if label else chr(39) * 2}, {get(OPT_LABEL)})"),
        set_value(OPT_VIEW, f"Select_CString({shown}, '{view}', {get(OPT_VIEW)})")))
    return f'''widget = {{ name = aac_dd_options_mirror size = {{ 1 1 }} alwaystransparent = yes
        visible = "[{shown}]"
        {tick('aac_dd_options_mirror', statements)}
    }}'''


def adapt_option_widget(name: str, source: str, session: str) -> str:
    """Espejo y lista de opciones de la hoja dentro del widget de la decisión (raíz del archivo)."""
    if name in SELECT_WIDGETS:
        label, view, options = SELECT_LABEL, SELECT_VIEW, selector(name)
        markers = SELECT_MARKERS + (f'datacontext = "[{SELECT_WIDGETS[name][0]}]"',)
    else:
        label, view = OPTION_WIDGETS[name]
        options, markers = OPTION_LIST, WIDGET_MARKERS + ((f'"{label}"',) if label else ())
    missing = [m for m in markers if m not in source]
    if missing:
        raise ValueError(f'Widget de opciones de decisión no reconocido: {name}: {missing}')
    if 'shortcut' in source:
        raise ValueError(f'El widget de opciones tiene atajos nativos: {name}')
    roots = [b for b in parse(source).children if b.kind in ('vbox', 'flowcontainer', 'widget', 'hbox')]
    if len(roots) != 1 or roots[0].get('name') != name.removesuffix('.gui'):
        raise ValueError(f'Raíz del widget de opciones no reconocida: {name}')
    variant = sheet(options)
    if variant.variables() != SHEET.variables():
        raise ValueError(f'La lista de {name} no tiene las claves de la hoja.')
    widgets = mirror(label, view) + '\n' + options.file_widgets(variant, session)
    return apply_edits(source, [(roots[0].closing, roots[0].closing, '\n' + widgets + '\n')])


def build(game: Path, hud: str, session: str, bindings: dict[str, str]) -> tuple[str, dict[str, str]]:
    hud, windows = main_tab_sheet.build(SHEET, SOURCE, adapt_window, game, hud, session, bindings)
    for name in WIDGET_FILES:
        relative = f'{WIDGETS}/{name}'
        windows[relative.removeprefix('game/')] = adapt_option_widget(
            name, (game / relative).read_text(encoding='utf-8-sig'), session)
    return hud, windows


def contract() -> dict[str, object]:
    return main_tab_sheet.contract(SPEC, SHEET, tab_source=None,
                                   shortcuts={'select': 'Intro (elige la opción enfocada; Atrás vuelve a las opciones)',
                                              'confirm': 'Ctrl+Intro (pulsa el botón: siguiente paso o tomar la decisión)'})
