"""Inventario de un personaje (inventory_view, window_inventory.gui) con el motor de hojas (0.21.0, AACIN1).

Se abre desde F1 («Inventario»), el botón de la ficha del juego: el tuyo o el de otro personaje con artefactos o derechos.

- **Equipado**: las nueve casillas, con lo que llevan. Intro sobre una deja en «Artefactos» solo lo que cabe en ella y lleva allí el
  cursor (el clic nativo de la casilla); otra vez quita el filtro. Ctrl+Intro quita el artefacto. Una casilla vacía que no se puede
  usar dice el motivo del juego.
- **Artefactos**: los de llevar encima. Intro abre el detalle; Ctrl+Intro es el clic nativo de la fila: equipar o quitar.
- **Artefactos de la corte**: los de exposición, que la ventana lista aparte (con corte real se colocan en ella, aún sin lectura).
- **Derechos**: sobre artefactos ajenos; Intro abre el detalle, desde donde se roban, se reta o se declara la guerra.
- **Orden y encargos**: el sentido del orden y si la decisión de encargar un artefacto está disponible. El criterio de orden no se
  puede cambiar: el desplegable solo tiene onselectionchanged, sin función que elija una opción (como «Ordenar por» en 0.18.0).
  La decisión no se abre desde aquí: su hoja va debajo de F1, que sigue abierta, y no se oiría.

El artefacto de una casilla vacía es nulo: cada casilla son dos filas y la ocupada solo existe con él (lazy). Las filas de la lista que
no tocan (de la corte, o que no caben en la casilla elegida) se saltan y no leen su texto.
Sin lectura: consagrar artefactos (interacciones del menú de personaje) y el puesto de anticuario, que ya está en F1 y en la Corte.
"""
from __future__ import annotations

from pathlib import Path

import artifact_parts as parts
import campaign_sheets
import main_tab_sheet
from artifact_parts import A, NAME, OWNER
from gui_expr import chain, num, size
from interaction_parts import optional
from sheet_engine import Act, Category, NestedRows, Rows, Scalar, Sheet, Variant, sheet_options
from shortcut_diagnostics import join

SPEC = campaign_sheets.spec('inventory')
SOURCE = 'game/gui/window_inventory.gui'
ROOT = 'inventory_view'
NOTICES = ('', 'open', 'category', 'native', 'nativekey')
W = 'InventoryView'
C = f'{W}.GetCharacter'
MINE = f'{C}.IsLocalPlayer'
S = 'InventorySlot'
NEW_ARTIFACTS = 'AccessLocalPlayerCachedData.AccessNewArtifacts'
SELECTED, CHOSEN = f'{W}.GetSelectedSlot', f'{W}.HasSelectedSlot'
NO_COURT = "GetVariableSystem.Clear( 'court_artifacts' )"       # los clics nativos de casilla lo llevan detrás
# En el orden de la pantalla (widget_inventory_slot_layout).
SLOTS = ('crown', 'journal', 'regalia', 'weapon', 'armor', 'brooch', 'trinket_1', 'trinket_2', 'trinket_3')


def slot(key: str) -> str:
    return f"Inventory.GetSlot('{key}')"


def slot_rows(key: str) -> tuple[Scalar, Scalar]:
    """Casilla ocupada y casilla vacía."""
    here = slot(key)
    # Las tres de baratijas se llaman igual en el juego: en pantalla las distingue el sitio.
    label = join([f'{S}.GetName', f"' {key[-1]}'"]) if key.startswith('trinket_') else f'{S}.GetName'
    chosen = f"Select_CString({W}.IsSelectedSlot( {S}.Self ), '. Elegida. Intro: quitar el filtro', '. Intro: ver los que caben')"
    free = f'And({MINE}, {W}.IsSlotAvailable( {S}.Self ))'
    return (
        Scalar(key, join([label, "': '", NAME, "', '", f'{A}.GetRarity', parts.WORN, chosen, optional(MINE, "'. Ctrl+Intro: quitarlo'")]),
               f'Not({here}.IsEmpty)', parts.DETAIL, context=(here, f'{S}.GetArtifact'), lazy=True,
               action=Act(f'{W}.OnClickSlot( {S}.Self )', then=(NO_COURT,), reread=False),
               ctrl=(Act(f'{W}.Unequip( {S}.GetArtifact )', enabled=MINE, reason="'No es tu inventario'",
                         said=join(["'Quitando '", NAME]), reread=False),)),
        Scalar(f'{key}_empty', join([label, "': vacía'", f"Select_CString({MINE}, Select_CString({free}, {chosen}, "
                                     "'. No disponible, Mayús+V lee el motivo'), '')"]),
               f'{here}.IsEmpty', f"Select_CString({MINE}, {W}.GetSlotAvailabilityTooltip( {S}.Self ), '')", context=here, lazy=True,
               action=Act(f'{W}.ToggleSelectedSlot( {S}.Self )', enabled=free, then=(NO_COURT,), reread=False,
                          # 0.21.2: el tooltip evaluado en el onclick no conoce la casilla y deja un error en error.log (sesión b917ea4a).
                          reason=f"Select_CString({MINE}, 'No disponible. Mayús+V lee el motivo', 'No es tu inventario')")))


