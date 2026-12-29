"""Personalizar un título (title_customization_window, window_title_customization.gui) con el motor de hojas (0.21.0, AACTZ1).

Se abre desde la vista del título y desde la de condado («Personalizar el título»), que ya tenían la fila. Se cambian el nombre,
el adjetivo y el nombre corto; Ctrl+Intro termina desde cualquier fila y el juego pide confirmación (TITLE_CUSTOMIZATION_CONFIRM_BODY:
no se puede deshacer), que lee la hoja de confirmaciones. El botón nativo «Terminar» cede su Intro.
Sin cambiar todavía: el escudo de armas y el color del mapa. Se quedan como están; una fila lo dice.

**Texto.** Los dos campos nativos solo se ven mientras se escribe en cada uno (EDIT dice cuál), como en Buscar título: así el de
nombre no pide el teclado al abrir. Intro o Escape terminan; lo escrito queda puesto (ontextedited lo entrega letra a letra) y se
lee con la función del juego. Los atajos del diseñador de escudos (Ctrl+Z y Ctrl+Y) solo actúan con un cambio del escudo que
deshacer, y desde la hoja no se puede hacer ninguno.
"""
from __future__ import annotations

from pathlib import Path

import campaign_sheets
import main_tab_sheet
from gui_expr import any_of, tick
from gui_source import apply_edits
from sheet_engine import Act, Category, Scalar, Sheet, sheet_options
from shortcut_diagnostics import get, join, set_value

SPEC = campaign_sheets.spec('title_customization')
SOURCE = 'game/gui/window_title_customization.gui'
ROOT = 'title_customization_window'
NOTICES = ('', 'open', 'category', 'native', 'nativekey')
W = 'TitleCustomizationWindow'
T = f'{W}.GetTitle'
EDIT, FIN, FIELD = 'aac_tz_edit', 'aac_tz_fin', 'aac_tz_field'
END = f"GetVariableSystem.Set('{FIN}', 'end')"
# Campo, función que entrega lo escrito, función que lo lee.
FIELDS = (('name', f'{W}.OnEditTitleNameText', f'{W}.GetTitleNameText'),
          ('adjective', f'{W}.OnEditAdjectiveText', f'{W}.GetAdjectiveText'))
FINISH, CAN = f'{W}.OnClickFinish', f'{W}.CanClickFinish'


def writing(field: str) -> str:
    return f"GetVariableSystem.HasValue('{EDIT}', '{field}')"


EDITING = any_of([writing(field) for field, _, _ in FIELDS])


def field_row(field: str, label: str, prompt: str, value: str, detail: str) -> Scalar:
    shown = f"Select_CString(EqualTo_string({value}, ''), 'vacío', {value})"
    return Scalar(field, f"Select_CString({writing(field)}, '{prompt} del título. Intro o Escape terminan', "
                         f"{join([f'{chr(39)}{label}: {chr(39)}', shown, chr(39) + '. Intro: cambiarlo' + chr(39)])})", detail=detail,
                  # La lectura la hace el salto de abajo, cuando el campo ya se ve.
                  action=Act(f"GetVariableSystem.Set('{FIN}', '')", enabled=f'Not({EDITING})', reread=False, then=(
                      f"GetVariableSystem.Set('{FIELD}', '{field}')", f"GetVariableSystem.Set('{EDIT}', '{field}')")))


BLOCKED = f"Select_CString({EDITING}, 'Termina antes de escribir con Intro o Escape', {W}.GetCanClickFinishText)"
HEADER = join(["'Personalizar '", f'{T}.GetNameNoTooltip'])      # CUSTOMIZE_TITLE_HEADER
CATEGORIES = (Category('customization', HEADER, (
    Scalar('title', HEADER),
    field_row('name', 'Nombre', 'Escribe el nombre', f'{W}.GetTitleNameText', "'El nombre del título en todo el juego'"),
    field_row('adjective', 'Adjetivo', 'Escribe el adjetivo', f'{W}.GetAdjectiveText',
              "'El adjetivo del título, por ejemplo, inglés para Inglaterra'"),
    Scalar('definite_form', f"Select_CString({W}.UsesDefiniteForm, 'Nombre corto: activado. Intro: desactivar', "
                            "'Nombre corto: desactivado. Intro: activar')",
           detail="'Activado, el título usa el nombre corto y aparece sin su rango delante'",
           action=Act(f'{W}.ToggleUsesDefiniteForm', enabled=f'Not({EDITING})')),
    Scalar('untouched', "'El escudo y el color del mapa se quedan como están: aún no se pueden cambiar con el teclado'"),
    Scalar('finish', f"Select_CString({CAN}, 'Terminar. Ctrl+Intro; el juego pide confirmación', "
                     f"Concatenate('Terminar, no disponible: ', {W}.GetCanClickFinishText))"),
)),)
SHEET = Sheet(
    **sheet_options(SPEC), root=W, root_widget='aac_title_customization_sheet', identity=f'{T}.GetKey',
    categories=CATEGORIES, tabs=(), fixed_count=1, notices=NOTICES, typing=EDITING, ceded=(f'[{FINISH}]',),
    confirm=(Act(FINISH, enabled=f'And({CAN}, Not({EDITING}))', reason=BLOCKED, reread=False),),
    jumps=((f"Select_CString({EDITING}, {get(EDIT)}, 'leyendo')", get(FIELD)),))
