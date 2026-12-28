"""Historia de un título y añadirle una ley de sucesión, con el motor de hojas (0.16.0, AACTH1).

Dos ventanas pequeñas que solo se abren desde la hoja del título y nunca a la vez con el teclado: una hoja con una variante
por ventana (main_tab_sheet.build_windows). Las dos se crean en cada uso y no tienen _show ni _hide propios: latido.

Historia (title_history_window): una fila por cambio de titular, en el orden de la ventana: la fecha, el titular y cómo pasó
a sus manos; Intro abre su ficha y cierra esta ventana y la del título, como los pretendientes. Un título sin titular en una
época no tiene Character: esa fila es otra variante, que no lo lee.

Leyes (title_add_law_window): las leyes que se pueden añadir con su coste; Intro elige y Ctrl+Intro añade la elegida con el
botón del juego, que cede Intro. Los efectos de la elegida solo se leen con una ley elegida.
"""
from __future__ import annotations

from pathlib import Path

import campaign_sheets
import main_tab_sheet
from gui_expr import num
from sheet_engine import Act, Category, Rows, Scalar, Sheet, Variant, sheet_options
from shortcut_diagnostics import join

SPEC = campaign_sheets.spec('title_child')
NOTICES = ('', 'open', 'category', 'native', 'nativekey')
HISTORY, LAWS = 'TitleHistoryWindow', 'TitleAddLawWindow'
CLOSE_TITLE = "CloseGameView( 'title_view_window' )"


def optional(condition: str, value: str) -> str:
    return f"Select_CString({condition}, {value}, '')"


def after(value: str) -> str:
    return f"Select_CString(EqualTo_string({value}, ''), '', Concatenate('. ', {value}))"


def sheet(root: str, identity: str, category: Category, **options) -> Sheet:
    return Sheet(**sheet_options(SPEC), root=root, root_widget='aac_title_child_sheet', identity=identity,
                 categories=(category,), tabs=(), fixed_count=1, notices=NOTICES, **options)


# --- historia ---
H = 'TitleHistory'
DATE, TRANSFER = f'{H}.GetDate.GetString', f'{H}.GetTitleTransferName'
OPEN_HOLDER = Act('DefaultOnCharacterClick(Character.GetID)', then=(f'{HISTORY}.Close', CLOSE_TITLE), reread=False)
HISTORY_SHEET = sheet(HISTORY, join(["'history/'", f'{HISTORY}.GetTitle.GetKey']), Category('title_child', "'Historia del título'", (
    Scalar('heading', join(["'Historia de '", f'{HISTORY}.GetTitle.GetNameNoTooltip', "': '",
                            num(f'GetDataModelSize({HISTORY}.GetHistory)'), "' cambios'"])),
    Rows('entries', f'{HISTORY}.GetHistory', "''", context=f'{H}.GetCharacter', lazy=True, variants=(
        Variant('Character.IsValid',
                join([DATE, "'. '", 'Character.GetUINameNoTooltip', "', '", TRANSFER,
                      optional('Character.HasDynasty', join(["'. Casa '", 'Character.GetDynastyHouseNameNoTooltip']))]),
                'Character.GetRelationToStringExtended(GetPlayer)', OPEN_HOLDER),
        Variant('Not(Character.IsValid)', join([DATE, "'. Sin titular, '", TRANSFER])))),
), empty="'Sin historia.'"))

# --- leyes ---
LAW, SELECTED = 'Law', f'{LAWS}.GetSelectedLaw'
HAS_LAW = f'{LAWS}.HasSelectedLaw'
CONFIRM = Act(f'{LAWS}.Select', enabled=f'{LAWS}.CanSelect', reason=f'{LAWS}.GetSelectTooltip', said="'Añadiendo la ley'")
ADD = "Localize('TITLE_VIEW_TITLE_ADD_LAW_CONFIRM')"
LAW_SHEET = sheet(LAWS, join(["'laws/'", f'{LAWS}.GetTitle.GetKey']), Category('title_child', "'Añadir ley de sucesión'", (
    Scalar('heading', join(["'Añadir una ley de sucesión a '", f'{LAWS}.GetTitle.GetNameNoTooltip', "'. Intro: elegir'"]),
           detail="'La ley solo afecta a este título, no a los demás de tu señorío.'"),
    Rows('laws', f'{LAWS}.GetLawItems',
         join([f'{LAW}.GetNameNoTooltip', optional('LawItem.IsSelected', "', elegida'"), after(f'{LAW}.GetEnactCostForPlayer')]),
         f'{LAW}.GetEnactBreakdownForPlayer', context='LawItem.GetLaw',
         action=Act('LawItem.OnClick', said=join(["'Elegida: '", f'{LAW}.GetNameNoTooltip']))),
    Scalar('effects', join(["'Efectos de '", f'{LAW}.GetNameNoTooltip', optional(f'{LAW}.HasSubName', join(["', '", f'{LAW}.GetSubName'])),
                            "': '", f'{LAW}.GetEffectDescription', after(f'{LAW}.GetTitleEnactEffectDescriptionForPlayer( {LAWS}.GetTitle )')]),
           HAS_LAW, context=SELECTED, lazy=True),
    Scalar('cost', join(["'Coste: '", f'{LAW}.GetEnactCostForPlayer']), HAS_LAW, f'{LAW}.GetEnactBreakdownForPlayer',
           context=SELECTED, lazy=True),
    Scalar('confirm', join([ADD, f"Select_CString({LAWS}.CanSelect, ': Ctrl+Intro', '. No disponible, Mayús+V lee el motivo')"]),
           detail=f'{LAWS}.GetSelectTooltip'),
)), confirm=(CONFIRM,), ceded=(f'[{LAWS}.Select]',))

SHEET = LAW_SHEET
VARIABLES = SHEET.variables() + (main_tab_sheet.seen(SHEET),)
WINDOWS = (
    ('game/gui/window_title_add_law.gui', 'title_add_law_window',
     (f'datamodel = "[{LAWS}.GetLawItems]"', 'on_finish = "[LawItem.OnClick]"', f'datacontext = "[{SELECTED}]"',
      f'onclick = "[{LAWS}.Select]"', f'enabled = "[{LAWS}.CanSelect]"', f'tooltip = "[{LAWS}.GetSelectTooltip]"'), LAW_SHEET, False),
    ('game/gui/window_title_history.gui', 'title_history_window',
     (f'datamodel = "[{HISTORY}.GetHistory]"', 'datacontext = "[TitleHistory.GetCharacter]"',
      'text = "[TitleHistory.GetTitleTransferName]"', f'onclick = "[{HISTORY}.Close]"'), HISTORY_SHEET, False),
)
SOURCE = WINDOWS[0][0]


def build(game: Path, hud: str, session: str, bindings: dict[str, str]) -> tuple[str, dict[str, str]]:
    return main_tab_sheet.build_windows(SHEET, WINDOWS, game, hud, session, bindings, fresh=True)


def contract() -> dict[str, object]:
    return main_tab_sheet.contract(SPEC, SHEET, tab_source=None, shortcuts={
        'open': 'Intro (elegir la ley; en la historia, la ficha del titular)', 'confirm': 'Ctrl+Intro (añadir la ley elegida)',
        'close': 'Escape (nativo, vuelve al título)'})
