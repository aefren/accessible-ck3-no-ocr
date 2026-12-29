"""Crear galardón (create_accolade_view, window_create_accolade.gui) con el motor de hojas (0.19.0, AACAC1).

Es la ventana que abre el «+» de un hueco libre en Caballeros y galardones (knights_sheet). Sin ella no se podía nombrar un
caballero aclamado (sesión c5db9c89, docs/caballeros-galardones-0.19.0.md).

Dos momentos, como en pantalla:
- Sin caballero elegido: la explicación y los candidatos. Intro elige uno; Ctrl+Intro cambia su permiso o recluta al invitado;
  Derecha recorre los atributos que podría recibir (el tooltip de su icono).
- Con caballero: quién es, el nombre del galardón (Intro: escribir otro), el atributo inicial, su permiso, los atributos
  disponibles (Intro: elegir), Cancelar (vuelve a los candidatos; tecla nativa B) y Crear galardón (Ctrl+Intro).

El caballero y el atributo son objetos nulos hasta elegirlos: todo lo que los lee va en «lazy» con su condición nativa.
El botón Crear es un button_primary y heredaría Intro: se cede mientras la hoja tiene el foco.
"""
from __future__ import annotations

from pathlib import Path

import campaign_sheets
import main_tab_sheet
from gui_expr import chain, tick
from gui_source import apply_edits
from knights_sheet import CYCLE, NAME, PERMISSION, PERMISSION_DETAIL, STATE, WHO, loc
from sheet_engine import Act, Category, NestedRows, Rows, Scalar, Sheet, Variant, sheet_options
from shortcut_diagnostics import get, join, set_value

SPEC = campaign_sheets.spec('create_accolade')
SOURCE = 'game/gui/window_create_accolade.gui'
ROOT = 'create_accolade_view'
NOTICES = ('', 'open', 'category', 'native', 'nativekey')
W = 'CreateAccoladeView'
M = 'MilitaryView'
C = 'Character'
T = 'AccoladeType'
KNIGHT = f'{W}.GetSelectedKnight'
TYPE = f'{W}.GetSelectedInitialType'
CHOSEN, TYPED = f'{KNIGHT}.IsValid', f'{TYPE}.IsValid'
RENAMING = f'{W}.IsRenaming'
# Condición nativa de la fila: sin título superior a baronía, algún atributo posible y proeza de 8 o más.
CANDIDATE = (f"And( And( Or( Not( {C}.HasLandedTitles ), {C}.GetPrimaryTitle.IsBarony ), KnightsView.HasPotentialAccolade( {C}.Self ) ), "
             f"GreaterThanOrEqualTo_int32({C}.GetProwess, '(int32)8'))")
CAN = f'KnightsView.CanBeAcclaimedKnight( {C}.Self )'
# Hay algún candidato: 'yes', 'no' o vacío mientras no se sabe (candidate_mirror).
SOME, SEEN = SPEC.prefix + 'some', SPEC.prefix + 'seen'
# El motivo del juego, en la propia fila (sesión d736b019: con «no disponible» a secas no se sabía que bastaba reclutarlo).
UNABLE = f"Select_CString({CAN}, '', Concatenate(', no disponible: ', KnightsView.CanBeAcclaimedKnightDesc( {C}.Self )))"
REQUIREMENTS = ("'Solo aparecen los personajes de tu lista de caballeros con proeza 8 o más, algún atributo de galardón posible y sin "
                "título superior a baronía.'")
MAA = f'{T}.GetMaaUnlock'


def types_text(condition: str) -> str:
    return join([f'{T}.GetNameNoTooltip', f"Select_CString(ObjectsEqual( {T}.Self, {TYPE} ), ', elegido', '')", condition])


