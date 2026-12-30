"""Situaciones (tecla 0, window_situation_list) con el motor de hojas (0.3.7, lectura).

La ventana tiene tres pestañas nativas que son vistas distintas del juego (OpenGameView 'situations', 'legends',
'epidemics'): esta hoja lee la primera. Ctrl+2 abre Leyendas y Ctrl+3 Pestes, cada una con su hoja (legends_sheet desde
0.26.0, epidemics_sheet desde 0.7.4), que dice su nombre al abrirse.

0.26.0 (captura del jugador, 31 de diciembre de 2026): la pantalla decía «No te has involucrado en una situación, contienda ni
historia» y la hoja leía «Mayor (2)…». El juego separa «Tus situaciones» y «Otras situaciones» con dos pestañas internas
(PdxGuiTabs, Alt+1 y Alt+2) y la hoja las juntaba. Ahora son sus pestañas: se abre en la que enseña el juego, con las mismas
condiciones de visibilidad, el mismo título con su recuento (GetGroupTitle recibe la pestaña) y el mismo texto si no hay nada.
La última fila de cada una cambia a la otra con Intro.

Grupos de situaciones (SituationGroupItem) plegables con Intro, con el plegado propio por posición de F8 (aac_sl_fold_N,
común a las dos pestañas, como el del juego). Cada elemento es una historia en curso (StoryCycle: nombre; Mayús+V, su
descripción), una situación (nombre y fase actual; Intro abre su ventana, situation_sheet) o una lucha (nombre y fase; Intro
abre su ventana, aún sin lectura). Ctrl+Intro es el botón del ojo: muestra u oculta el atajo de esa situación en la interfaz.
Decisión del jugador (12 de octubre de 2026): lista y ventana de cada situación. De una historia faltan sus modificadores,
contadores y decisiones.
"""
from __future__ import annotations

from pathlib import Path

import campaign_sheets
import main_tab_sheet
from gui_expr import INDEX
from sheet_engine import Act, Category, NestedRows, Scalar, Sheet, Tab, Variant, sheet_options
from shortcut_diagnostics import join

SPEC = campaign_sheets.spec('situations')
SOURCE = 'game/gui/window_situation_list.gui'
ROOT = 'window_situation_list'
NOTICES = ('', 'open', 'category', 'tab', 'native', 'nativekey')
L = 'SituationListWindow'
ITEM = 'SituationItem'
STORY = f'{ITEM}.GetStoryCycle'
FOLDS = 16
FOLD = f"Concatenate('aac_sl_fold_', IntToString({INDEX}))"
GROUP = 'SituationGroupItem'
YOURS, OTHERS = "PdxGuiTabs.IsTabSet( 'your' )", "PdxGuiTabs.IsTabSet( 'other' )"
TABS = (Tab('your', YOURS, "Localize('situation_tab_your')"), Tab('other', OTHERS, "Localize('situation_tab_other')"))
# vbox_situation_group_foldout: el título y el recuento son los de la pestaña visible. Run 7cfbfa4b: sin separarlas, el título
# contaba solo en las que participas («Mayor (0)») y la hoja ponía su propio recuento.
GROUP_TITLE = f'{GROUP}.GetGroupTitle( {YOURS} )'
GROUP_SHOWN = (f"And(Not(IsDataModelEmpty({GROUP}.GetItems)), "
               f"GreaterThan_int32({GROUP}.GetNumInvolvedItems( {YOURS} ), '(int32)0'))")


def entry(kind: str, phase: str, desc: str, action: Act) -> Variant:
    """Una situación o una lucha, en su propio contexto: nombre, fase actual y el botón del ojo (button_situation_visibility_toggle)."""
    def pinned(priority: str) -> str:
        return f"Is{kind}Priority({kind}.Self, '{priority}')"

    def pin(priority: str, to: str, said: str) -> Act:
        return Act(f"PostCommand(Pin{kind}({kind}.Self, '{to}'))", enabled=pinned(priority), said=join([f"'{said}'", f'{kind}.GetNameNoTooltip']))
    return Variant(f'{ITEM}.Is{kind}',
                   join([f'{kind}.GetNameNoTooltip', "', fase actual: '", phase,
                         f"Select_CString({pinned('visible')}, ', atajo visible', ', atajo oculto')"]),
                   join([desc, "'. Ctrl+Intro: mostrar u ocultar su atajo'"]), action,
                   ctrl=(pin('visible', 'hidden', 'Atajo oculto: '), pin('hidden', 'visible', 'Atajo visible: ')),
                   context=f'{ITEM}.Get{kind}')


SITUATION = entry('Situation', 'Situation.GetTopCurrentPhase.GetName', 'Situation.GetDesc',
                  Act('ToggleGameViewData(Situation.GetWindowName, Situation.GetID)', reread=False))
STRUGGLE = entry('Struggle', 'Struggle.GetCurrentPhase.GetName', 'Struggle.GetSummary',
                 Act("ToggleGameViewData('struggle', Struggle.GetID)", said="'Ventana de la lucha: lectura pendiente.'"))
