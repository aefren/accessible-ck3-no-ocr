"""Ventana de una incursión (raid_window, window_raid.gui) con el motor de hojas (1.13.2, AACRD1).

Pedido del jugador (16 de diciembre de 2026, sesión 3fe113f7, con la captura de «Raid of Ulster»): Intro sobre la alerta
«Being Raided» de Pistas abrió esta ventana sin que el mod dijera nada («También hay que accesibilizar su vista»). La
misma ventana sale al seleccionar un ejército que saquea, propio o ajeno.

Apertura: el juego no consulta su vista en ningún IsGameViewOpen y una consulta inventada coincidió con un fallo de CK3
(run 40fddfa9; main_tab_sheet.lifecycle). Su _show y su _hide nativos fijan y borran hide_bottom_left_HUD, que comparte
con la ventana del ejército: la hoja añade a los mismos estados su propia marca, `aac_rd_open`.

Las raíces de datos (RaidWindow.GetRaid, Raid.GetArmy, Raid.GetProvince) son las de la ventana. Localize no recibe ese
contexto (0.6.22): los textos de RW_TIME_LEFT, RAID_PROGRESS_TOOLTIP, RAID_TROOPS_TOOLTIP y PROVINCE_LOOT_VALUE se arman
con sus funciones. El incursor (Army.GetOwner) y el defensor (el titular de la baronía, Province.GetTitle.GetHolder) se
leen con «lazy» y su IsValid: And y Select_CString no cortocircuitan.

Orden de la captura: cabecera con el tiempo restante (o el aviso de combate), progreso, incursor, defensor, soldados y
guarnición, posesión (Intro: seleccionarla, el botón nativo), botín (Intro despliega su desglose, el tooltip nativo
GetLootBreakdownTooltip, como los desgloses de la vista de condado), nivel de fuerte, terreno (Mayús+V: sus efectos,
HOLDING_TERRAIN_TOOLTIP), ejército propio (Intro: seleccionar tus ejércitos, solo si la incursión es tuya), Ir allí y
Cerrar.
"""
from __future__ import annotations

from pathlib import Path

import campaign_sheets
from breakdown_parts import Breakdowns
import main_tab_sheet
from gui_expr import num, truncated_decimal, whole
from sheet_engine import Act, Category, Scalar, Sheet, sheet_options
from shortcut_diagnostics import join

SPEC = campaign_sheets.spec('raid')
SOURCE = 'game/gui/window_raid.gui'
ROOT = 'raid_window'
NOTICES = ('', 'open', 'category', 'native', 'nativekey')
W = 'RaidWindow'
OWNER = 'Army.GetOwner'
DEFENDER = 'Province.GetTitle.GetHolder'
YOU = "Select_CString(Character.IsLocalPlayer, ' (tú)', '')"
NAME = 'Raid.GetName'
# Primera prueba (sesión 0ad8b051): Mayús+V sobre el botín decía «No additional information».
BD = Breakdowns('aac_rd_ex_', ('loot',))


def side(label: str) -> str:
    """«Incursor: Reino de Dublín, Ivar (tú)», en el contexto Character del bando."""
    return join([f"'{label}: '", 'Character.GetPrimaryTitle.GetNameNoTooltip', "', '", 'Character.GetNameNoTooltip', YOU])


# RW_TIME_LEFT («23 days left») y, con el ejército en combate, RAID_BLOCKED_BY_COMBAT (sin datos de la ventana).
TITLE = join([NAME, "Select_CString(Raid.IsBlocked, Concatenate('. ', Localize('RAID_BLOCKED_BY_COMBAT')), "
                    "Concatenate('. Tiempo restante: ', Raid.GetEta.GetTimeDiffFromNow))"])
# RW_TIME_LEFT_TT.
ETA = join(["'Final estimado: '", 'Raid.GetEta.GetString'])
# RAID_PROGRESS_TOOLTIP: «Raid Progress: X/Y» y el desglose nativo.
PROGRESS = join(["'Progreso: '", whole('Raid.GetProgress'), "' de '", whole('Raid.GetProgressNeeded'),
                 "'. Progreso diario: '", truncated_decimal("Multiply_CFixedPoint(Raid.GetDailyProgressPercent, '(CFixedPoint)100')"),
                 "'%'"])
