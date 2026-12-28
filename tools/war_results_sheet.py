"""Resultado de una guerra (war_results) con el motor de hojas (0.16.0, AACWR1).

El juego la abre él solo al terminar una guerra en la que participas. Orden de la ventana: el resultado y el nombre de la
guerra, las fechas, el rival, el mensaje, el resumen, las bajas de los dos lados, lo que se gana y se pierde, el beneficiario
de una gran guerra santa y tu parte. Una guerra invalidada no tiene mensaje ni condiciones de paz: solo dice que no hubo
ganador, como la ventana.

El botón «Así sea» (Dismiss) hereda Intro y se cede: Ctrl+Intro da el resultado por visto. La ventana tiene además un botón
de minimizar (Close) que no se ofrece: ningún .gui la vuelve a abrir. Por lo mismo, el rival se lee pero Intro no abre su ficha.
Los objetos que pueden faltar (rival, beneficiario) se leen con `lazy`.
"""
from __future__ import annotations

from pathlib import Path

import campaign_sheets
import main_tab_sheet
from gui_expr import num
from sheet_engine import Act, Category, Scalar, Sheet, sheet_options
from shortcut_diagnostics import join

SPEC = campaign_sheets.spec('war_results')
SOURCE = 'game/gui/window_war_results.gui'
ROOT = 'war_results'
NOTICES = ('', 'open', 'category', 'native', 'nativekey')
W = 'WarResultsWindow'
OPPONENT, BENEFICIARY = f'{W}.GetOpponent', f'{W}.GetBeneficiary'
VALID = f'Not({W}.IsInvalidated)'
SECONDARY, HOLY = f'{W}.IsSecondaryParticipant', f'{W}.HasGWHShare'
END = f'{W}.GetEndDate.GetStringShort'
DISMISS = Act(f'{W}.Dismiss', said="'Resultado de la guerra cerrado'")


def losses(key: str, side: str, label: str) -> Scalar:
    s = f'{W}.Get{side}'
    return Scalar(key, join([f"'{label}: '", num(f'{s}.GetBattleLosses'), "' en batalla, '", num(f'{s}.GetAttritionLosses'),
                             "' por desgaste, '", num(f'{s}.GetCharactersLost'), "' personajes'"]),
                  detail=join([f'{s}.GetParticipantLossesTooltip', "'. '", f'{s}.GetCharacterLossesTooltip']))


CATEGORIES = (
    Category('war_results', "'Resultado de la guerra'", (
        Scalar('outcome', join([f'{W}.GetOutcome', "'. '", f'{W}.GetWarName'])),
        Scalar('dates', join(["'Del '", f'{W}.GetStartDate.GetStringShort', "' al '", END])),
        Scalar('opponent', join([f"Select_CString({W}.IsPlayerAttacker, 'Defensor: ', 'Atacante: ')", 'Character.GetUINameNoTooltip']),
               f'{OPPONENT}.IsValid', 'Character.GetRelationToStringExtended(GetPlayer)', context=OPPONENT, lazy=True),
        Scalar('message', f'{W}.GetMessage', VALID, lazy=True),
        Scalar('summary', f'{W}.GetSimpleDescription', f'Not(StringIsEmpty({W}.GetSimpleDescription))'),
        losses('own_losses', 'PlayerSide', 'Bajas de tu bando'),
        losses('enemy_losses', 'OpponentSide', 'Bajas del bando rival'),
        Scalar('peace', f'{W}.GetPeaceDescription', VALID, lazy=True),
        Scalar('beneficiary', join(["'Tu beneficiario: '", 'Character.GetUINameNoTooltip', "'. '", f'{W}.GetGHWRank']),
               f'And({VALID}, {W}.HasBeneficiary)', context=BENEFICIARY, lazy=True),
        Scalar('contribution', join(["'Tu contribución a la guerra: '", f'{W}.GetContributionScore', "'. '", f'{W}.GetContributionShare']),
               f'And({VALID}, And(Not({HOLY}), And({SECONDARY}, {W}.IsContributionShareSetup)))', lazy=True),
        Scalar('share', join(["'Tu parte del cofre de guerra: '", f'{W}.GetGHWScore', "'. '", f'{W}.GetGHWShare']),
               f'And({VALID}, And({HOLY}, {SECONDARY}))', lazy=True),
        Scalar('invalidated', "Localize('WAR_RESULTS_INVALIDATED_DESC')", f'{W}.IsInvalidated'),
        Scalar('dismiss', join(["Localize('WAR_RESULTS_DISMISS')", "': Ctrl+Intro'"])),
    )),
)
SHEET = Sheet(
    **sheet_options(SPEC), root=W, root_widget='aac_war_results_sheet', identity=join([f'{W}.GetWarName', "'/'", END]),
    categories=CATEGORIES, tabs=(), fixed_count=1, notices=NOTICES, confirm=(DISMISS,), ceded=(f'[{W}.Dismiss]',), linked=True)
VARIABLES = SHEET.variables() + (main_tab_sheet.seen(SHEET),)
MARKERS = (f'text = "[{W}.GetOutcome]"', f'text = "[{W}.GetWarName]"', f'text = "[{W}.GetPeaceDescription]"',
           f'onclick = "[{W}.Dismiss]"', f'visible = "[{W}.HasBeneficiary]"', f'datacontext = "[{W}.GetPlayerSide]"')


def adapt_window(source: str, session: str) -> str:
    return main_tab_sheet.adapt_beating(source, SHEET, ROOT, MARKERS, session)


def build(game: Path, hud: str, session: str, bindings: dict[str, str]) -> tuple[str, dict[str, str]]:
    return main_tab_sheet.build(SHEET, SOURCE, adapt_window, game, hud, session, bindings, beating=True, fresh=True)


def contract() -> dict[str, object]:
    return main_tab_sheet.contract(SPEC, SHEET, tab_source=None, shortcuts={
        'confirm': 'Ctrl+Intro (dar el resultado por visto; el botón nativo cede Intro)'})
