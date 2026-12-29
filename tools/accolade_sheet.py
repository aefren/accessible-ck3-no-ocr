"""Un galardón (accolade_view, window_accolade.gui) con el motor de hojas (0.19.0, AACAV1).

Se abre con Intro sobre un galardón concedido en Caballeros y galardones. En el orden de la pantalla: nombre (Intro: cambiarlo), caballero aclamado, sus interacciones, atributos con su nivel (Ctrl+Intro: mejorar),
añadir atributo (accolade_attribute_sheet), rasgos que cuentan, rango y gloria, puntos sin usar, los rangos de la barra,
escuderos, historia, retirar y volver. La historia sustituye a la ventana, como en el juego.
"""
from __future__ import annotations

from pathlib import Path

import campaign_sheets
import main_tab_sheet
from create_accolade_sheet import cancel_rename, rename_field
from gui_expr import INDEX, chain, num, whole
from gui_source import apply_edits
from knights_sheet import PORTRAIT, PROWESS, loc
from sheet_engine import Act, Category, NestedRows, Rows, Scalar, Sheet, Variant, sheet_options
from shortcut_diagnostics import get, join

SPEC = campaign_sheets.spec('accolade')
SOURCE = 'game/gui/window_accolade.gui'
ROOT = 'accolade_view'
NOTICES = ('', 'open', 'category', 'native', 'nativekey')
W = 'AccoladeView'
A = f'{W}.GetAccolade'
O = 'ObtainedAccoladeType'
C = 'Character'
RENAMING, HISTORY = f'{W}.IsRenaming', f'{W}.IsShowingHistory'
POINTS = 'Accolade.GetAvailableLevelUpPoints'
HAS_POINTS = f"GreaterThan_int32( {POINTS}, '(int32)0' )"
UPGRADE = f"And( {HAS_POINTS}, LessThan_int32( {O}.GetLevel, '(int32)3') )"
LEVEL_TEXT = join([f'{O}.GetType.GetNameNoTooltip', "', nivel '", num(f'{O}.GetLevel'), "' de 3'"])
LEVEL_DETAIL = join([f'{O}.GetType.GetNameNoTooltip', "'. '", f'Accolade.BuildActiveEffectsForType( {O}.Self )'])
RANK = 'Accolade.GetCurrentRankNumber'


def of(expression: str) -> str:
    """La misma condición nativa fuera del datacontext Accolade (disponibilidad de un dato)."""
    return expression.replace('Accolade.Get', f'{A}.Get')


MAXED = (f"Or( And( GreaterThan_int32( {RANK}, '(int32)5' ), LessThan_int32({POINTS}, '(int32)0') ), "
         f"LessThan_int32( Subtract_int32( {POINTS},  {RANK} ), '(int32)-5') )")
UNSPENT = (f"Or( And( GreaterThan_int32({POINTS}, '(int32)0'), GreaterThan_int32( {RANK}, '(int32)5' ) ), "
           f"GreaterThan_int32( Subtract_int32( {POINTS},  {RANK} ), '(int32)-6') )")
CAN_ADD = (f"And( LessThan_int32(GetDataModelSize(Accolade.GetObtainedAccoladeTypes), GetDefine( 'NAccolade', 'ACCOLADE_MAX_TYPES') ), "
           f'{UNSPENT} )')
