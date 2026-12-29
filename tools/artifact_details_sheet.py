"""Detalle de un artefacto (artifact_details_view, window_artifact_details.gui) con el motor de hojas (0.21.0, AACAD1).

Se abre desde el inventario, encima de él. Cuatro categorías: el artefacto (lo que dice su tooltip y la descripción), lo que se
puede hacer, su historia y quién tiene derechos sobre él. Las pestañas nativas (Ctrl+1 y Ctrl+2) solo cambian qué se ve a la
derecha: la hoja lee las dos.

Destruir, robar, declarar la guerra y retar abren la ventana de su interacción, que ya se lee y donde se confirma. Al abrir la de
destruir se cierra el detalle: si el artefacto deja de existir, no queda una ventana leyéndolo; Escape en la interacción devuelve
al inventario. Intro sobre el dueño abre su ficha y cierra también el inventario, que quedaría por encima de F1.
Sin acción todavía, porque sus ventanas no se leen: reparar o reforjar (se dice y Mayús+V da el coste), cambiar el nombre y la
lista de víctimas.
"""
from __future__ import annotations

from pathlib import Path

import artifact_parts as parts
import campaign_sheets
import main_tab_sheet
from artifact_parts import A, NAME, OWNER
from gui_expr import num, size
from interaction_parts import optional
from sheet_engine import Act, Category, Rows, Scalar, Sheet, Variant, sheet_options
from shortcut_diagnostics import join

SPEC = campaign_sheets.spec('artifact_details')
SOURCE = 'game/gui/window_artifact_details.gui'
ROOT = 'artifact_details_view'
NOTICES = ('', 'open', 'category', 'native', 'nativekey')
W = 'ArtifactDetailsView'
CLOSE = f'{W}.Close'
MINE = f'{OWNER}.IsLocalPlayer'
FAITH = 'GetPlayer.GetFaith'
PERSON = 'Character.GetUINameNoTooltip'
STANCE = f"{A}.MakeScope.ScriptValue('merchant_charter_abuse_stance_shown_value')"
IMMINENT = f'{A}.HasImminentHouseClaim( {OWNER}.Self )'
ARTIFACT = (
    Scalar('artifact', join([NAME, "'. '", f'{A}.GetRarityAndType', parts.WORN]), detail=f'{A}.GetDesc'),
    Scalar('owner', join(["'Dueño actual: '", PERSON]), f'{OWNER}.IsValid', context=OWNER, lazy=True, person='Character',
           person_then=(CLOSE, "CloseGameView( 'inventory' )")),
    Scalar('holy_site', join(["'Consagrado en un lugar sagrado: '", f'{A}.GetHolySiteOwner.GetName']), f'{A}.GetHolySiteOwner.IsValid', lazy=True),
    Scalar('effects', join(["'Efectos. '", parts.EFFECTS])),
    Scalar('requirements', parts.REQUIREMENTS, f'{A}.HasCanBenefit', lazy=True),
    Scalar('fallback', parts.FALLBACK, f'Not({A}.CanBenefitPlayer)', lazy=True),
    Scalar('cannot_equip', parts.CANNOT_EQUIP, f'Not({A}.CanPlayerEquip)', lazy=True),
    Scalar('durability', parts.DURABILITY, MINE, f'{A}.GetDurabilityTooltip'),
    Scalar('relic', join([f"Select_CString({A}.IsHolyRelicFor( {FAITH}.Self ), 'Es reliquia sagrada para tu fe, ', "
                          "'Podría ser reliquia sagrada, pero no lo es para tu fe, ')", f'{FAITH}.GetNameNoTooltip']),
           f'And({A}.CanBeHolyRelic, GetPlayer.IsValid)', f'{A}.GetIsHolyRelicForDesc( {FAITH}.Self )', lazy=True),
    Scalar('creator', join(["'Creador: '", PERSON]), f'{A}.HasCreator', context=f'{A}.GetCreator', lazy=True),
    Scalar('associated_title', join(["'Se hereda junto con '", 'Title.GetNameNoTooltip']), f'{A}.GetAssociatedTitle.IsValid',
           context=f'{A}.GetAssociatedTitle', lazy=True),
    Scalar('imminent_claim', join(["'La casa '", f'{OWNER}.GetHouse.GetNameNoTooltip', "' tendrá derecho sobre él en '",
                                   num(f'{A}.GetYearsUntilHouseClaim( {OWNER}.Self )'), "' años'"]), IMMINENT, lazy=True),
    Scalar('description', join(["'Descripción: '", f'{A}.GetDesc'])),
    Scalar('charter', f"{A}.Custom('GetMerchantCharterAbuseStanceDesc')",
           f"And({MINE}, GreaterThan_CFixedPoint( {STANCE}, '(CFixedPoint)0' ))", lazy=True),
)

DESTROY = "'destroy_artifact_interaction', Artifact.Self"
CAN_DESTROY = f'{OWNER}.IsPlayerInteractionWithTargetArtifactValid( {DESTROY} )'
CLAIMED = f'And(Not({MINE}), {A}.HasClaim( GetPlayer ))'


