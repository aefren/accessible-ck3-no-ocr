"""Buscar título (tecla V, find_title_view, window_find_title.gui) con el motor de hojas (0.20.0, AACFT1).

Una fila para escribir y los títulos que encuentra el juego. Intro sobre un título es el clic nativo de su fila: abre su vista,
que lee la hoja del título; Escape vuelve a los resultados. Ctrl+Intro es el «ir allí» del clic secundario: mueve la cámara al
condado del título (el suyo o, desde ducado, su capital de iure), pone allí el foco de Alt+X, cierra el buscador y se oye
«Cámara en …» (petición «locate» de province_navigation, como la ubicación de F1).

**Texto.** El campo nativo solo se ve mientras se escribe (EDITING), como en el buscador de personajes. Visto en ck3.exe 1.21.2
(0x141189250 y 0x141189440): al abrir la ventana el juego selecciona el texto que quedó de la vez anterior y pide el teclado
para el campo, pero espera a que se vea; por eso oculto no se queda con las flechas. El campo se busca por su nombre, «input»,
que no debe cambiar. FindTitleView no tiene función para vaciarlo ni para saber si hay texto: TEXT recuerda que se escribió
algo y la compañera qué (keyboard_trace.TypedSearch).
La búsqueda se reparte en varios fotogramas: el recuento se dice un momento después de terminar.

**Tope de resultados.** La hoja crea widgets para cada fila: lee los LIMIT primeros, que el juego da por parecido.
Un título sin crear no tiene titular: su fila es otra variante, que no lo lee.
"""
from __future__ import annotations

from pathlib import Path

import campaign_sheets
import main_tab_sheet
from gui_expr import num, tick
from gui_source import apply_edits
from sheet_engine import Act, Category, Rows, Scalar, Sheet, Variant, sheet_options
from shortcut_diagnostics import get, join, set_value

SPEC = campaign_sheets.spec('find_title')
SOURCE = 'game/gui/window_find_title.gui'
ROOT = 'find_title_view'
NOTICES = ('', 'open', 'category', 'native', 'nativekey')
W = 'FindTitleView'
LIMIT = 50
EDIT, FIN, WAIT, TEXT = 'aac_ft_edit', 'aac_ft_fin', 'aac_ft_wait', 'aac_ft_text'
EDITING = f"GetVariableSystem.HasValue('{EDIT}', 'yes')"
WRITTEN = f"GetVariableSystem.HasValue('{TEXT}', 'yes')"
END = f"GetVariableSystem.Set('{FIN}', 'end')"
FOUND = f'{W}.GetTitles'
TITLES = f"DataModelFirst({FOUND}, '(int32){LIMIT}')"
COUNT = f'GetDataModelSize({FOUND})'
SOME = f"GreaterThan_int32({COUNT}, '(int32)0')"
RESULT = join([num(COUNT), f"Select_CString(EqualTo_int32({COUNT}, '(int32)1'), ' título', ' títulos')",
               f"Select_CString(GreaterThan_int32({COUNT}, '(int32){LIMIT}'), '. Se leen los 50 primeros', '')"])

# El nombre lleva su rango («Duchy of Leinster»), salvo en las baronías, que en pantalla se distinguen por la corona.
NAME = join(['Title.GetNameNoTooltip', "Select_CString(Title.IsBarony, Concatenate(', ', Title.GetTierAsNameNoTooltip), '')"])
HOLDER = 'Title.GetHolder'
OPEN = Act('ToggleOnCoatOfArmsClick(Title.GetID)', reread=False)
OWN = 'Or(Title.IsCounty, Title.IsBarony)'      # solo estos tienen provincia propia
CAPITAL = 'Title.GetPreferredCapital'


def locate(province: str, enabled: str) -> Act:
    return Act(f'{province}.PanCameraTo', enabled=enabled, reason="'Este título no tiene capital en el mapa'", reread=False,
               then=(f"GetVariableSystem.Set('aac_province_focus', {province}.GetTitle.GetKey)",
                     "GetVariableSystem.Set('aac_province_request', 'locate')", f'{W}.Close'))


GO = (locate('Title.GetProvince', OWN), locate(f'{CAPITAL}.GetProvince', f'And(Not({OWN}), {CAPITAL}.IsValid)'))
TOOLTIP = 'Title.GetCOADefaultTooltip'
SEARCH = Scalar(
    'search', f"Select_CString({EDITING}, Select_CString({WRITTEN}, "
              "'Escribe el nombre del título. Hay texto escrito. Mantén Retroceso para borrarlo. Intro o Escape terminan', "
              "'Escribe el nombre del título. Intro o Escape terminan'), "
              f"Select_CString({WRITTEN}, 'Buscar por nombre. Hay texto escrito. Intro: cambiarlo', "
              "'Buscar por nombre. Intro: escribir'))",
    detail="'Encuentra cualquier título del juego: imperios, reinos, ducados, condados y baronías'",
    action=Act(f"GetVariableSystem.Set('{FIN}', '')", enabled=f'Not({EDITING})', then=(f"GetVariableSystem.Set('{WAIT}', '')", f"GetVariableSystem.Set('{EDIT}', 'yes')")))
