"""Caballeros y galardones (knight_view, window_knights.gui) con el motor de hojas (0.4.4, AACKN1).

Se abre con Intro sobre «Caballeros» en F3 (MilitaryView.ShowKnights) o con la pista de crear un galardón. Run 4e372a52: era
una «ventana del juego sin lectura». 0.19.0: la ventana entera, en el orden de la pantalla (docs/caballeros-galardones-0.19.0.md).
Sesión c5db9c89: el jugador llegó desde la pista y no pudo conceder el galardón, porque la hoja solo leía el número de
caballeros y la lista.

Categorías:
- Galardones: título, límite, galardones concedidos (Intro: abrirlos, accolade_sheet) y huecos, libres o bloqueados
  (Intro en uno libre: el «+», create_accolade_sheet).
- Caballeros: número y máximo, eficacia, decisiones de invitar, Permisos y la lista nativa (MilitaryView.GetKnights): nombre,
  relación, si sirve ahora (el yelmo), proeza, el permiso marcado y lo que muestra el retrato (opinión, heredero…).
- Permisos: la ventana lateral que despliega el botón (tecla nativa F, variable knight_permissions). Solo existe abierta.

Teclas: Intro abre la ficha del personaje; Ctrl+Intro pasa al permiso siguiente (Permitir → Obligar → Prohibir → Permitir), con
las condiciones nativas: a un caballero aclamado no se le puede prohibir (de Obligar vuelve a Permitir). A un invitado, Ctrl+Intro
lo recluta (la interacción del botón de su fila).

Límite: los desplegables Casa y Vasallos de los permisos se leen, pero no se cambian: SetHouseFilterIndex y
SetVassalFilterIndex son callbacks del desplegable (onselectionchanged) y no reciben la opción, como «Ordenar por» en 0.18.0.
"""
from __future__ import annotations

from pathlib import Path

import campaign_sheets
import courtier_item
import main_tab_sheet
from gui_expr import YES, chain, num
from sheet_engine import INDEX, Act, Category, NestedRows, Rows, Scalar, Sheet, sheet_options
from shortcut_diagnostics import get, join

SPEC = campaign_sheets.spec('knights')
SOURCE = 'game/gui/window_knights.gui'
ROOT = 'knight_view'
NOTICES = ('', 'open', 'category', 'native', 'nativekey')
W = 'KnightsView'
M = 'MilitaryView'
C = 'Character'
OWNER = f'{M}.GetCharacter'
NEVER = f'Not({YES})'
GUEST = f'{C}.IsGuest'
ACCLAIMED = f'{C}.IsAcclaimedKnight'


def loc(key: str) -> str:
    return f"Localize('{key}')"


def when(condition: str, *parts: str) -> str:
    return f"Select_CString({condition}, {join(list(parts))}, '')"


# --- filas de caballeros (también las usa create_accolade_sheet) ---
STATE = (f"Select_CString({C}.IsKnightForced, Localize('KNIGHTS_VIEW_FORCE'), "
         f"Select_CString({C}.IsKnightDisallowed, Localize('KNIGHTS_VIEW_FORBID'), Localize('KNIGHTS_VIEW_ALLOW')))")
RELATION = f'{C}.GetRelationToString(GetPlayer)'
PROWESS = num(f"{C}.GetSkill('prowess')")
# Nombre, relación, el yelmo de la fila (Character.IsKnight: sirve ahora) y la proeza. El juego abrevia la relación («…y
# vasallo (+2)»), así que «Caballero» puede quedar fuera de ella.
WHO = join([f'{C}.GetNameNoTooltip', f"Select_CString(EqualTo_string({RELATION}, ''), '', Concatenate(', ', {RELATION}))",
            when(ACCLAIMED, "', caballero aclamado'"),
            f"Select_CString(And({C}.IsKnight, Not({ACCLAIMED})), ', sirve ahora', '')", "', proeza '", PROWESS])
# Run cf37e8ca: «Tu Invitado, …, invitado» repetía la relación; se dice qué hace Ctrl+Intro.
PERMISSION = (f"Select_CString({GUEST}, Concatenate(', Ctrl+Intro: ', {C}.GetPlayerInteractionName('recruit_guest_interaction')), "
              f"Concatenate(', ', Concatenate({STATE}, ' marcado')))")
