"""Jurisdicciones tributarias (window_manage_tax_slots) con el motor de hojas (0.16.0, AACTX1).

Los recaudadores de los gobiernos de clan. Se abre con Intro sobre «Jurisdicciones tributarias» en el Resumen de Mi señorío
(F2): la pestaña del HUD no tiene tecla propia. Resumen: cuántas jurisdicciones tienen recaudador, los avisos, el total de oro
y de levas (Intro despliega cada desglose), la asignación automática y la decisión de buscar recaudadores.

Jurisdicciones: una fila por jurisdicción con su decreto, sus contribuyentes y lo que da; al bajar, sus acciones (recaudador,
nombrar o sustituir, despedir con Ctrl+Intro, decreto fiscal, contribuyentes) y lo que aporta cada contribuyente. Sin
recaudador no hay Character: su fila es `lazy`. Las ventanas que abren las lee tax_slot_sheet.
"""
from __future__ import annotations

from pathlib import Path

import campaign_sheets
from breakdown_parts import TEXT as BREAKDOWN_TEXT, Breakdowns
import main_tab_sheet
from gui_expr import num
from sheet_engine import Act, Category, NestedRows, RowAction, Scalar, Sheet, sheet_options
from shortcut_diagnostics import join

SPEC = campaign_sheets.spec('tax')
SOURCE = 'game/gui/window_manage_tax_slots.gui'
ROOT = 'window_manage_tax_slots'
NOTICES = ('', 'open', 'category', 'native', 'nativekey')
W, I, T = 'ManageTaxSlotsWindow', 'TaxSlotItem', 'TaxSlot'
LIEGE = f'{W}.GetLiege'
COLLECTOR, HAS = f'{I}.GetTaxCollector', f'{I}.HasTaxCollector'
ZERO = "'(int32)0'"
UNTAXED, UNASSIGNED = f'{LIEGE}.GetUntaxedJurisdictionCount', f'{LIEGE}.GetUnassignedVassalsCount'
BD = Breakdowns('aac_tx_ex_', ('slots', 'gold', 'levies'))
SLOTS, GOLD, LEVIES = f'{W}.GetTotalTaxSlotsBreakdown', f'{W}.GetTotalTaxBreakdown', f'{W}.GetTotalLevyBreakdown'
DECISION = "GetDecisionWithKey('unity_search_for_administrators_decision')"


def view(name: str) -> Act:
    return Act(f"ToggleGameViewData( '{name}', {I}.GetTaxSlot.GetID )", reread=False)


def aptitude(who: str) -> str:
    return f'{T}.GetTaxSlotType.GetTaxCollectorAptitudeTextFor({who}.Self)'


COLLECTOR_NAME = f'{COLLECTOR}.GetUINameNoTooltip'
ACTIONS = (
    RowAction('collector', join(["'Recaudador: '", COLLECTOR_NAME, "', aptitud '", aptitude(COLLECTOR)]), person=COLLECTOR, visible=HAS,
              detail=f'{COLLECTOR}.GetRelationToStringExtended(GetPlayer)', lazy=True),
    RowAction('appoint', f"Select_CString({HAS}, 'Sustituir al recaudador', 'Nombrar recaudador')", intro=view('tax_slot_appoint_tax_collector')),
    RowAction('fire', "'Despedir al recaudador. Ctrl+Intro'", visible=HAS, detail=f'{T}.GetOnFireTaxCollectorDesc',
              ctrl=(Act(f'{W}.RemoveTaxCollector( {I}.AccessSelf )', enabled=HAS, said="'Despidiendo al recaudador'", reread=False),)),
    RowAction('decree', join(["'Decreto fiscal: '", f'{T}.GetObligation.GetNameNoTooltip', "'. Intro: cambiar'",
                              f"Select_CString({T}.CheckObligationCooldown, '', '. Todavía no se puede cambiar')"]),
              intro=view('tax_slot_obligations'),
              detail=join([f'{T}.GetObligation.GetFlavorDesc', "'. '", f'{T}.GetObligation.GetEffectText',
                           f"Select_CString({T}.CheckObligationCooldown, '', Concatenate('. ', {T}.GetObligationCooldownDesc))"])),
    RowAction('taxpayers', join(["'Contribuyentes: '", num(f'{T}.GetTaxedVassalsAmount'), "' de '", num(f'{T}.GetVassalLimit'),
                                 "'. Intro: gestionarlos'"]), intro=view('tax_slot_vassals'), detail=f'{T}.GetVassalLimitDesc'),
)
SLOT_ROWS = NestedRows(
    'slots', f'{W}.GetTaxSlotItems',
    join([f'{T}.GetName', f"Select_CString({HAS}, '', ', sin recaudador')", "'. '", f'{T}.GetObligation.GetNameNoTooltip',
          "'. Contribuyentes: '", num(f'{T}.GetTaxedVassalsAmount'), "' de '", num(f'{T}.GetVassalLimit'),
          "'. Oro: '", f'{I}.GetTaxBreakdown.GetValue', "', levas: '", f'{I}.GetLevyBreakdown.GetValue']),
    f'{I}.GetTaxBreakdown.GetSubValues', join(["'Aporta oro: '", BREAKDOWN_TEXT]), context=f'{I}.GetTaxSlot', actions=ACTIONS,
    detail=f'{T}.GetObligation.GetEffectText', numbered=False)


