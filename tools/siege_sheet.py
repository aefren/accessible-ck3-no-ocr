"""Ventana de un asedio (siege_window, window_siege.gui) con el motor de hojas (0.16.0, AACSI1).

Hermana de la ventana de una incursión (raid_sheet, 1.13.2): sale al seleccionar un asedio en el mapa, un ejército que asedia
o un aviso. Orden: el asedio y el tiempo que falta (o por qué está parado), el progreso, el asalto en curso, sitiador, defensor,
soldados y guarnición, progreso diario, armas de asedio, evento siguiente y el último, hambre, enfermedad y murallas, nivel de
fuerte, botín, terreno, y las acciones de la ventana.

Asaltar o detener el asalto cuesta soldados cada día: va con Ctrl+Intro. Su tecla nativa (F) y la de abrir la posesión (H)
siguen siendo del juego y se anuncian (NativeKey).

Apertura: ningún .gui consulta su vista (main_tab_sheet.lifecycle). La raíz tiene dos _show: la marca de la hoja va en el que
fija siege_view_open, y en el _hide que la borra. El generador de eventos también adapta este archivo (event_contract.json).
Localize no recibe el contexto de la ventana: los textos con datos se arman con sus funciones.
"""
from __future__ import annotations

from pathlib import Path

import campaign_sheets
from breakdown_parts import Breakdowns
import main_tab_sheet
from gui_expr import num, truncated_decimal, whole
from sheet_engine import Act, Category, NativeKey, Scalar, Sheet, sheet_options
from shortcut_diagnostics import join, set_value

SPEC = campaign_sheets.spec('siege')
SOURCE = 'game/gui/window_siege.gui'
ROOT = 'siege_window'
NOTICES = ('', 'open', 'category', 'native', 'nativekey')
W, S, P = 'SiegeWindow', 'Siege', 'Province'
BESIEGER, DEFENDER = f'{S}.GetSiegingRealmCharacter', f'{P}.GetController'
YOU = "Select_CString(Character.IsLocalPlayer, ' (tú)', '')"
BD = Breakdowns('aac_si_ex_', ('loot',))
ATTACKING, ASSAULTING = f'{S}.IsPlayerInAttackerSide', f'{S}.IsAssaultInProgress'
CAN_ASSAULT = f'And({ATTACKING}, {S}.ShowAssaultButton)'
ASSAULT_LABEL = f"Select_CString({ASSAULTING}, Localize('SW_STOP_ASSAULT'), Localize('SW_START_ASSAULT'))"
MACHINES = f'DataModelHasItems({W}.GetSiegeMachinesRegiments)'
LAST = f"{W}.HasActionHistory('0')"


def side(label: str) -> str:
    """«Sitiador: Reino de Dublín, Ivar (tú)», en el contexto Character del bando."""
    return join([f"'{label}: '", 'Character.GetPrimaryTitle.GetNameNoTooltip', "', '", 'Character.GetNameNoTooltip', YOU])


def state(key: str, label: str, getter: str) -> Scalar:
    """Hambre, enfermedad y murallas: la ventana solo tiene un dibujo por estado; su tooltip lo explica entero."""
    return Scalar(key, join([f"'{label}: '", f'{W}.{getter}']))