def details() -> Act:
    """Botón de detalles: también quita la marca de nuevo."""
    return Act(f"ToggleGameViewData( 'artifact_details', {A}.GetID )", then=(f'LocalPlayerNewArtifacts.RemoveNewArtifact( {A}.Self )',),
               reread=False)


EQUIPPED = f'Inventory.IsEquipped( {A}.Self )'
ENTRY = join([NAME, "', '", f'{A}.GetRarityAndSlotType'])
STATUS = join([parts.WORN, optional(f'LocalPlayerNewArtifacts.IsNewArtifact( {A}.Self )', "', nuevo'")])
EQUIP = Act(f'{W}.OnClickArtifact( {A}.Self )', enabled=f'And({MINE}, Or({EQUIPPED}, {A}.CanPlayerEquip))', reread=False,
            reason=f"Select_CString({MINE}, {parts.CANNOT_EQUIP}, 'No es tu inventario')",
            said=join([f"Select_CString({EQUIPPED}, 'Quitando ', 'Equipando ')", NAME]))
SORTED = f'{W}.GetSortedArtifacts'
# Condición nativa de la fila, con la casilla elegida en contexto.
FITS = f'And({A}.IsInventoryArtifact, Or(Not({CHOSEN}), {S}.CanHoldArtifact( {A}.Self )))'
CLAIMS = f'{W}.GetArtifactClaimsList.GetClaims'
CLAIM = join([NAME, "', '", f'{A}.GetRarityAndType', optional('ArtifactClaim.IsHouseClaim', "', derecho de la casa'"),
              optional('ArtifactClaim.IsPersonalClaim', "', derecho personal'")])