# El retrato: opinión hacia ti e iconos de estado, al final para no retrasar el permiso.
PORTRAIT = courtier_item.portrait(('caballero aclamado',))
TEXT = join([WHO, PERMISSION, *PORTRAIT])
NAME = f'{C}.GetUINameNoTooltip'
CYCLE = (
    Act(f'{M}.SetKnightForced({C}.Self)', enabled=f'And(Not({GUEST}), {C}.IsKnightDefault)',
        said=join(["Localize('KNIGHTS_VIEW_FORCE')", "': '", NAME])),
    Act(f'{M}.SetKnightDisallowed({C}.Self)', enabled=f'And(Not({GUEST}), And({C}.IsKnightForced, Not({ACCLAIMED})))',
        said=join(["Localize('KNIGHTS_VIEW_FORBID')", "': '", NAME])),
    Act(f'{M}.SetKnightDefault({C}.Self)',
        enabled=f'And(Not({GUEST}), Or({C}.IsKnightDisallowed, And({C}.IsKnightForced, {ACCLAIMED})))',
        said=join(["Localize('KNIGHTS_VIEW_ALLOW')", "': '", NAME])),
    Act(f"{C}.OpenPlayerInteraction('recruit_guest_interaction')",
        enabled=f"And({GUEST}, {C}.IsPlayerInteractionValid('recruit_guest_interaction'))", reread=False),
)
# Mayús+V: el tooltip del botón del permiso marcado (y el aviso nativo de no poder prohibir a un
# aclamado); para un invitado, el de su interacción. SelectLocalization, como la ventana nativa: Localize no recibe el
# contexto del widget (0.6.22).
PERMISSION_DETAIL = (
    f"Select_CString({GUEST}, {C}.GetPlayerInteractionTooltip('recruit_guest_interaction'), "
    f"Concatenate(SelectLocalization({C}.IsKnightForced, 'KNIGHTS_VIEW_TITLE_FORCE_TT', "
    f"SelectLocalization({C}.IsKnightDisallowed, 'KNIGHTS_VIEW_TITLE_FORBID_TT', 'KNIGHTS_VIEW_TITLE_BY_PROWESS_TT')), "
    f"Select_CString({ACCLAIMED}, Concatenate('. ', Localize('CANNOT_FORBID_ACCLAIMED_KNIGHT')), '')))")
DETAIL = join([PERMISSION_DETAIL, "'. '", *courtier_item.portrait_detail()])

# --- Galardones ---
DLC = "HasDlcFeature( 'accolades' )"
SLOT_COUNT = f'{OWNER}.GetNumAccoladeSlots'
HAS_SLOTS = f"GreaterThan_int32( {SLOT_COUNT}, '(int32)0' )"
FREE = f'LessThan_int32( {INDEX}, {OWNER}.GetNumFreeAccoladeSlots )'
# Condiciones nativas: la sección, con la expansión; la caja, con algún hueco; la nota, sin ninguno.
BOX = f'And({DLC}, {HAS_SLOTS})'
TITLE = f"Select_CString({BOX}, Localize('KV_HEADER_ACCOLADES'), Localize('KV_HEADER'))"
POINTS = 'Accolade.GetAvailableLevelUpPoints'
ACCOLADES = Rows(
    'active_accolades', f'{OWNER}.GetAccolades',
    join(["'Galardón: '", 'Accolade.GetNameNoTooltip', "', '", f'{C}.GetNameNoTooltip', "', rango '",
          num('Accolade.GetCurrentRankNumber'),
          when(f"GreaterThan_int32({POINTS}, '(int32)0')", "', atributos sin usar: '", num(POINTS)), "'. Intro: abrirlo'"]),
    join(['Accolade.GetNameNoTooltip', "'. '", 'Accolade.BuildActiveRankEffects']), context='Accolade.GetAcclaimedKnight', available=BOX,
    action=Act("OpenGameViewData( 'accolade_view', Accolade.GetID )", reread=False, then=(f'{W}.Close',)))