# RAID_TROOPS_TOOLTIP: soldados del ejército incursor y de la guarnición.
MEN = join(["'Soldados incursores: '", num('Raid.GetAttackerMen'), "'. Guarnición: '", num('Raid.GetDefenderMen')])
HOLDING = join(["'Posesión: '", 'Province.GetHolding.GetName', "', '", 'Province.GetHolding.GetType.GetName',
                "Select_CString(Province.GetTitle.IsCountyCapital, ', capital del condado', '')",
                "'. Intro: seleccionar la posesión'"])

CATEGORIES = (
    Category('raid', NAME, (
        Scalar('title', TITLE, detail=ETA),
        Scalar('progress', PROGRESS, detail='Raid.GetRaidProgressTooltip'),
        Scalar('raider', side('Incursor'), f'{OWNER}.IsValid', person=OWNER, lazy=True, context=OWNER),
        Scalar('defender', side('Defensor'), f'{DEFENDER}.IsValid', person=DEFENDER, lazy=True, context=DEFENDER),
        Scalar('men', MEN),
        Scalar('holding', HOLDING, action=Act(f'{W}.OpenHoldingView', reread=False)),
        Scalar('loot', join(["'Botín: '", whole('Province.GetLoot'), BD.hint('loot')]), action=BD.act('loot')),
        BD.rows('loot', 'Province.GetLootBreakdownTooltip'),
        Scalar('fort', join(["'Nivel de fuerte: '", num('Province.GetFortLevel')]), detail='Province.GetFortLevelTooltip'),
        Scalar('terrain', join(["'Terreno: '", 'Province.GetTerrain.GetNameNoTooltip']), detail='Province.GetTerrain.GetEffects'),
        Scalar('army', "'Tus ejércitos incursores. Intro: seleccionarlos'", f'{OWNER}.IsLocalPlayer',
               action=Act(f'{W}.OpenArmyWindow', reread=False)),
        Scalar('goto', "'Ir allí'", action=Act('DefaultOnCoatOfArmsRightClick(Province.GetCounty.GetTitle.GetID)',
                                               said="'Mapa en la incursión'", reread=False)),
        Scalar('close', "'Cerrar: Escape'", action=Act(f'{W}.Close', reread=False)),
    )),
)
class RaidSheet(Sheet):
    def variables(self) -> tuple[str, ...]:
        return super().variables() + BD.variables


SHEET = RaidSheet(
    **sheet_options(SPEC), root=W, root_widget='aac_raid_sheet', identity=NAME,
    categories=CATEGORIES, tabs=(), fixed_count=1, notices=NOTICES)
VARIABLES = SHEET.variables()
MARKERS = ('datacontext = "[RaidWindow.GetRaid]"', f'onclick = "[{W}.OpenHoldingView]"',
           f'onclick = "[{W}.OpenArmyWindow]"', f'onclick = "[{W}.Close]"',
           'onclick = "[DefaultOnCoatOfArmsRightClick(Province.GetCounty.GetTitle.GetID)]"')


def adapt_window(source: str, session: str) -> str:
    return main_tab_sheet.adapt_dialog(source, SHEET, ROOT, MARKERS, session)


def build(game: Path, hud: str, session: str, bindings: dict[str, str]) -> tuple[str, dict[str, str]]:
    return main_tab_sheet.build(SHEET, SOURCE, adapt_window, game, hud, session, bindings)


def contract() -> dict[str, object]:
    return main_tab_sheet.contract(SPEC, SHEET, tab_source=None, shortcuts={
        'open': 'Intro (posesión, tus ejércitos, Ir allí, Cerrar; incursor y defensor: su ficha)',
        'close': 'Escape (nativo) o Intro sobre «Cerrar»'})