DESCENDING = f'{W}.IsArtifactSortOrderDescending'
HELP = "'. Intro: detalles. Ctrl+Intro: equipar o quitar'"
CATEGORIES = (
    Category('slots', "'Equipado'", tuple(row for key in SLOTS for row in slot_rows(key))),
    Category('artifacts', "'Artefactos'", (
        Scalar('slot_filter', join(["'Solo los que caben en '", f'{S}.GetName', f"Select_CString({MINE}, {HELP}, '. Intro: detalles')",
                                    "'. Intro aquí: ver todos'"]), CHOSEN, context=SELECTED, lazy=True,
               action=Act(f'{W}.ClearSelectedSlot', reread=False)),
        Scalar('all_artifacts', join(["'Todos los artefactos: '", num("Inventory.GetNumOfArtifactInCategory( 'inventory' )"),
                                      f"Select_CString({MINE}, {HELP}, '. Intro: detalles')"]), f'Not({CHOSEN})'),
        NestedRows('artifact_rows', SORTED, join([ENTRY, optional(EQUIPPED, "', equipado'"), STATUS]), None,
                   detail=join([parts.DETAIL, optional(MINE, join(["'. '", f'{W}.GetArtifactOnClickTooltip( {A}.Self )']))]),
                   context=(NEW_ARTIFACTS, SELECTED), visible=FITS, lazy=True, numbered=False, action=details(), ctrl=(EQUIP,)),
        Scalar('no_artifacts', "'Ningún artefacto'",
               f'Or(Not(Inventory.HasAnyInventoryArtifact), And({CHOSEN}, Not(Inventory.HasArtifactsOfSlotType( {SELECTED}.GetType ))))'),
    ), edges=True),
    Category('court_artifacts', "'Artefactos de la corte'", (
        Scalar('court_help', "'Artefactos de exposición. Intro: detalles'", 'Inventory.HasAnyCourtArtifact',
               f"Select_CString({C}.HasRoyalCourt, 'Se colocan en la corte real, que todavía no se puede hacer con el teclado', '')"),
        NestedRows('court_rows', SORTED, join([ENTRY, optional(EQUIPPED, "', expuesto'"), STATUS]), None, detail=parts.DETAIL,
                   context=NEW_ARTIFACTS, visible=f'{A}.IsCourtArtifact', lazy=True, numbered=False, action=details()),
        Scalar('no_court_artifacts', "'Ningún artefacto de la corte'", 'Not(Inventory.HasAnyCourtArtifact)'),
    )),
    Category('claims', join(["'Derechos: '", num(size(CLAIMS))]), (
        # Un artefacto reclamado puede no tener dueño (consagrado en un lugar sagrado).
        Rows('claim_rows', CLAIMS, "''", context=('ArtifactClaim.GetArtifact', NEW_ARTIFACTS), lazy=True, variants=(
            Variant(f'{OWNER}.IsValid', join([CLAIM, "', dueño: '", f'{OWNER}.GetUINameNoTooltip']), parts.DETAIL, details()),
            Variant(f'Not({OWNER}.IsValid)', join([CLAIM, "', sin dueño'"]), parts.DETAIL, details()))),
    ), empty="'Sin derechos sobre artefactos.'"),
    Category('more', "'Orden y encargos'", (
        Scalar('sort_order', f"Select_CString({DESCENDING}, 'Orden de los artefactos: descendente. Intro: ascendente', "
                             "'Orden de los artefactos: ascendente. Intro: descendente')",
               action=Act(f'{W}.ToggleArtifactSortOrder',
                          said=f"Select_CString({DESCENDING}, 'Orden ascendente', 'Orden descendente')")),
        Scalar('commission', join(['Decision.GetTitleForPlayer', "Select_CString(Decision.IsPossibleForPlayer, '. Disponible en Decisiones, F9', "
                                   "'. No disponible ahora; está en Decisiones, F9')"]),
               f"And({MINE}, GetDecisionWithKey('commission_artifact_decision').IsShownForPlayer)", 'Decision.GetShortDescForPlayer',
               context="GetDecisionWithKey('commission_artifact_decision')", lazy=True),
    )),
)
# Elegir una casilla lleva a los que caben; quitar el filtro (o equipar, si el juego lo quita), al principio de la lista.
WATCH = chain([(f'{W}.IsSelectedSlot( {slot(key)} )', f"'{key}'") for key in SLOTS], "'all'")
SHEET = Sheet(
    **sheet_options(SPEC), root=W, root_widget='aac_inventory_sheet', identity=f'UIntToString({C}.GetID)',
    categories=CATEGORIES, tabs=(), fixed_count=len(CATEGORIES), notices=NOTICES, section_edges=True, linked=True,
    jumps=((WATCH, f"Select_CString({CHOSEN}, 'slot_filter', 'all_artifacts')", "'artifacts'"),))
VARIABLES = SHEET.variables()
MARKERS = (f'datacontext = "[{C}.GetInventory]"', f'onclick = "[{W}.Close]"', f'datamodel = "[{SORTED}]"',
           f'onclick = "[{W}.OnClickSlot( {S}.Self )]"', f'onclick = "[{W}.ToggleSelectedSlot( {S}.Self )]"',
           f'onclick = "[{W}.Unequip( {S}.GetArtifact )]"', f'onclick = "[{W}.OnClickArtifact( {A}.Self )]"',
           f'onclick = "[{W}.ToggleArtifactSortOrder]"', 'datamodel = "[ArtifactClaimsList.GetClaims]"',
           f"onclick = \"[ToggleGameViewData( 'artifact_details', {A}.GetID )]\"",
           *(f'datacontext = "[{slot(key)}]"' for key in SLOTS))


def adapt_window(source: str, session: str) -> str:
    return main_tab_sheet.adapt_dialog(source, SHEET, ROOT, MARKERS, session)


def build(game: Path, hud: str, session: str, bindings: dict[str, str]) -> tuple[str, dict[str, str]]:
    return main_tab_sheet.build(SHEET, SOURCE, adapt_window, game, hud, session, bindings)


def contract() -> dict[str, object]:
    return main_tab_sheet.contract(SPEC, SHEET, tab_source=None, shortcuts={
        'open': 'Intro (casilla: ver los que caben; artefacto o derecho: su detalle)',
        'confirm': 'Ctrl+Intro (equipar o quitar)', 'close': 'Escape (nativo)'})