VARIABLES = SHEET.variables() + (EDIT, FIN, FIELD)
CLOSE = f'onclick = "[{W}.Close]"'
EDITBOX = 'editbox_standard_with_label = {'
MARKERS = (CLOSE, f'onclick = "[{FINISH}]"', f'enabled = "[{CAN}]"', f'tooltip = "[{W}.GetCanClickFinishText]"',
           f'onclick = "[{W}.ToggleUsesDefiniteForm]"', f'checked = "[{W}.UsesDefiniteForm]"',
           *(f'text = "[{value}]"' for _, _, value in FIELDS))


def watcher() -> str:
    """Fin de la escritura, fuera del callback del campo; Escape termina de escribir en vez de cerrar la ventana."""
    ending = f"And({EDITING}, GetVariableSystem.HasValue('{FIN}', 'end'))"
    finish = '\n'.join((set_value(EDIT, f"Select_CString({ending}, '', {get(EDIT)})"), set_value(FIN, "''")))
    return f'''widget = {{ name = aac_tz_watch size = {{ 1 1 }} alwaystransparent = yes
        {tick('aac_tz_watch', finish)}
    }}
    button = {{ name = aac_tz_end size = {{ 1 1 }} alpha = 0
        shortcut = close_window enabled = "[And({SHEET.live}, {EDITING})]"
        {set_value(FIN, "'end'", 'onclick')}
    }}'''


def adapt_window(source: str, session: str) -> str:
    adapted = main_tab_sheet.adapt_dialog(source, SHEET, ROOT, MARKERS, session)
    edits = []

    def at(text: str, start: int = 0, only: bool = True) -> int:
        position = adapted.find(text, start)
        if position < 0 or (only and adapted.count(text) != 1):
            raise ValueError(f'Texto nativo de {ROOT} no único: {text}')
        return position

    # Mientras se escribe, Escape solo termina la escritura.
    opening = adapted.index('{', at('blockoverride "button_close"')) + 1
    if CLOSE not in adapted[opening:adapted.index('}', opening)]:
        raise ValueError(f'Botón de cerrar de {ROOT} no reconocido.')
    edits.append((opening, opening, f'\nenabled = "[Not({EDITING})]"'))
    for field, callback, _ in FIELDS:
        edited = at(f'ontextedited = "[{callback}]"')
        box = adapted.rfind(EDITBOX, 0, edited)
        if box < 0:
            raise ValueError(f'Campo {field} de {ROOT} no reconocido.')
        box += len(EDITBOX)
        edits.append((box, box, f'\nvisible = "[{writing(field)}]"'))
        native = 'focus_on_visible = yes' in adapted[box:edited]
        edits.append((edited, edited, ('' if native else 'focus_on_visible = yes\n') +
                      f'onreturnpressed = "[{END}]"\noneditingfinished = "[{END}]"\n'))
    block = main_tab_sheet.root_block(adapted, ROOT)
    edits.append((block.closing, block.closing, '\n' + watcher() + '\n'))
    return apply_edits(adapted, edits)


def build(game: Path, hud: str, session: str, bindings: dict[str, str]) -> tuple[str, dict[str, str]]:
    return main_tab_sheet.build(SHEET, SOURCE, adapt_window, game, hud, session, bindings)


def contract() -> dict[str, object]:
    return main_tab_sheet.contract(SPEC, SHEET, tab_source=None, shortcuts={
        'open': 'Intro (escribir el nombre o el adjetivo; alternar el nombre corto)',
        'confirm': 'Ctrl+Intro (terminar; el juego pide confirmación; el botón nativo cede Intro)',
        'close': 'Escape (nativo); mientras se escribe, Escape termina'})