def claim_action(key: str, interaction: str, label: str) -> Scalar:
    """Botones de «Tienes derechos» sobre un artefacto ajeno."""
    valid = f"{OWNER}.IsPlayerInteractionValid('{interaction}')"
    reason = f"{OWNER}.GetPlayerInteractionTooltip('{interaction}')"
    return Scalar(key, f"Select_CString({valid}, '{label}. Intro: abrir', '{label}, no disponible. Mayús+V lee el motivo')", CLAIMED, reason,
                  lazy=True, action=Act(f"{OWNER}.OpenPlayerInteraction('{interaction}')", enabled=valid, reason=reason, reread=False))


ACTIONS = (
    Scalar('reforge', "'Reparar o reforjar: todavía no se puede con el teclado. Mayús+V lee el estado y el coste'", MINE,
           f'{A}.GetReforgeOrRepairTooltip( {OWNER}.Self )', lazy=True),
    Scalar('destroy', join([f"{A}.Custom('DestroyOrSellArtifactLabel')", "'. Intro: abrir'"]),
           f"And({CAN_DESTROY}, {OWNER}.IsPlayerInteractionShown( 'destroy_artifact_interaction' ))",
           f'{OWNER}.GetPlayerInteractionWithTargetArtifactTooltip( {DESTROY} )', lazy=True,
           action=Act(f'{OWNER}.OpenPlayerInteractionWithTargetArtifact( {DESTROY} )', then=(CLOSE,), reread=False)),
    claim_action('steal', 'start_stealing_back_artifact', 'Tienes derecho sobre él: robarlo'),
    claim_action('declare_war', 'declare_war_interaction', 'Tienes derecho sobre él: declarar la guerra'),
    claim_action('duel', 'challenge_for_artifact_interaction', 'Tienes derecho sobre él: retar a su dueño'),
)

E = 'ClaimantEntry'
ARMY = f'{E}.GetArmyComposition'
SOLDIERS = optional(f"GreaterThan_int32({ARMY}.GetCurrentNumberOfSoldiers, '(int32)0')", join(["', soldados: '", f'{ARMY}.GetSoldierCountString']))
CLAIMANTS = f'{W}.GetClaimants'
CATEGORIES = (
    Category('artifact_info', "'Artefacto'", ARTIFACT),
    Category('artifact_actions', "'Acciones'", ACTIONS, empty="'Sin acciones disponibles.'"),
    Category('artifact_history', "'Historia'", (
        Rows('artifact_entries', f'{A}.GetHistory.GetEntries', join(['HistoryEntry.GetTitle', "': '", 'HistoryEntry.GetDescription'])),
    ), empty="'Sin historia.'"),
    Category('artifact_claimants', join(["'Personajes y casas con derechos: '", num(size(CLAIMANTS))]), (
        Rows('claimants', CLAIMANTS, "''", lazy=True, variants=(
            Variant(f'{E}.IsCharacter', join([f'{E}.GetCharacter.GetUINameNoTooltip', optional(
                f'Not({E}.CanDeclareWarForClaim)', "', no puede declarar la guerra'"), SOLDIERS])),
            Variant(f'{E}.IsHouse', join(["'Casa '", f'{E}.GetHouse.GetNameNoTooltip', "', cabeza: '",
                                          f'{E}.GetHouse.GetHeadOfHouse.GetUINameNoTooltip', SOLDIERS])))),
    ), empty="'Nadie tiene derecho sobre este artefacto.'"),
)
SHEET = Sheet(
    **sheet_options(SPEC), root=W, root_widget='aac_artifact_details_sheet', identity=f'UIntToString({A}.GetID)',
    categories=CATEGORIES, tabs=(), fixed_count=len(CATEGORIES), notices=NOTICES, section_edges=True, valid=f'{A}.IsValid')
VARIABLES = SHEET.variables()
MARKERS = (f'datacontext = "[{W}.GetArtifact]"', f'onclick = "[{CLOSE}]"', f'datamodel = "[{A}.GetHistory.GetEntries]"',
           f'datamodel = "[{CLAIMANTS}]"', f'onclick = "[{OWNER}.OpenPlayerInteractionWithTargetArtifact( {DESTROY} )]"',
           f"onclick = \"[{OWNER}.OpenPlayerInteraction('start_stealing_back_artifact')]\"",
           f"onclick = \"[{OWNER}.OpenPlayerInteraction('declare_war_interaction')]\"",
           f"onclick = \"[{OWNER}.OpenPlayerInteraction('challenge_for_artifact_interaction')]\"")


def adapt_window(source: str, session: str) -> str:
    return main_tab_sheet.adapt_dialog(source, SHEET, ROOT, MARKERS, session)


def build(game: Path, hud: str, session: str, bindings: dict[str, str]) -> tuple[str, dict[str, str]]:
    return main_tab_sheet.build(SHEET, SOURCE, adapt_window, game, hud, session, bindings)


def contract() -> dict[str, object]:
    return main_tab_sheet.contract(SPEC, SHEET, tab_source=None, shortcuts={
        'open': 'Intro en el inventario sobre un artefacto o un derecho', 'person': 'Intro (ficha del dueño)',
        'close': 'Escape (nativo, vuelve al inventario)'})