CHOOSE_TYPE = Act(f'{W}.SetSelectedInitialType( {T}.Self )', said=join(["'Elegido: '", f'{T}.GetNameNoTooltip']))
CREATE = Act(f'{W}.CreateAccolade', enabled=f'{W}.CanCreateAccolade', reason=f'{W}.GetCreateAccoladeTooltip', said=loc('CREATE_ACCOLADE'))
PERMIT = join([loc('KNIGHT_PERMISSIONS_SHORT'), "': '", STATE, "'. Ctrl+Intro: cambiar'"])
NAMED = join(["'Nombre: '", f'{W}.GetAccoladeName', "'. Intro: cambiarlo'"])
CATEGORIES = (Category('create_accolade', loc('CREATE_ACCOLADE'), (
    Scalar('title', join([loc('CREATE_ACCOLADE'), "'. '", loc('CREATE_ACCOLADE_SELECT_KNIGHT')]), f'Not({CHOSEN})'),
    Scalar('candidates_head', join([
        loc('KNIGHTS_SUBHEADER'),
        f"Select_CString(GetVariableSystem.HasValue('{SOME}', 'no'), '. Ninguno puede recibir un galardón ahora. Mayús+V: requisitos', "
        "'. Intro: elegir. Mayús+V: requisitos')"]), f'Not({TYPED})', REQUIREMENTS),
    NestedRows('candidates', f'{M}.GetKnights', join([WHO, UNABLE, PERMISSION]),
               f'KnightsView.GetPotentialAccoladeTypes( {C}.Self )', f'{T}.GetNameNoTooltip',
               child_detail=join([f'{T}.GetNameNoTooltip', "'. '", f'{T}.BuildEffects']),
               detail=join([f'Select_CString({CAN}, \'\', Concatenate(KnightsView.CanBeAcclaimedKnightDesc( {C}.Self ), \'. \'))',
                            PERMISSION_DETAIL]),
               context=f'{W}.AccessKnightsView', visible=CANDIDATE, available=f'Not({TYPED})', lazy=True, numbered=False, inline=True,
               action=Act(f'{W}.SetSelectedKnight( {C}.Self )', said=join(["'Elegido: '", NAME])), ctrl=CYCLE),
    # --- con caballero ---
    Scalar('knight', join(["'Caballero elegido: '", WHO]), CHOSEN, f'{C}.GetRelationToStringExtended(GetPlayer)', person=C,
           context=KNIGHT, lazy=True),
    Scalar('accolade_name', f"Select_CString({RENAMING}, 'Escribe el nombre del galardón. Intro termina y Escape cancela', "
                            f"{NAMED})",
           CHOSEN, lazy=True, action=Act(f'{W}.ToggleRenaming', enabled=f'Not({RENAMING})', reread=False)),
    Scalar('initial_type', join(["'Atributo inicial: '", f'{T}.GetNameNoTooltip']), f'And({CHOSEN}, {TYPED})', f'{T}.BuildEffects',
           context=TYPE, lazy=True),
    Scalar('permission', f"Select_CString({C}.IsGuest, Concatenate('Ctrl+Intro: ', {C}.GetPlayerInteractionName('recruit_guest_interaction')), "
                         f"{PERMIT})", CHOSEN, PERMISSION_DETAIL, context=KNIGHT, lazy=True, ctrl=CYCLE),
    Scalar('types_head', loc('CREATE_ACCOLADE_TYPES'), TYPED),
    # El tipo de tropa que desbloquea un atributo es nulo en los demás: cada variante lee lo suyo.
    Rows('types', f'{W}.GetPotentialTypes', "''", available=TYPED, lazy=True, variants=(
        Variant(f'{MAA}.IsValid', types_text(join(["', desbloquea hombres de armas: '", f'{MAA}.GetNameNoTooltip'])),
                f'{T}.BuildEffects', CHOOSE_TYPE),
        Variant(f'Not({MAA}.IsValid)', types_text("''"), f'{T}.BuildEffects', CHOOSE_TYPE))),
    Scalar('cancel', "'Cancelar y elegir otro caballero. Intro o B'", CHOSEN,
           action=Act(f"OpenGameViewData( 'create_accolade_view', {M}.GetCharacter.GetID )", reread=False)),
    Scalar('create', join([loc('CREATE_ACCOLADE'),
                           f"Select_CString({W}.CanCreateAccolade, ': Ctrl+Intro', ', no disponible. Mayús+V lee el motivo')"]),
           CHOSEN, f'{W}.GetCreateAccoladeTooltip', lazy=True, ctrl=(CREATE,)),
    Scalar('back', "'Volver a Caballeros. Intro'", action=Act(f'{W}.Close', reread=False, then=("OpenGameView( 'knights' )",))),
)),)
SHEET = Sheet(
    **sheet_options(SPEC), root=W, root_widget='aac_create_accolade_sheet', identity="'create_accolade'",
    categories=CATEGORIES, tabs=(), fixed_count=1, notices=NOTICES, linked=True, typing=RENAMING,
    ceded=(f'[{W}.CreateAccolade]',), jumps=(
        (f"Select_CString({CHOSEN}, 'elegido', 'eligiendo')", chain([(CHOSEN, "'knight'")], "'title'")),
        (f"Select_CString({RENAMING}, 'escribiendo', 'escrito')", "'accolade_name'")))