# El hueco libre se resalta en pantalla cuando alguien puede recibir un galardón (available_accolade_tutorial_uses_this).
SLOTS = Rows(
    'accolade_slots',
    f"GetNullCharacterDataModel( Subtract_int32( GetDefine('NGui', 'KNIGHTS_VIEW_NUM_ACCOLADES'), {OWNER}.GetNumAccolades ) )",
    f"Select_CString({FREE}, Select_CString({W}.HasCachedPotentialAcclaimedKnights, "
    "'Galardón sin asignar, hay candidatos. Intro: crear galardón', 'Galardón sin asignar. Intro: crear galardón'), 'Galardón bloqueado')",
    f"SelectLocalization( {FREE}, {W}.GetAccoladeSlotTooltip( {OWNER}.Self ), 'LOCKED_ACCOLADE_SLOT' )", available=BOX,
    action=Act(f"OpenGameViewData( 'create_accolade_view', {OWNER}.GetID )", enabled=FREE,
               reason=loc('LOCKED_ACCOLADE_SLOT_INFO'), reread=False, then=(f'{W}.Close',)))
ACCOLADES_CATEGORY = Category('accolades', "'Galardones'", (
    Scalar('title', TITLE),
    Scalar('accolades_limit', join(["'Galardones: '", num(f'{OWNER}.GetNumAccolades'), "' de '", num(SLOT_COUNT)]), DLC,
           join(["'Límite de galardones: '", num(SLOT_COUNT), "'. '", f'{OWNER}.GetNumAccoladeSlotsBreakdown'])),
    ACCOLADES, SLOTS,
    Scalar('no_accolades', loc('LOCKED_ACCOLADE_SLOT_INFO'), f'And({DLC}, Not({HAS_SLOTS}))'),
))


# --- Caballeros ---
def invite(key: str) -> Scalar:
    """Botón de decisión, visible como en window_knights.gui; Intro abre su detalle (decision_detail_sheet)."""
    decision = f"GetDecisionWithKey('{key}')"
    return Scalar(key, join(['Decision.GetTitleForPlayer', "Select_CString(Decision.IsPossibleForPlayer, '', ', no disponible')"]),
                  f'{decision}.IsShownForPlayer', 'Decision.GetDescriptionForPlayer',
                  action=Act("OpenGameViewData( 'decision_detail', Decision.Self )", reread=False), context=decision, lazy=True)


P = f'{W}.GetKnightPermissions'
FLAG = 'knight_permissions'
PANEL = f"And(GetVariableSystem.Exists('{FLAG}'), GetPlayer.IsValid)"
FILTERED = f'Not({P}.IsDefault)'
KNIGHTS_CATEGORY = Category('knights', loc('KV_HEADER'), (
    Scalar('knights_cap', join([loc('KV_HEADER'), "': '", num('GetKnightCount(GetPlayer.Self)'), "' de '",
                                num('GetKnightLimit(GetPlayer.Self)')]), detail='GetKnightLimitBreakdown( GetPlayer.Self )'),
    Scalar('effectiveness', loc('KNIGHT_EFFECTIVENESS'), detail=loc('KNIGHT_EFFECTIVENESS_TOOLTIP')),
    invite('invite_knights_decision'), invite('recruit_from_nomadic_capital_decision'),
    Scalar('permissions_button', join([loc('KNIGHT_PERMISSIONS_SHORT'), when(FILTERED, "', hay filtros activos'"),
                                       f"Select_CString({PANEL}, '. Abiertos. Intro: cerrarlos', '. Intro: abrirlos')"]),
           detail=join(["'Gestiona quién puede servir como caballero.'", when(FILTERED, "' Hay filtros activos.'")]),
           action=Act(f"GetVariableSystem.Toggle('{FLAG}')", enabled='GetPlayer.IsValid', reread=False)),
    Scalar('header', join([f"{OWNER}.Custom('GetValidKnightsHeader')", "': '", num(f'GetDataModelSize({M}.GetKnights)')])),
    Rows('knight_rows', f'{M}.GetKnights', TEXT, DETAIL, person=True, ctrl=CYCLE),
))

# --- Permisos ---
MIN = f'{P}.GetMinProwess'


def adjust(amount: int, **options) -> Act:
    return Act(f"{P}.AdjustMinProwess( '(int32){amount}' )", reread=False, **options)


LOWER = dict(enabled=f'NotZero({MIN})', reason="'La proeza mínima ya es 0'")
MIN_TEXT = join([loc('MINIMUM_PROWESS'), "': '", num(MIN)])


