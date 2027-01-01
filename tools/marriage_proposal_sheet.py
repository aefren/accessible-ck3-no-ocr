"""Propuesta de matrimonio recibida (marriage_interaction_notification_window) con el motor de hojas (0.3.9).

0.28.0 (captura del jugador: «Se debe mostrar al lector de pantalla todo lo que se ve»): todo el contenido de la ventana, en
su orden y una fila por dato. Título; carta; retrato del remitente y de la pareja, con su opinión e iconos; matrimonio o
compromiso; hijos, consanguinidad, rasgos congénitos, alianzas y relación entre casas (interaction_parts.marriage_details,
las mismas filas que en concertar matrimonio); prestigio de cada uno; respuestas. Sin efectos ni Bloquear: la ventana no
los muestra.
"""
from __future__ import annotations

from pathlib import Path

import campaign_sheets
import interaction_parts as parts
import main_tab_sheet
import proposal_parts as pp
from sheet_engine import Category, Scalar, sheet_options

SPEC = campaign_sheets.spec('marriage_proposal')
N = pp.N
INFO = 'MarriageInteractionNotificationWindow.GetMarriageInfo'
OFFER = f'{INFO}.GetBaseOffer'
# El actor es el remitente: el retrato izquierdo es el de su lado y el derecho, el del jugador.
LEFT = f'{OFFER}.GetSecondaryActor'
RIGHT = f'{OFFER}.GetSecondaryRecipient'
COUPLE = f'And({LEFT}.IsValid, {RIGHT}.IsValid)'


CATEGORIES = (
    Category('marriage_proposal', f'{N}.GetContextName', (
        pp.title(),
        # Decisión del jugador (12 de octubre de 2026): la carta va primero; su retrato, después.
        pp.letter(),
        pp.portrait('sender', f'{N}.GetSender'),
        pp.portrait('left', LEFT),
        pp.portrait('right', RIGHT),
        # El icono de los anillos: una frase del juego con los dos nombres.
        Scalar('info', f'{INFO}.GetMarriageOrBetrothal', COUPLE, lazy=True),
        *parts.marriage_details(INFO, COUPLE),
        parts.marriage_prestige('prestige_left', LEFT, f'{OFFER}.GetActorPrestige', f'{OFFER}.GetActorPrestigeDesc', COUPLE),
        parts.marriage_prestige('prestige_right', RIGHT, f'{OFFER}.GetRecipientPrestige', f'{OFFER}.GetRecipientPrestigeDesc', COUPLE),
        *pp.answers(),
    )),
)
SHEET = pp.ProposalSheet(
    **sheet_options(SPEC), root=N, root_widget='aac_marriage_proposal_sheet', identity=pp.IDENTITY,
    categories=CATEGORIES, tabs=(), fixed_count=1, notices=pp.NOTICES, ceded=(pp.ACCEPT,))
VARIABLES = SHEET.variables() + (main_tab_sheet.seen(SHEET),)
WINDOWS = (
    ('game/gui/interaction_marriage_notification_window.gui', 'marriage_interaction_notification_window',
     (f'onclick = "{pp.ACCEPT}"', f'onclick = "[{N}.Reject]"', 'vbox_sender_portrait_message = {',
      f'datacontext = "[{INFO}]"', 'datacontext = "[MarriageInfo.GetBaseOffer]"', 'text = "MARRIAGE_PRESTIGE_DESC_OUR"',
      'text = "MARRIAGE_PRESTIGE_DESC_THEIR"', 'vbox_marriage_interaction_marriage_details = {', f'onclick = "{pp.CLOSE}"'),
     (pp.ACCEPT, pp.CLOSE)),
)
SOURCE = WINDOWS[0][0]


def build(game: Path, hud: str, session: str, bindings: dict[str, str]) -> tuple[str, dict[str, str]]:
    return pp.build(SHEET, WINDOWS, game, hud, session, bindings)


def contract() -> dict[str, object]:
    shortcuts = {k: v for k, v in pp.SHORTCUTS.items() if k != 'effects'}
    return main_tab_sheet.contract(SPEC, SHEET, tab_source=None, shortcuts=shortcuts)