CHILDREN = (Variant(f'{ITEM}.IsStoryCycle', f'{STORY}.GetName', f'{STORY}.GetDesc'), SITUATION, STRUGGLE)


def groups(tab: str, child_visible: str) -> NestedRows:
    return NestedRows(
        f'{tab}_groups', f'{L}.GetSituationGroupItems', GROUP_TITLE, f'{GROUP}.GetItems', visible=GROUP_SHOWN, child_visible=child_visible,
        expanded=f'Not(GetVariableSystem.Exists({FOLD}))', toggle=f'GetVariableSystem.Toggle({FOLD})', numbered=False,
        child_variants=CHILDREN)


def switch(tab: str, to: str, key: str) -> Scalar:
    """La otra pestaña interna, como fila: el botón y su atajo nativo (SubTabShortcut, Alt+N)."""
    return Scalar(f'{tab}_switch', join([f"Localize('situation_tab_{to}')", f"'. Intro o Alt+{key}: cambiar a esta pestaña'"]),
                  action=Act(f"PdxGuiTabs.SetTabByKey( '{to}' )", reread=False))


def about(tab: str) -> Scalar:
    return Scalar(f'{tab}_about', "Localize('SITUATION_LIST_WINDOW_HEADER_DESC')")


CATEGORIES = (
    Category('your', TABS[0].label, (
        Scalar('your_none', "Localize('SITUATION_LIST_NO_SITUATIONS')", f'And(Not({L}.HasAnyInvolvedSituationGroups), {YOURS})'),
        groups('your', f'Or({ITEM}.IsStoryCycle, {ITEM}.IsParticipant)'), about('your'), switch('your', 'other', '2')), tab='your'),
    Category('other', TABS[1].label, (
        groups('other', f'Not(Or({ITEM}.IsStoryCycle, {ITEM}.IsParticipant))'), about('other'), switch('other', 'your', '1')), tab='other'),
)
SHEET = Sheet(
    **sheet_options(SPEC), root=L, root_widget='aac_situations_sheet', identity='UIntToString(GetPlayer.GetID)',
    categories=CATEGORIES, tabs=TABS, fixed_count=0, notices=NOTICES)
VARIABLES = SHEET.variables() + tuple(f'aac_sl_fold_{n}' for n in range(FOLDS))
MARKERS = (f'datamodel = "[{L}.GetSituationGroupItems]"', f'datamodel = "[{GROUP}.GetItems]"',
           f'datacontext = "[{ITEM}.GetStoryCycle]"', f'datacontext = "[{ITEM}.GetSituation]"',
           f'datacontext = "[{ITEM}.GetStruggle]"', 'onclick = "[ToggleGameViewData( Situation.GetWindowName, Situation.GetID )]"',
           "onclick = \"[ToggleGameViewData( 'struggle', Struggle.GetID )]\"", "onclick = \"[OpenGameView( 'legends' )]\"",
           "onclick = \"[OpenGameView( 'epidemics' )]\"", 'oncreate = "[BindTabsContext]"',
           "oncreate = \"[PdxGuiTabs.AddTab( 'your' )]\"", "oncreate = \"[PdxGuiTabs.AddTab( 'other' )]\"",
           f'text = "[{GROUP_TITLE}]"', f"visible = \"[And( Not( {L}.HasAnyInvolvedSituationGroups ), {YOURS} )]\"",
           f"visible = \"[And( Not( IsDataModelEmpty( {GROUP}.GetItems ) ), GreaterThan_int32( {GROUP}.GetNumInvolvedItems( {YOURS} ), '(int32)0' ) )]\"",
           f"visible = \"[Or( And( {ITEM}.IsParticipant, {YOURS} ), And( Not( {ITEM}.IsParticipant ), {OTHERS} ) )]\"",
           f"visible = \"[And( {ITEM}.IsStoryCycle, Not( {OTHERS} ) )]\"",
           "onclick = \"[PostCommand( PinSituation( Situation.Self, 'hidden') )]\"",
           "onclick = \"[PostCommand( PinStruggle( Struggle.Self, 'visible' ) )]\"", 'text = "SITUATION_LIST_WINDOW_HEADER_DESC"')


def adapt_window(source: str, session: str) -> str:
    return main_tab_sheet.adapt_root(source, SHEET, ROOT, MARKERS, session)


def build(game: Path, hud: str, session: str, bindings: dict[str, str]) -> tuple[str, dict[str, str]]:
    return main_tab_sheet.build(SHEET, SOURCE, adapt_window, game, hud, session, bindings)


def contract() -> dict[str, object]:
    return main_tab_sheet.contract(SPEC, SHEET, tab_source='PdxGuiTabs.IsTabSet',
                                   shortcuts={'open': 'Intro (grupo: desplegar; situación: abrir su ventana)',
                                              'pin': 'Ctrl+Intro (mostrar u ocultar el atajo de la situación)',
                                              'subtabs': 'Alt+1 y Alt+2 (nativo): tus situaciones y otras',
                                              'tabs': 'Ctrl+2 (Leyendas) y Ctrl+3 (Pestes), nativo; cada una con su hoja'})