def allow(key: str, name: str, label: str, detail: str = "''") -> Scalar:
    """Casilla nativa: marcada, esos personajes pueden ser caballeros. El cambio lo lee el salto por estado."""
    return Scalar(key, join([label, f"Select_CString({P}.GetAllow{name}, ': marcado', ': sin marcar')"]), detail=detail,
                  action=Act(f'{P}.ToggleAllow{name}', reread=False))


def select(key: str, label: str, name: str) -> NestedRows:
    """Desplegable Casa o Vasallos: solo su valor (ver el límite en la cabecera del módulo)."""
    option = f'KnightPermission{name}FilterOption'
    return NestedRows(key, "GetNullCharacterDataModel('(int32)1')", label, f'{W}.Get{name}FilterOptions', f'{option}.GetName',
                      detail="'Este valor solo se cambia con el desplegable del juego'", expanded=NEVER, numbered=False,
                      current=(f'EqualTo_int32({INDEX}, {P}.Get{name}FilterIndex)', f'{option}.GetName'))


def culture_rule(key: str, name: str) -> Scalar:
    shown = f"GetScriptedGui('{name}').IsShown( GuiScope.SetRoot( GetPlayer.GetCulture.MakeScope ).End )"
    return Scalar(key, loc(name.upper()), shown)


def doctrine(name: str) -> Scalar:
    """Doctrina de género de la fe (sin la expansión de culturas divergentes), como hbox_doctrine_faith."""
    found = f"GetDoctrineType('doctrine_gender_{name}')"
    return Scalar(f'gender_{name}', 'DoctrineType.GetNameNoTooltip( Faith.Self )',
                  f"And(Not(HasDlcFeature( 'diverge_culture' )), And({found}.IsVisible, GetPlayer.GetFaith.HasDoctrine( {found}.Self )))",
                  'DoctrineType.GetEffectsDescription( Rite.Self )', lazy=True, context=('GetPlayer.GetFaith', 'GetPlayer.GetRite', found))


FLAGS = ('PlayerHeir', 'Spouses', 'OtherChildren', 'Concubines', 'SpousesOfChildren', 'Councillors', 'InspiredCourtiers',
         'NonCombatCourtPositions', 'WithTraitWounded', 'Pregnant')
PERMISSIONS_CATEGORY = Category('permissions', loc('KNIGHT_PERMISSIONS_TITLE'), (
    Scalar('permissions_title', join([loc('KNIGHT_PERMISSIONS_TITLE'), "'. '", loc('YOUR_KNIGHT_PERMISSIONS')])),
    Scalar('min_prowess', join([MIN_TEXT, "'. Intro: sumar 1. Ctrl+Intro: restar 1'"]), action=adjust(1), ctrl=(adjust(-1, **LOWER),)),
    Scalar('min_prowess_ten', join([MIN_TEXT, "'. Intro: sumar 10. Ctrl+Intro: restar 10'"]), action=adjust(10),
           ctrl=(adjust(-10, **LOWER),)),
    culture_rule('culture_minimum', 'kp_culture_minimum_prowess'), culture_rule('culture_high', 'kp_culture_high_prowess'),
    select('house_filter', loc('DYNASTY_HOUSE'), 'House'), select('vassal_filter', loc('game_concept_vassals'), 'Vassal'),
    Scalar('family_head', loc('FAMILY_RELATIONS_KP')),
    allow('allow_heir', 'PlayerHeir', loc('game_concept_player_heir')), allow('allow_spouses', 'Spouses', loc('SPOUSES')),
    allow('allow_children', 'OtherChildren', loc('OTHER_CHILDERN_KP')),
    allow('allow_concubines', 'Concubines', loc('game_concept_concubines')),
    allow('allow_in_laws', 'SpousesOfChildren', loc('SPOUSES_OF_CHILDERN_KP')),
    Scalar('martial', join(['Culture.GetNameNoTooltip', "'. Tradición marcial: '", 'CulturePillar.GetNameNoTooltip']),
           "HasDlcFeature( 'diverge_culture' )", 'CulturePillar.GetEffectDescription( Culture.Self )',
           context=('GetPlayer.GetCulture', 'Culture.GetMartial'), lazy=True),
    doctrine('male_dominated'), doctrine('equal'), doctrine('female_dominated'),
    culture_rule('culture_admin', 'kp_culture_admin_family_knights'),
    Scalar('court_head', loc('game_concept_court')),
    allow('allow_councillors', 'Councillors', loc('game_concept_councillors')),
    allow('allow_inspired', 'InspiredCourtiers', loc('game_concept_inspired')),
    allow('allow_positions', 'NonCombatCourtPositions', loc('COURT_POSITIONS_KP'), loc('COURT_POSITIONS_TT')),
    Scalar('traits_head', loc('WITH_TRAITS_KP')),
    allow('allow_wounded', 'WithTraitWounded', loc('trait_wounded_1')), allow('allow_pregnant', 'Pregnant', loc('trait_pregnant')),
    Scalar('restrictions', join([loc('KNIGHT_RESTRICTIONS'), "'. Mayús+V: cuáles'"]), detail=loc('KNIGHT_RESTRICTIONS_TT')),
    Scalar('permissions_reset', join([loc('CHARACTER_RESET_FILTERS'), f"Select_CString({FILTERED}, '. Intro', ', no disponible')"]),
           action=Act(f'{P}.ResetToDefault', enabled=FILTERED, reason="'Ya son los valores predeterminados'", reread=False)),
    Scalar('permissions_close', "'Cerrar los permisos. Intro'", action=Act(f"GetVariableSystem.Clear('{FLAG}')", reread=False)),
), available=PANEL)
CATEGORIES = (ACCOLADES_CATEGORY, KNIGHTS_CATEGORY, PERMISSIONS_CATEGORY)
# Abrir o cerrar los permisos (también con la F nativa) lleva a su categoría o de vuelta al botón.
PANEL_JUMP = (f"Select_CString({PANEL}, 'abierto', 'cerrado')",
              chain([(PANEL, "'permissions_title'")], "'permissions_button'"), chain([(PANEL, "'permissions'")], "'knights'"))