WHOLE_POINTS = f"Select_CString(LessThan_int32( {POINTS}, '(int32)0' ), '0', {num(POINTS)})"
INTERACTIONS = f"GetNumberOfValidInteractionsWithFilter({C}.Self, 'accolade')"
GROUP = 'Accolade.GetAcclaimedKnight'
MARK = 'ComplexBar.GetIndexOfItem( ComplexBarItem.Self )'
NAMED = join(["'Galardón: '", f'{A}.GetNameNoTooltip', "'. Intro: cambiar el nombre'"])
MAIN = Category('accolade', f'{A}.GetNameNoTooltip', (
    Scalar('accolade_name', f"Select_CString({RENAMING}, 'Escribe el nombre del galardón. Intro termina y Escape cancela', "
                            f"{NAMED})",
           action=Act(f'{W}.ToggleRenaming', enabled=f'Not({RENAMING})', reread=False)),
    Scalar('knight', join(["'Caballero aclamado: '", f'{C}.GetFullNameNoTooltip', "', proeza '", PROWESS, *PORTRAIT]),
           detail=f'{C}.GetRelationToStringExtended(GetPlayer)', person=C, context=(A, GROUP)),
    Scalar('interactions', join(["'Interacciones con el caballero aclamado: '", num(INTERACTIONS), "'. Intro: abrirlas'"]),
           f'Not( {A}.GetAcclaimedKnight.IsPlayer )', context=(A, GROUP), lazy=True,
           action=Act(f"ToggleFilteredCharacterInteractionMenu({C}.Self, 'accolade')", reread=False)),
    # Los efectos del nivel siguiente solo existen si se puede mejorar: cada variante lee lo suyo.
    Rows('attributes', f'{A}.GetObtainedAccoladeTypes', "''", context=A, lazy=True, variants=(
        Variant(UPGRADE, join([LEVEL_TEXT, "'. Ctrl+Intro: mejorar'"]),
                join([LEVEL_DETAIL, "'. Nivel siguiente: '", f'Accolade.BuildNextRankEffectsForType( {O}.Self )'])),
        Variant(f'Not({UPGRADE})', LEVEL_TEXT, LEVEL_DETAIL)),
         ctrl=(Act(f'{W}.LevelUpAccoladeType( {O}.Self )', enabled=UPGRADE, said=join(["'Mejorando '", f'{O}.GetType.GetNameNoTooltip']),
                   reason="'No se puede mejorar: no hay atributos sin usar o ya tiene el nivel 3'"),)),
    Scalar('add_attribute', join(["'Añadir un atributo'", f"Select_CString({HAS_POINTS}, '', ', sin atributos por gastar')",
                                  "'. Intro: ver la lista'"]), of(CAN_ADD), context=A, lazy=True,
           action=Act(f'{W}.OpenAttributeSelectorWindow', reread=False)),
    Rows('traits', f'{W}.GetTraits', join(["'Rasgo: '", 'Trait.GetNameNoTooltipWithDefault(Character.Self)']),
         join(['Trait.GetNameNoTooltipWithDefault(Character.Self)', "'. '",
               'Trait.GetFullDescription(Character.Self, Character.GetRite.Self)']),
         context=(A, GROUP), available=f'{W}.HasAnyRelevantTraits'),
    Scalar('rank', join(["'Rango '", num(RANK), "', gloria '", whole('Accolade.GetGlory')]), context=A,
           detail=join(["'Gloria para el rango siguiente: '", whole('Accolade.GetGloryForNextUnlock')])),
    Scalar('max_points', loc('ACCOLADE_MAX_POINTS'), of(MAXED)),
    Scalar('points', join(["'Atributos sin usar: '", WHOLE_POINTS]), of(UNSPENT), context=A, lazy=True),
    NestedRows('ranks', f'{W}.GetProgressBar.GetItems',
               join(["'Rango '", num(f"Add_int32( {MARK}, '(int32)1' )"),
                     f"Select_CString(LessThan_int32( {MARK}, {RANK} ), ', alcanzado', ', sin alcanzar')"]), None,
               detail=f'Accolade.GetComplexBarRankTooltip( {MARK} )', context=(A, f'{W}.GetProgressBar'),
               visible='ComplexBarItem.IsVisible', lazy=True, numbered=False),
    Scalar('squires', join(["'Escuderos: '", f'{W}.GetAccoladeSquireQuality']), detail=f'{W}.GetAccoladeSquireQualityBreakdown'),
    Scalar('show_history', join([loc('ACCOLADE_HISTORY'), "'. Intro: abrirla'"]), action=Act(f'{W}.ToggleHistory', reread=False)),
    Scalar('retire', join([loc('RETIRE_ACCOLADE'), "': Ctrl+Intro'"]), detail="'Destruye el galardón'", context=A,
           ctrl=(Act('Accolade.DestroyAccolade', said=loc('RETIRE_ACCOLADE'), reread=False),)),
    Scalar('back', "'Volver a Caballeros. Intro'", action=Act(f'{W}.Close', reread=False, then=("OpenGameView( 'knights' )",))),
), available=f'Not({HISTORY})')
ENTRY = 'AccoladeHistoryEntry'
PAST = Category('history', loc('ACCOLADE_HISTORY'), (
    Scalar('history_title', loc('ACCOLADE_HISTORY')),
    Rows('history_rows', f'{A}.GetHistory',
         join([f'{C}.GetNameNoTooltip', "', proeza '", PROWESS, "'. Caballero aclamado desde el '",
               f'{ENTRY}.GetAcclaimedDate.GetString']), context=f'{ENTRY}.GetAcclaimedKnight', person=True),
    Scalar('history_back', "'Volver al galardón. Intro'", action=Act(f'{W}.ToggleHistory', reread=False)),
), available=HISTORY)
CATEGORIES = (MAIN, PAST)
SHEET = Sheet(
    **sheet_options(SPEC), root=W, root_widget='aac_accolade_sheet', identity=f'UIntToString({A}.GetID)',
    categories=CATEGORIES, tabs=(), fixed_count=len(CATEGORIES), notices=NOTICES, linked=True, typing=RENAMING,
    valid=f'{A}.IsValid', jumps=(
        (f"Select_CString({HISTORY}, 'historia', 'galardon')", chain([(HISTORY, "'history_title'")], "'show_history'"),
         chain([(HISTORY, "'history'")], "'accolade'")),
        (f"Select_CString({RENAMING}, 'escribiendo', 'escrito')", "'accolade_name'"),
        # Mejorar o añadir un atributo gasta un punto después del clic: la fila se relee con el dato nuevo.
        (num(of(POINTS)), get(SPEC.prefix + 'cursor'))))
