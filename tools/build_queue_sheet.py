"""Cola de construcción (build_queue_window, window_build_queue.gui) con el motor de hojas (1.13.1, AACBQ1).

Pedido del jugador (16 de diciembre de 2026, revisión de la vista de condado): la ventana de la coma (`build_queue`,
botón Construcciones del HUD) se abría sin que el mod dijera nada. Se abre con IsGameViewOpen('build_queue') y se ve
mientras no haya una ventana derecha abierta (su propio visible, F2…F8): la hoja usa la misma condición. La vista de
condado no es una ventana derecha y puede verse a la vez: la cola va antes en el registro (toma el foco al abrirse encima)
e Intro sobre una obra la cierra tras el clic nativo, para que hable la ventana que abre el clic.

Categorías (Re Pág/Av Pág), como los tres bloques de la ventana:
- Activa (ACTIVE_LABEL): primero el título con cuántas obras hay activas y en cola (al abrir una hoja solo se dice su
  primer dato); después cada obra con lo que se construye, dónde, el progreso y el tiempo que
  queda (BUILD_QUEUE_ITEM_TOOLTIP_CONSTRUCTING);
- Cola (QUEUE_LABEL): las obras en espera con su puesto en la cola de su posesión; Mayús+V lee lo que les falta para
  empezar (GetDetailsTooltip, BUILD_QUEUE_ITEM_TOOLTIP_DETAILS). Sin obras, BUILD_QUEUE_NO_ITEMS. Al final, la explicación
  nativa (QUEUE_EXPLANATION).
- Reserva (RESERVES_LABEL): una línea por categoría con la cantidad reservada; Intro pasa a la siguiente de los cuatro
  botones nativos (ninguna, 100, 250, 500 y vuelta a ninguna). Al final, RESERVES_EXPLANATION.

En cada obra, Intro es el clic nativo (QueueOrConstructionItem.OnClick, CLICK_TO_SELECT) seguido de cerrar la cola, y
Ctrl+Intro el botón de cerrar
(OnCancelClick; deshabilitado, dice GetCancelTooltip). Reordenar la cola solo se puede arrastrando con el ratón
(DropAbove/DropBelow con GetDraggedDatacontext): sin equivalente de teclado, la hoja no lo ofrece. Escape (nativo) cierra.

Los textos de la ubicación (BUILD_QUEUE_ITEM_NAME_LEVEL, BUILD_QUEUE_ITEM_LOCATION_…_NO_TOOLTIP) se arman aquí: Localize
no recibe el contexto del widget (0.6.22). Cada tipo de obra (residencia, distrito nuevo, edificio) tiene su productor:
GetDomicile y GetDistrict son nulos en las otras.
"""
from __future__ import annotations

from pathlib import Path

import campaign_sheets
import main_tab_sheet
from gui_expr import num, whole
from sheet_engine import Act, Category, Rows, Scalar, Sheet, Variant, sheet_options
from shortcut_diagnostics import join

SPEC = campaign_sheets.spec('build_queue')
SOURCE = 'game/gui/window_build_queue.gui'
ROOT = 'build_queue_window'
NOTICES = ('', 'open', 'category', 'native', 'nativekey')
W = 'BuildQueueWindow'
I = 'QueueOrConstructionItem'
R = 'BuildQueueReserveItem'
ACTIVE = f'{I}.IsActiveConstruction'
ACTIVE_ITEMS = f'{W}.GetActiveConstructionItems'
QUEUED_ITEMS = f'{W}.GetQueuedItems'

# --- una obra (build_queue_item) ---
WHAT = f'{I}.GetWhatTextNoTooltip'
DOMICILE = f'{I}.IsDomicile'
DISTRICT = f'And(Not({DOMICILE}), {I}.IsDistrict)'
BUILDING = f'And(Not({DOMICILE}), Not({I}.IsDistrict))'
# Segunda línea nativa: SelectLocalization( IsDomicile, BUILD_QUEUE_ITEM_NAME_LEVEL, BUILD_QUEUE_ITEM_LOCATION_NO_TOOLTIP ).
KINDS = (
    ('domicile', DOMICILE, join([f'{I}.GetDomicile.GetName', "', nivel '", num(f'{I}.GetDomicileBuildingType.GetTierNumber')])),
    ('district', DISTRICT, join(["'Distrito nuevo en '", f'{I}.GetHolding.GetNameNoTooltip'])),
    ('building', BUILDING, join([f'{I}.GetDistrict.GetType.GetNameNoTooltip', "' en '", f'{I}.GetHolding.GetNameNoTooltip'])),
)
# widget_in_construction_indicator (progresspie con max = 100) y widget_in_build_queue_indicator («#N»).
STATES = (
    ('active', ACTIVE, join(["'. En construcción, '", whole(f'{I}.GetConstructingProgress'), "'%. Tiempo restante: '",
                             f'{I}.GetConstructionEndDate.GetTimeToDate']), "''"),
    ('queued', f'Not({ACTIVE})', join(["'. En cola, puesto '", num(f'{I}.GetLocalQueuePosition'), "' en su posesión'"]),
     join(["'Esperando para empezar la obra: '", f'{I}.GetDetailsTooltip'])),
)
CANCEL_HINT = f"Select_CString({I}.CanCancel, '. Ctrl+Intro: cancelar', '')"
# La vista de condado no es una ventana derecha (sonda AACZ1 de la sesión a39d268f: county=1 con todas las clases a 0) y
# puede verse junto a la cola; la cola, registrada antes, se quedaría el foco. Tras el clic nativo se cierra la cola para
# que lo tome la ventana que abre el clic.
SELECT = Act(f'{I}.OnClick', reread=False, then=("CloseGameView('build_queue')",))
CANCEL = Act(f'{I}.OnCancelClick', enabled=f'{I}.CanCancel', reason=f'{I}.GetCancelTooltip', reread=False,
             said=f"Select_CString({ACTIVE}, 'Construcción cancelada', 'Obra quitada de la cola')")
