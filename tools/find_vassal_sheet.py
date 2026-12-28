"""Buscar un vasallo para un título («Conceder a…», find_vassal_list_window) con el motor de hojas (0.16.0, AACFV1).

Se abre desde la hoja del título y desde la vista de condado (ToggleFindVassalListWindow). Intro sobre un personaje es el clic
nativo de su fila: abre la interacción de conceder el título, que lee la hoja de interacciones y donde se confirma.

Con una baronía o un condado la ventana ofrece además crear un noble y concederle el título en el acto: de tu cultura o, si
la del lugar es otra, de la cultura local. Es inmediato, así que va con Ctrl+Intro; las teclas nativas de esos dos botones
(G y H) se ceden, porque concederían el título sin que se oyera nada. La cultura del lugar solo se lee con un título que
tiene provincia (`lazy`). Sin lectura: el mérito de cada candidato (gobierno administrativo).
Apertura por latido: la raíz no tiene _show ni _hide propios.
"""
from __future__ import annotations

from pathlib import Path

import campaign_sheets
import character_list
import character_list_controls as controls
import main_tab_sheet
from sheet_engine import Act, Category, Scalar, Sheet, sheet_options
from shortcut_diagnostics import join

SPEC = campaign_sheets.spec('find_vassal')
SOURCE = 'game/gui/window_find_vassal.gui'
ROOT = 'find_vassal_list_window'
NOTICES = ('', 'open', 'category', 'native', 'nativekey')
W = 'FindVassalListWindow'
T = f'{W}.GetTitle'
LIST = f'{W}.GetFindVassalList'
NOBLE = f'Or({T}.IsBarony, {T}.IsCounty)'
SAME, LOCAL = f'{T}.CreateHolderForTitle', f'{T}.CreateLocalHolderForTitle'
FILTER_KEYS = ('relation_filter', 'gender_filter', 'adult_filter', 'age_filter', 'dynasty_filter', 'ruler_filter', 'religion_filter',
               'culture_filter', 'hook_filter', 'claim_filter')
CANDIDATES = character_list.candidates(
    'candidates', f'{LIST}.GetList', action=Act("CharacterListItem.OnClick('character')", reread=False),
    available=f'Not({LIST}.IsBuildingList)')
PLACE = f'{T}.GetProvince.GetCulture'
CATEGORIES = (
    Category('find_vassal', "Localize('FIND_VASSAL_HEADER')", (
        Scalar('title', join(["'Conceder '", f'{T}.GetNameNoTooltip', "' a un personaje. Intro: abrir la concesión'"])),
        CANDIDATES,
        Scalar('no_match', "Localize('CHARACTER_FINDER_NO_MATCH')", f'And(Not({LIST}.IsBuildingList), Not({LIST}.HasItems))'),
        Scalar('noble_same', join(["'Crear un noble de tu cultura, '", 'GetPlayer.GetCulture.GetNameNoTooltip',
                                   "', y concederle el título. Ctrl+Intro: hacerlo ahora'"]),
               NOBLE, f'{W}.GetGrantVassalToSameCultureTooltip', lazy=True,
               ctrl=(Act(SAME, then=(f'{W}.Close',), said="'Concedido a un noble de tu cultura'"),)),
        Scalar('noble_local', join([f'Select_CString(ObjectsEqual( {PLACE}, GetPlayer.GetCulture ), '
                                    "'La cultura local es la tuya', 'Crear un noble de la cultura local, ')",
                                    f"Select_CString(ObjectsEqual( {PLACE}, GetPlayer.GetCulture ), '', Concatenate("
                                    f"{PLACE}.GetNameNoTooltip, ', y concederle el título. Ctrl+Intro: hacerlo ahora'))"]),
               NOBLE, f'{T}.GetAutoGrantTitleToLocalRulerDesc', lazy=True,
               ctrl=(Act(LOCAL, enabled=f'Not(ObjectsEqual( {PLACE}, GetPlayer.GetCulture ))',
                         reason="'La cultura local es la tuya: usa la opción anterior'", then=(f'{W}.Close',),
                         said="'Concedido a un noble de la cultura local'"),)),
    )),
    Category('filters', "'Ordenar y filtrar'",
             (*controls.sorting(LIST), *controls.filters(LIST, FILTER_KEYS, SPEC.prefix), controls.reset_filters(LIST)),
             edges=True, reset=controls.reset_key(LIST)),
)
SHEET = Sheet(
    **sheet_options(SPEC), root=W, root_widget='aac_find_vassal_sheet', identity=f'{T}.GetKey',
    categories=CATEGORIES, tabs=(), fixed_count=2, notices=NOTICES, ceded=(f'[{SAME}]', f'[{LOCAL}]'), linked=True)
VARIABLES = SHEET.variables() + (main_tab_sheet.seen(SHEET), controls.open_variable(SPEC.prefix))
MARKERS = (f'datacontext = "[{LIST}]"', f'onclick = "[{SAME}]"', f'onclick = "[{LOCAL}]"', f'onclick = "[{W}.Close]"',
           f'tooltip = "[{W}.GetGrantVassalToSameCultureTooltip]"', f'tooltip = "[{T}.GetAutoGrantTitleToLocalRulerDesc]"',
           *(f"GetFilter('{key}')" for key in FILTER_KEYS))


def adapt_window(source: str, session: str) -> str:
    return main_tab_sheet.adapt_beating(source, SHEET, ROOT, MARKERS, session, states=False)


def build(game: Path, hud: str, session: str, bindings: dict[str, str]) -> tuple[str, dict[str, str]]:
    return main_tab_sheet.build(SHEET, SOURCE, adapt_window, game, hud, session, bindings, beating=True, fresh=True)


def contract() -> dict[str, object]:
    return main_tab_sheet.contract(SPEC, SHEET, tab_source=None, shortcuts={
        'open': 'Intro (abrir la concesión al personaje)', 'confirm': 'Ctrl+Intro (crear un noble y concederle el título)',
        'ceded': 'G y H (nativas) cedidas: conceden el título sin confirmación', 'close': 'Escape (nativo)'})