CATEGORIES = (
    Category('siege', f'{S}.GetName', (
        Scalar('title', join([f'{S}.GetName', f"Select_CString({S}.IsBlocked, Concatenate('. Detenido: ', {S}.GetBlockedReasonShort), "
                              f"Concatenate('. Tiempo restante: ', {W}.GetTimeLeftShort))"]),
               detail=f"Select_CString({S}.IsBlocked, {S}.GetBlockedReason, {W}.GetTimeLeft)"),
        Scalar('progress', join(["'Progreso: '", f'{W}.GetSiegeProgressTooltip'])),
        Scalar('assaulting', join([f"Select_CString({ATTACKING}, Localize('SW_ASSAULTING_TEXT_ATTACKER'), Localize('SW_ASSAULTING_TEXT_DEFENDER'))",
                                   "' Bajas cada día: '", num(f'{S}.CalculateAssaultCasualties'), "'. Progreso añadido: '",
                                   truncated_decimal(f'{S}.CalculateAssaultProgress')]), ASSAULTING, lazy=True),
        Scalar('besieger', side('Sitiador'), f'{S}.HasSiegingRealm', person=BESIEGER, lazy=True, context=BESIEGER),
        Scalar('defender', side('Defensor'), f'{DEFENDER}.IsValid', person=DEFENDER, lazy=True, context=DEFENDER),
        Scalar('men', join(["'Soldados sitiadores: '", num(f'{S}.GetAttackerMen'), "'. Guarnición: '", num(f'{S}.GetDefenderMen')]),
               detail=f'{W}.GetNumberOfTroopsTooltip'),
        Scalar('daily', join(["'Progreso diario: '", truncated_decimal(f'{W}.GetDailyProgress')]), detail=f'{W}.GetDailyProgressTooltip'),
        Scalar('machines', join(["Localize('SW_SIEGE_WEAPON')", "': '", num(f'{W}.GetSiegeMachinesCount')]), MACHINES,
               f'{W}.GetSiegeWeaponDescription', lazy=True),
        Scalar('no_machines', "'Sin armas de asedio'", f'Not({MACHINES})'),
        Scalar('phase', join(["'Próximo evento de asedio: '", f'{W}.GetSiegePhaseLength']), detail=f'{W}.GetSiegePhaseTooltip'),
        Scalar('last', join(["'Último evento: '", f"{W}.GetActionHistoryTooltip('0')"]), LAST, lazy=True),
        state('starvation', 'Suministros', 'GetStarvationStateTooltip'),
        state('disease', 'Enfermedad', 'GetDiseaseStateTooltip'),
        state('breach', 'Murallas', 'GetBreachStateTooltip'),
        Scalar('fort', join(["'Nivel de fuerte: '", num(f'{P}.GetFortLevel')]), detail=f'{P}.GetFortLevelTooltip'),
        Scalar('fort_impact', f'{W}.GetFortLevelImpactTooltip', f'{S}.FortLevelHasImpact', lazy=True),
        Scalar('loot', join(["'Botín: '", whole(f'{P}.GetLoot'), BD.hint('loot')]), action=BD.act('loot')),
        BD.rows('loot', f'{P}.GetLootBreakdownTooltip'),
        Scalar('terrain', join(["'Terreno: '", f'{P}.GetTerrain.GetNameNoTooltip']), detail=f'{P}.GetTerrain.GetEffects'),
        Scalar('winter', join(["'Invierno: '", f'{P}.GetWinterSeverityName']),
               f"Or({P}.HasWinterLevel( '(int32)1' ), Or({P}.HasWinterLevel( '(int32)2' ), {P}.HasWinterLevel( '(int32)3' )))",
               f'{P}.GetWinterEffectsDesc'),
        Scalar('assault', join([ASSAULT_LABEL, f"Select_CString({S}.EnableAssaultButton, ': Ctrl+Intro', '. No disponible, Mayús+V lee el motivo')"]),
               CAN_ASSAULT, f'{S}.GetAssaultButtonTooltip',
               ctrl=(Act(f'{W}.StartStopAssault', enabled=f'{S}.EnableAssaultButton', reason=f'{S}.GetAssaultButtonTooltip',
                         said=f"Select_CString({ASSAULTING}, 'Deteniendo el asalto', 'Asaltando')"),)),
        Scalar('army', "'Tus ejércitos sitiadores. Intro: seleccionarlos'", f'{W}.HasPlayerOwnedArmies',
               action=Act(f'{W}.OpenArmyWindow', reread=False)),
        Scalar('holding', "'Posesión asediada. Intro: abrirla'", action=Act(f'{W}.OpenHoldingView', reread=False)),
        Scalar('goto', "'Ir allí'", action=Act(f'DefaultOnCoatOfArmsRightClick( {P}.GetCounty.GetTitle.GetID)',
                                               said="'Mapa en el asedio'", reread=False)),
        Scalar('close', "'Cerrar: Escape'", action=Act(f'{W}.Close', reread=False)),
    )),
)
NATIVE_KEYS = (
    NativeKey('assault', 'siege_assault', f'[{W}.StartStopAssault]', ASSAULT_LABEL),
    NativeKey('holding', 'county_go_to_siege', f'[{W}.OpenHoldingView]', "'Abrir la posesión asediada'"),
)


class SiegeSheet(Sheet):
    def variables(self) -> tuple[str, ...]:
        return super().variables() + BD.variables


SHEET = SiegeSheet(
    **sheet_options(SPEC), root=W, root_widget='aac_siege_sheet', identity=f'UIntToString({S}.GetID)',
    categories=CATEGORIES, tabs=(), fixed_count=1, notices=NOTICES, native_keys=NATIVE_KEYS, linked=True)
VARIABLES = SHEET.variables()
MARKERS = (f'datacontext = "[{W}.GetSiege]"', 'datacontext = "[Siege.GetProvince]"', f'onclick = "[{W}.StartStopAssault]"',
           f'onclick = "[{W}.OpenHoldingView]"', f'onclick = "[{W}.OpenArmyWindow]"', f'onclick = "[{W}.Close]"')
FLAG = 'siege_view_open'


def states(source: str) -> list[tuple[int, int, str]]:
    """La marca de la hoja en el _show y el _hide que fijan y borran siege_view_open (hay otro _show, de animaciones)."""
    edits = []
    for child in main_tab_sheet.root_block(source, ROOT).children:
        if child.kind == 'state' and FLAG in source[child.opening:child.closing]:
            value = {'_show': "'yes'", '_hide': "''"}[child.get('name')]
            edits.append((child.closing, child.closing, '\n' + set_value(SHEET.v('open'), value, 'on_start')))
    if len(edits) != 2:
        raise ValueError(f'Ciclo de vida de {ROOT} no reconocido.')
    return edits


def adapt_window(source: str, session: str) -> str:
    return main_tab_sheet.adapt_root(source, SHEET, ROOT, MARKERS, session, states(source))


def build(game: Path, hud: str, session: str, bindings: dict[str, str]) -> tuple[str, dict[str, str]]:
    return main_tab_sheet.build(SHEET, SOURCE, adapt_window, game, hud, session, bindings)


def contract() -> dict[str, object]:
    return main_tab_sheet.contract(SPEC, SHEET, tab_source=None, shortcuts={
        'open': 'Intro (posesión, tus ejércitos, Ir allí, Cerrar; sitiador y defensor: su ficha)',
        'confirm': 'Ctrl+Intro (asaltar o detener el asalto)', 'close': 'Escape (nativo) o Intro sobre «Cerrar»'})