def total(key: str, label: str, source: str) -> tuple:
    return (Scalar(key, join([f"'{label}: '", f'{source}.GetValue', BD.hint(key)]), action=BD.act(key)), BD.rows(key, source))


CATEGORIES = (
    Category('tax_summary', "'Jurisdicciones tributarias'", (
        Scalar('assigned', join(["'Recaudadores: '", num(f'{LIEGE}.GetTaxedTaxSlotsCount'), "' de '", f'{SLOTS}.GetValue', BD.hint('slots')]),
               action=BD.act('slots')),
        BD.rows('slots', SLOTS),
        Scalar('untaxed', join(["'Jurisdicciones sin recaudador: '", num(UNTAXED)]), f'GreaterThan_int32( {UNTAXED}, {ZERO} )'),
        Scalar('unassigned', join(["'Vasallos sin jurisdicción: '", num(UNASSIGNED)]), f'GreaterThan_int32( {UNASSIGNED}, {ZERO} )'),
        *total('gold', 'Oro de todas las jurisdicciones', GOLD),
        *total('levies', 'Levas de todas las jurisdicciones', LEVIES),
        Scalar('auto', f"Select_CString({W}.ShouldAutoAssign, 'Asignación automática de vasallos: activada', "
                       "'Asignación automática de vasallos: desactivada')",
               action=Act(f'{W}.ToggleAutoAssign', said=f"Select_CString({W}.ShouldAutoAssign, 'Desactivada', 'Activada')")),
        Scalar('search', join(["'Decisión: '", 'Decision.GetName', "'. Intro: abrirla'"]), f'{DECISION}.IsShownForPlayer', context=DECISION, lazy=True,
               action=Act("OpenGameViewData( 'decision_detail', Decision.Self )", reread=False)),
    )),
    Category('tax_slots', "'Lista de jurisdicciones'", (SLOT_ROWS,), empty="'Sin jurisdicciones.'"),
)


class TaxSheet(Sheet):
    def variables(self) -> tuple[str, ...]:
        return super().variables() + BD.variables


SHEET = TaxSheet(
    **sheet_options(SPEC), root=W, root_widget='aac_tax_sheet', identity='UIntToString(GetPlayer.GetID)',
    categories=CATEGORIES, tabs=(), fixed_count=2, notices=NOTICES, linked=True)
VARIABLES = SHEET.variables()
MARKERS = (f'datamodel = "[{W}.GetTaxSlotItems]"', f'onclick = "[{W}.ToggleAutoAssign]"', f'checked = "[{W}.ShouldAutoAssign]"',
           f'onclick = "[{W}.RemoveTaxCollector( {I}.AccessSelf )]"', f'datacontext = "[{DECISION}]"',
           *(f"ToggleGameViewData( '{v}', {I}.GetTaxSlot.GetID )" for v in ('tax_slot_appoint_tax_collector', 'tax_slot_obligations',
                                                                           'tax_slot_vassals')))


def adapt_window(source: str, session: str) -> str:
    return main_tab_sheet.adapt_root(source, SHEET, ROOT, MARKERS, session)


def build(game: Path, hud: str, session: str, bindings: dict[str, str]) -> tuple[str, dict[str, str]]:
    return main_tab_sheet.build(SHEET, SOURCE, adapt_window, game, hud, session, bindings)


def contract() -> dict[str, object]:
    return main_tab_sheet.contract(SPEC, SHEET, tab_source=None, shortcuts={
        'open': 'Intro sobre «Jurisdicciones tributarias» en el Resumen de Mi señorío (F2)',
        'confirm': 'Ctrl+Intro (despedir al recaudador; el juego pide confirmación)', 'close': 'Escape (nativo)'})