ITEM_VARIANTS = tuple(
    Variant(f'And({kind}, {state})', join([WHAT, "'. '", where, tail, CANCEL_HINT]), detail, SELECT)
    for _, kind, where in KINDS for _, state, tail, detail in STATES)


def items(key: str, model: str) -> Rows:
    return Rows(key, model, "''", variants=ITEM_VARIANTS, lazy=True, ctrl=(CANCEL,))


# Cabecera (BUILD_QUEUE_WINDOW_TITLE) con las obras de cada bloque, con las etiquetas nativas.
TITLE = join(["Localize('BUILD_QUEUE_WINDOW_TITLE')", "'. '", "Localize('ACTIVE_LABEL')", "': '",
              num(f'GetDataModelSize({ACTIVE_ITEMS})'), "'. '", "Localize('QUEUE_LABEL')", "': '",
              num(f'GetDataModelSize({QUEUED_ITEMS})')])

# --- la reserva (build_queue_reserve_tutorial_uses_this) ---
AMOUNTS = ('0', '100', '250', '500')


def amount(value: str) -> str:
    return "Localize('NONE')" if value == '0' else f"'{value}'"


def reserved(value: str) -> str:
    return f"{R}.IsAmountReserved( '(int32){value}' )"


def reserve(following: str) -> Act:
    """Intro: el botón nativo de la cantidad siguiente."""
    return Act(f"{R}.OnValueChangeButtonClick( '(int32){following}' )", said=join(["'Reserva: '", amount(following)]))


RESERVE_VARIANTS = (
    *(Variant(reserved(value), join([f'{R}.GetCategoryName', "': '", amount(value), "'. Intro: reservar '", amount(following)]),
              action=reserve(following))
      for value, following in zip(AMOUNTS, AMOUNTS[1:] + AMOUNTS[:1])),
    # Ninguno de los cuatro botones abajo: no debería ocurrir; Intro empieza por el primero.
    Variant(f"Not(Or({reserved('0')}, Or({reserved('100')}, Or({reserved('250')}, {reserved('500')}))))",
            join([f'{R}.GetCategoryName', "'. Intro: reservar '", amount('100')]), action=reserve('100')),
)
CATEGORIES = (
    # Al abrirse solo se dice el primer dato: el título y las cuentas identifican la ventana. Con él la categoría existe
    # siempre, también sin obras activas (la ventana oculta entonces el bloque): el motor abre en la primera categoría fija.
    Category('active', "Localize('ACTIVE_LABEL')", (Scalar('title', TITLE), items('active_items', ACTIVE_ITEMS))),
    Category('queue', "Localize('QUEUE_LABEL')", (
        items('queued_items', QUEUED_ITEMS),
        Scalar('no_items', "Localize('BUILD_QUEUE_NO_ITEMS')", f'IsDataModelEmpty( {QUEUED_ITEMS} )'),
        Scalar('queue_explanation', "Localize('QUEUE_EXPLANATION')"),
    )),
    Category('reserve', "Localize('RESERVES_LABEL')", (
        Rows('reserves', f'{W}.AccessReserves', "''", variants=RESERVE_VARIANTS),
        Scalar('reserve_explanation', "Localize('RESERVES_EXPLANATION')"),
    )),
)
SHEET = Sheet(
    **sheet_options(SPEC), root=W, root_widget='aac_build_queue_sheet', identity="'build_queue'",
    categories=CATEGORIES, tabs=(), fixed_count=len(CATEGORIES), notices=NOTICES)
VARIABLES = SHEET.variables()
MARKERS = (f'datamodel = [{ACTIVE_ITEMS}]', f'datamodel = [{QUEUED_ITEMS}]', f'datamodel = "[{W}.AccessReserves]"',
           f'onclick = "[{I}.OnCancelClick]"', f'onclick = "[{I}.OnClick]"', 'text = "BUILD_QUEUE_NO_ITEMS"',
           f"onclick = \"[{R}.OnValueChangeButtonClick( '(int32)500' )]\"", "onclick = \"[CloseGameView('build_queue')]\"")


def adapt_window(source: str, session: str) -> str:
    return main_tab_sheet.adapt_root(source, SHEET, ROOT, MARKERS, session)


def build(game: Path, hud: str, session: str, bindings: dict[str, str]) -> tuple[str, dict[str, str]]:
    return main_tab_sheet.build(SHEET, SOURCE, adapt_window, game, hud, session, bindings)


def contract() -> dict[str, object]:
    return main_tab_sheet.contract(SPEC, SHEET, tab_source=None, shortcuts={
        'open': 'Intro (obra: el clic nativo y cerrar la cola; reserva: la cantidad siguiente)',
        'confirm': 'Ctrl+Intro (cancelar la obra o quitarla de la cola)', 'close': 'Escape (nativo)'})
