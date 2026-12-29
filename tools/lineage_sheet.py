"""Linaje (lineage_window, window_lineage.gui) con el motor de hojas (0.21.0, AACLI1).

El botón «Mostrar linaje» de la interfaz, sin tecla propia: se abre desde F1 con tu personaje. Los personajes que has jugado,
del más antiguo al más reciente como en pantalla, y al final el actual. Comparte contexto (SuccessionEventWindow) y los mismos
elementos de lista con la ventana de sucesión: sus filas y sus tooltips se reutilizan de succession_sheet. Sus retratos no
abren la ficha (el juego les quita el botón), así que tampoco lo hace la hoja.
Sin lectura: el recuadro de la dinastía, que el juego solo enseña sin personaje con el que seguir.
Apertura por latido: la raíz no tiene _show ni _hide propios (los hereda de una plantilla).
"""
from __future__ import annotations

from pathlib import Path

import campaign_sheets
import main_tab_sheet
import succession_sheet
from gui_expr import has_items
from sheet_engine import Category, Rows, Scalar, Sheet, Variant, sheet_options
from shortcut_diagnostics import join

SPEC = campaign_sheets.spec('lineage')
SOURCE = 'game/gui/window_lineage.gui'
ROOT = 'lineage_window'
NOTICES = ('', 'open', 'category', 'native', 'nativekey')
W = succession_sheet.W
HEIR = succession_sheet.HEIR
LEGACY = f'{W}.GetLegacy'
CURRENT = f'{W}.GetPlayerHeirLegacy'
STYLED = 'LegacyItem.GetLifestyle.IsValid'
YOU = join([succession_sheet.person('LegacyItem.GetCharacter'), "'. Eres tú'"])      # LEGACY_LINEAGE_YOU


def current(key: str, lifestyle: bool) -> Scalar:
    """El personaje actual; con y sin estilo de vida, porque el nombre de uno que falta no se puede leer."""
    condition = f'{CURRENT}.GetLifestyle.IsValid'
    return Scalar(key, YOU, f"And({HEIR}.IsValid, {condition if lifestyle else f'Not({condition})'})",
                  succession_sheet.legacy_detail(lifestyle, reign=False), lazy=True, context=CURRENT)


CATEGORIES = (Category('lineage', join(["'Linaje de '", succession_sheet.name(HEIR)]), (
    Scalar('no_legacy', "'Aún no has jugado con otros personajes'", f'Not({has_items(LEGACY)})'),
    Rows('legacy', LEGACY, "''", lazy=True, variants=(
        Variant(STYLED, succession_sheet.ANCESTOR, succession_sheet.legacy_detail(True)),
        Variant(f'Not({STYLED})', succession_sheet.ANCESTOR, succession_sheet.legacy_detail(False)))),
    current('current', True),
    current('current_plain', False),
)),)
SHEET = Sheet(
    **sheet_options(SPEC), root=W, root_widget='aac_lineage_sheet', identity="'lineage'",
    categories=CATEGORIES, tabs=(), fixed_count=1, notices=NOTICES, section_edges=True)
VARIABLES = SHEET.variables() + (main_tab_sheet.seen(SHEET),)
MARKERS = (f'onclick = "[{W}.Close]"', f'datamodel = "[{LEGACY}]"', f'visible = "[{HEIR}.IsValid]"',
           f'datacontext = "[{CURRENT}]"', 'text = "SUCCESSION_EVENT_WINDOW_HEADING_LINEAGE"')


def adapt_window(source: str, session: str) -> str:
    return main_tab_sheet.adapt_beating(source, SHEET, ROOT, MARKERS, session, states=False)


def build(game: Path, hud: str, session: str, bindings: dict[str, str]) -> tuple[str, dict[str, str]]:
    return main_tab_sheet.build(SHEET, SOURCE, adapt_window, game, hud, session, bindings, beating=True, fresh=True)


def contract() -> dict[str, object]:
    return main_tab_sheet.contract(SPEC, SHEET, tab_source=None, shortcuts={
        'open': 'Intro en F1 sobre «Linaje» (solo tu personaje)', 'close': 'Escape (nativo)'})