VARIABLES = SHEET.variables() + (SOME, SEEN)
MARKERS = (f'datacontext = "[{W}.AccessMilitaryView]"', f'onclick = "[{W}.SetSelectedKnight( Character.Self )]"',
           f'datamodel = "[{W}.GetPotentialTypes]"', f'onclick = "[{W}.SetSelectedInitialType( AccoladeType.Self )]"',
           f'enabled = "[{W}.CanCreateAccolade]"', f'tooltip = "[{W}.GetCreateAccoladeTooltip]"', f'visible = "[{CANDIDATE}]"')


def rename_field(source: str, view: str) -> str:
    """El campo de nombre nativo toma el foco al mostrarse, y mientras se escribe Escape solo cancela el cambio de nombre."""
    field = f'onreturnpressed = "[{view}.SubmitName]"'
    head = 'blockoverride "button_close"'
    if source.count(field) != 1:
        raise ValueError(f'Campo de nombre de {view} no reconocido.')
    found, position = [], -1
    while (position := source.find(head, position + 1)) >= 0:
        opening = source.index('{', position)
        if f'onclick = "[{view}.Close]"' in source[opening:source.index('}', opening)]:
            found.append(opening + 1)
    if len(found) != 1:
        raise ValueError(f'Botón de cerrar de {view} no reconocido.')
    start = source.index(field)
    return apply_edits(source, [(start, start, 'focus_on_visible = yes\n'),
                                (found[0], found[0], f'\nenabled = "[Not({view}.IsRenaming)]"\n')])


def cancel_rename(sheet: Sheet, view: str) -> str:
    return f'''button = {{ name = {sheet.p}rename_end size = {{ 1 1 }} alpha = 0
        shortcut = close_window enabled = "[And({sheet.live}, {view}.IsRenaming)]"
        {set_value(sheet.v('said'), "'Cambio de nombre cancelado'", 'onclick')}
        onclick = "[{view}.ToggleRenaming]"
    }}'''


def candidate_mirror() -> str:
    """Marca si hay algún candidato: la lista oculta filas y, sin ninguna, Abajo no diría nada."""
    settle = set_value(SOME, f"Select_CString(GetVariableSystem.HasValue('{SEEN}', 'yes'), 'yes', 'no')") + '\n' + set_value(SEEN, "''")
    mark = set_value(SEEN, f"Select_CString({CANDIDATE}, 'yes', {get(SEEN)})")
    return f'''widget = {{ name = {SPEC.prefix}candidate_mirror size = {{ 1 1 }} alwaystransparent = yes
        visible = "[Not({TYPED})]" datacontext = "[{W}.AccessKnightsView]" datamodel = "[{M}.GetKnights]"
        item = {{ widget = {{ size = {{ 1 1 }} alwaystransparent = yes visible = "[{CANDIDATE}]"
            {tick(SPEC.prefix + 'candidate', mark, '0.1')}
        }} }}
    }}
    widget = {{ name = {SPEC.prefix}candidate_settle size = {{ 1 1 }} alwaystransparent = yes
        visible = "[Not({TYPED})]"
        {tick(SPEC.prefix + 'settle', settle, '0.3')}
    }}'''


def adapt_window(source: str, session: str) -> str:
    adapted = rename_field(main_tab_sheet.adapt_dialog(source, SHEET, ROOT, MARKERS, session), W)
    # La B nativa cancela la elección: no debe hacerlo mientras se escribe un nombre.
    key = 'shortcut = "go_back"'
    if adapted.count(key) != 1:
        raise ValueError('Botón Cancelar de Crear galardón no reconocido.')
    adapted = adapted.replace(key, f'{key}\n\t\t\t\t\tenabled = "[Not({RENAMING})]"')
    block = main_tab_sheet.root_block(adapted, ROOT)
    return apply_edits(adapted, [(block.closing, block.closing, '\n' + candidate_mirror() + '\n' + cancel_rename(SHEET, W) + '\n')])


def build(game: Path, hud: str, session: str, bindings: dict[str, str]) -> tuple[str, dict[str, str]]:
    return main_tab_sheet.build(SHEET, SOURCE, adapt_window, game, hud, session, bindings)


def contract() -> dict[str, object]:
    return main_tab_sheet.contract(SPEC, SHEET, tab_source=None, shortcuts={
        'open': 'Intro (elegir caballero, atributo; escribir el nombre; cancelar; volver)',
        'confirm': 'Ctrl+Intro (crear; en un candidato, siguiente permiso o reclutar)',
        'children': 'Derecha e Izquierda (atributos posibles de un candidato)', 'close': 'Escape (nativo); B cancela la elección'})