# El juego aplica cada permiso después del clic: la fila se relee cuando el valor cambia, no a tiempo fijo.
PERMISSION_JUMP = (join([num(MIN), f"Select_CString({P}.IsDefault, 'd', 'c')",
                         *(f"Select_CString({P}.GetAllow{name}, 'y', 'n')" for name in FLAGS)]), get(SPEC.prefix + 'cursor'))
SHEET = Sheet(
    **sheet_options(SPEC), root=W, root_widget='aac_knights_sheet', identity="'knights'",
    categories=CATEGORIES, tabs=(), fixed_count=len(CATEGORIES), notices=NOTICES, linked=True, jumps=(PANEL_JUMP, PERMISSION_JUMP))
VARIABLES = SHEET.variables()
MARKERS = ('datamodel = "[MilitaryView.GetKnights]"', 'onclick = "[MilitaryView.SetKnightForced( Character.Self )]"',
           'onclick = "[MilitaryView.SetKnightDefault( Character.Self )]"',
           'onclick = "[MilitaryView.SetKnightDisallowed( Character.Self )]"',
           'datamodel = "[Character.GetAccolades]"', 'visible = "[And( MilitaryView.GetCharacter.HasFreeAccoladeSlots, '
           'KnightsView.HasCachedPotentialAcclaimedKnights )]"', """onclick = "[OpenGameViewData( 'accolade_view', Accolade.GetID )]\"""",
           """onclick = "[OpenGameViewData( 'create_accolade_view', MilitaryView.GetCharacter.GetID )]\"""",
           f"""onclick = "[GetVariableSystem.Toggle('{FLAG}')]\"""", f'onclick = "[{P}.ResetToDefault]"',
           *(f'onclick = "[{P}.ToggleAllow{name}]"' for name in FLAGS))


def adapt_window(source: str, session: str) -> str:
    return main_tab_sheet.adapt_dialog(source, SHEET, ROOT, MARKERS, session)


def build(game: Path, hud: str, session: str, bindings: dict[str, str]) -> tuple[str, dict[str, str]]:
    return main_tab_sheet.build(SHEET, SOURCE, adapt_window, game, hud, session, bindings)


def contract() -> dict[str, object]:
    return main_tab_sheet.contract(SPEC, SHEET, tab_source=None,
                                   shortcuts={'open': 'Intro (ficha F1; abrir o crear un galardón; permisos)',
                                              'confirm': 'Ctrl+Intro (siguiente permiso; reclutar invitado; restar proeza mínima)'})