VARIABLES = SHEET.variables()
MARKERS = (f'datacontext = "[{W}.GetAccolade]"', 'datamodel = "[Accolade.GetObtainedAccoladeTypes]"',
           f'onclick = "[{W}.LevelUpAccoladeType( {O}.Self )]"', f'visible = "[{UPGRADE}]"',
           f'onclick = "[{W}.OpenAttributeSelectorWindow]"', f'datamodel = "[{W}.GetTraits]"',
           f'onclick = "[Accolade.DestroyAccolade]"', f'onclick = "[{W}.ToggleHistory]"', 'datamodel = "[Accolade.GetHistory]"')


def adapt_window(source: str, session: str) -> str:
    adapted = rename_field(main_tab_sheet.adapt_dialog(source, SHEET, ROOT, MARKERS, session), W)
    block = main_tab_sheet.root_block(adapted, ROOT)
    return apply_edits(adapted, [(block.closing, block.closing, '\n' + cancel_rename(SHEET, W) + '\n')])


def build(game: Path, hud: str, session: str, bindings: dict[str, str]) -> tuple[str, dict[str, str]]:
    return main_tab_sheet.build(SHEET, SOURCE, adapt_window, game, hud, session, bindings)


def contract() -> dict[str, object]:
    return main_tab_sheet.contract(SPEC, SHEET, tab_source=None, shortcuts={
        'open': 'Intro (ficha, escribir el nombre, interacciones, añadir atributo, historia, volver)',
        'confirm': 'Ctrl+Intro (mejorar un atributo; retirar el galardón)', 'close': 'Escape (nativo)'})