CATEGORIES = (Category('find_title', "Localize('FIND_TITLE')", (
    SEARCH,
    Scalar('count', join([RESULT, "'. Intro: abrir el título. Ctrl+Intro: ir a su condado en el mapa'"]), SOME),
    Rows('titles', TITLES, "''", lazy=True, ctrl=GO, variants=(
        Variant(f'{HOLDER}.IsValid', join([NAME, "', titular: '", f"Select_CString({HOLDER}.IsPlayer, 'tú', {HOLDER}.GetUINameNoTooltip)"]),
                TOOLTIP, OPEN),
        Variant(f'Not({HOLDER}.IsValid)', join([NAME, "', sin titular'"]), TOOLTIP, OPEN))),
    Scalar('no_match', "'Ningún título coincide'", f'And({WRITTEN}, Not({SOME}))'),
), edges=True),)
SHEET = Sheet(
    **sheet_options(SPEC), root=W, root_widget='aac_find_title_sheet', identity="'find_title'",
    categories=CATEGORIES, tabs=(), fixed_count=1, notices=NOTICES, linked=True, typing=EDITING)
VARIABLES = SHEET.variables() + (EDIT, FIN, WAIT, TEXT)
CLOSE = f'onclick = "[{W}.Close]"'
FIELD, DONE = 'editbox_search_field = {', f'onreturnpressed = "[{W}.OnDone]"'
MARKERS = (CLOSE, FIELD, DONE, 'name = "input"', f'ontextedited = "[{W}.OnEdit]"', f'datamodel = "[{FOUND}]"',
           'onclick = "[ToggleOnCoatOfArmsClick(Title.GetID)]"', f'visible = "[{HOLDER}.IsValid]"')


def watcher() -> str:
    """Fin de la escritura (Intro del campo o Escape), fuera del callback del campo; el recuento, cuando la búsqueda asienta.

    La espera va en WAIT, no en FIN: al ocultarse, el campo puede volver a avisar de que se dejó de editar y la perdería.
    """
    said = SHEET.v('said')
    wait = lambda value: f"GetVariableSystem.HasValue('{WAIT}', '{value}')"
    ending = f"And({EDITING}, GetVariableSystem.HasValue('{FIN}', 'end'))"
    finish = '\n'.join((
        set_value(TEXT, f"Select_CString({ending}, 'yes', {get(TEXT)})"),
        set_value(WAIT, f"Select_CString({ending}, 'wait', {get(WAIT)})"),
        set_value(EDIT, f"Select_CString({ending}, '', {get(EDIT)})"),
        set_value(FIN, "''")))
    result = f"Select_CString({SOME}, Concatenate({RESULT}, '. Abajo: recorrerlos'), 'Ningún título coincide')"
    tell = '\n'.join((
        set_value(said, f"Select_CString({wait('say')}, {result}, {get(said)})"),
        set_value(WAIT, f"Select_CString({wait('say')}, '', Select_CString({wait('wait')}, 'say', {get(WAIT)}))")))
    return f'''widget = {{ name = aac_ft_watch size = {{ 1 1 }} alwaystransparent = yes
        {tick('aac_ft_watch', finish)}
    }}
    widget = {{ name = aac_ft_tell size = {{ 1 1 }} alwaystransparent = yes
        {tick('aac_ft_tell', tell, '0.25')}
    }}
    button = {{ name = aac_ft_end size = {{ 1 1 }} alpha = 0
        shortcut = close_window enabled = "[And({SHEET.live}, {EDITING})]"
        {set_value(FIN, "'end'", 'onclick')}
    }}'''


def once(source: str, old: str, new: str) -> str:
    if source.count(old) != 1:
        raise ValueError(f'Texto nativo no único: {old}')
    return source.replace(old, new)


def adapt_window(source: str, session: str) -> str:
    adapted = main_tab_sheet.adapt_root(source, SHEET, ROOT, MARKERS, session)
    # Mientras se escribe, Escape solo termina la escritura. El Intro nativo del campo (OnDone) no se usa: elegiría a ciegas.
    # Ctrl+Intro también lleva el callback de cierre: el botón nativo es el de su blockoverride.
    button = f'blockoverride "button_close"\n\t\t\t{{\n\t\t\t\t{CLOSE}'
    adapted = once(adapted, button, f'{button}\n\t\t\t\tenabled = "[Not({EDITING})]"')
    adapted = once(adapted, FIELD, f'{FIELD}\n\t\t\tvisible = "[{EDITING}]"')
    adapted = once(adapted, DONE, f'focus_on_visible = yes\n\t\t\t\tonreturnpressed = "[{END}]"\n\t\t\t\toneditingfinished = "[{END}]"')
    block = main_tab_sheet.root_block(adapted, ROOT)
    return apply_edits(adapted, [(block.closing, block.closing, '\n' + watcher() + '\n')])


def build(game: Path, hud: str, session: str, bindings: dict[str, str]) -> tuple[str, dict[str, str]]:
    return main_tab_sheet.build(SHEET, SOURCE, adapt_window, game, hud, session, bindings)


def contract() -> dict[str, object]:
    return main_tab_sheet.contract(SPEC, SHEET, tab_source=None, shortcuts={
        'open': 'Intro (escribir; abrir el título)', 'confirm': 'Ctrl+Intro (cámara y foco de Alt+X en su condado)',
        'close': 'Escape o V (nativos); mientras se escribe, Escape termina'})
