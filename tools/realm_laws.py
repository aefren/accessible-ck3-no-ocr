"""Pestaña Leyes de Mi señorío (F2, Ctrl+3), 0.6.14: docs/leyes-mi-senorio-0.6.14.md.

Orden de la ventana nativa (vbox_my_realm_laws_top y vbox_my_realm_laws_body): niveles de la autoridad de la corona
(y de la dominancia nómada, el propósito del campamento y las leyes de mandala), votos de los vasallos poderosos o del
kurultai, leyes de sucesión con su botón «Cambiar», elecciones por título, leyes provinciales, presupuesto del tesoro.
Una categoría por sección, como los títulos de la ventana.

Cada grupo de leyes es una fila con su ley vigente («Autoridad de la corona: limitada, nivel 2»). Mayús+V lee el
tooltip de la ley vigente (general_law_tooltip). En los grupos con niveles, Intro despliega los niveles (uno a la vez,
<prefijo>law_open); cada nivel dice si es el vigente, si se puede promulgar o por qué no, y Mayús+V lee pass_law_tooltip
armado con funciones (Localize pierde el contexto de GuiLaw). Ctrl+Intro promulga: GuiLaw.Enact abre en el juego una
confirmación de ley (ADD_LAW_CONFIRMATION_*) que lee la hoja game_dialog.

0.31.0 (docs/leyes-0.31.0.md): «Cambiar» abre la vista «law_change» con los dos onclick del botón nativo. CK3 1.21 retiró
«succession_law_change» y la fila no abría nada («unknown game view» en error.log). Su ventana la lee law_change_sheet. Cada
casilla dice cuántas leyes puedes elegir, la frase de los votos tiene su fila y el nivel dice cuántos hay.
"""
from __future__ import annotations

from gui_expr import INDEX, ONE, num, size
from sheet_engine import Act, Category, NestedRows, Scalar
from shortcut_diagnostics import join

PLAYER = 'GetPlayer'
G = 'GuiLawGroup'
GROUP = f'{G}.GetLawGroup'
LEVEL = f'{G}.GetCurrentLevel.GetLaw'
ADVENTURER = f'IsLandlessAdventurer({PLAYER})'
OPEN_VARIABLE = 'aac_mr_law_open'
TOP = f'{PLAYER}.GetTopLiege'
CAN_CHANGE = 'LawGroup.CanRulerChange(GetPlayer)'
HAS_OVERLORD = f'{PLAYER}.HasOverlord'
VOTE_TOOLTIP = "'Proponer heredero. Intro: proponer un heredero.'"


def flag(name: str) -> str:
    return f"{GROUP}.HasFlag('{name}')"


def either(*conditions: str) -> str:
    result = conditions[-1]
    for condition in reversed(conditions[:-1]):
        result = f'Or({condition}, {result})'
    return result


def after(text: str) -> str:
    """«. texto» si no está vacío."""
    return f"Select_CString(EqualTo_string({text}, ''), '', Concatenate('. ', {text}))"


def level_number(law: str, flags: str) -> str:
    """Nivel de la ley en su grupo, salvo en los grupos sin número (realm_law_no_number) y en el campamento."""
    return (f"Select_CString(Or({flags}, {ADVENTURER}), '', "
            f"Concatenate(', nivel ', IntToString(Add_int32({law}.GetIndexInLawGroup, {ONE}))))")


def law_tooltip(law: str) -> str:
    """general_law_tooltip: nombre, subnombre y efectos de la ley."""
    return join([f'{law}.GetNameNoTooltip', f"Select_CString({law}.HasSubName, Concatenate('. ', {law}.GetSubName), '')",
                 after(f'{law}.GetEffectDescription')])


def group_text(*tail: str) -> str:
    return join([f'{GROUP}.GetNameSingular', "': '", f'{LEVEL}.GetName', *tail])


def only_the_top(what: str) -> str:
    """«Solo el soberano, rey de X, puede cambiar …» (MY_REALM_WINDOW_LAWS_*_DESC), armado con funciones."""
    return join(["'Solo '", f"{TOP}.Custom('ES_ElLa')", "' '", f'{TOP}.GetTitleAsName', "' de '",
                 f'{TOP}.GetPrimaryTitle.GetDefinitiveName', f"' puede cambiar {what}'"])


# --- niveles de la autoridad de la corona (button_realm_law y variantes) ---
# 0.31.0: el grupo del tipo de república no se elige por niveles: la ventana pone un solo botón que abre el cambio de ley.
REPUBLIC = flag('republican_type_law')
REALM_GROUPS = either(f"And(And({flag('realm_law')}, Not({REPUBLIC})), {G}.IsAvailable)",
                      f"And(And({flag('mandala_law')}, {G}.IsAvailable), {PLAYER}.GetGovernment.IsType('mandala_government'))")
NO_NUMBER = flag('realm_law_no_number')
LAW = 'Law'
PASS_COST = f'And(GuiLaw.HasCost, Not(GuiLaw.IsEnacted))'
COST = join(["'. Coste: '", 'GuiLaw.GetShortCostString', after('GuiLaw.GetCostDescription')])
NO_ENACT = "Select_CString(EqualTo_string(GuiLaw.GetCanEnactDescription, ''), 'No se puede promulgar', GuiLaw.GetCanEnactDescription)"
LEVEL_STATE = ("Select_CString(GuiLaw.IsEnacted, ', vigente', Select_CString(GuiLaw.CanEnact, ', se puede promulgar. Ctrl+Intro: "
               "promulgar', ', no disponible'))")
LEVEL_TEXT = join(['Law.GetName', level_number('Law', NO_NUMBER), LEVEL_STATE,
                   f"Select_CString({PASS_COST}, Concatenate('. Coste: ', GuiLaw.GetShortCostString), '')"])
# pass_law_tooltip: título (PASS_LAW_TOOLTIP_TITLE), subtítulo, requisitos, efectos, efectos al promulgar y coste.
LEVEL_DETAIL = join(["Select_CString(GuiLaw.IsEnacted, Law.GetNameNoTooltip, Concatenate('Promulgar ', Law.GetNameNoTooltip))",
                     "Select_CString(Law.HasSubName, Concatenate('. ', Law.GetSubName), '')",
                     after('GuiLaw.GetCanEnactDescription'), after('Law.GetEffectDescription'),
                     after('GuiLaw.GetEnactEffectDescription'), f"Select_CString({PASS_COST}, {COST}, '')",
                     "Select_CString(GuiLaw.CanEnact, '. Ctrl+Intro: promulgar', '')"])
# Ctrl+Intro, no Intro (decisión del jugador): promulgar gasta recursos y cambia el reino. El diálogo de confirmación
# que abre el juego lo lee la hoja game_dialog; aquí solo se avisa de lo que se intenta.
ENACT = Act('GuiLaw.Enact', enabled='GuiLaw.CanEnact',
            reason=f"Select_CString(GuiLaw.IsEnacted, 'Es la ley vigente', {NO_ENACT})", reread=False,
            said="Concatenate('Promulgando ', Law.GetNameNoTooltip)")
# 0.31.0: los botones redondos de la ventana son tantos como niveles tiene el grupo.
LEVEL_COUNT = f"Select_CString(Or({NO_NUMBER}, {ADVENTURER}), '', Concatenate(' de ', {num(size(f'{G}.GetLaws'))}))"
THIS_GROUP = f"Concatenate('authority/', IntToString({INDEX}))"
OPENED = f"EqualTo_string(GetVariableSystem.Get('{OPEN_VARIABLE}'), {THIS_GROUP})"
AUTHORITY = NestedRows(
    'authority_laws', 'MyRealmWindow.GetRealmLaws',
    join([f'{LEVEL}.GetName', level_number(LEVEL, NO_NUMBER), LEVEL_COUNT,
          f"Select_CString({OPENED}, '. Intro: plegar los niveles', '. Intro: desplegar los niveles')"]), f'{G}.GetLaws',
    LEVEL_TEXT, detail=law_tooltip(LEVEL), child_detail=LEVEL_DETAIL, child_context='GuiLaw.GetLaw',
    visible=REALM_GROUPS, expanded=OPENED, numbered=False, lazy=True,
    toggle=f"GetVariableSystem.Set('{OPEN_VARIABLE}', Select_CString({OPENED}, '', {THIS_GROUP}))",
    child_ctrl=(ENACT,))


# --- votos (barras de progreso del cuerpo) ---
POWERFUL = ("And(And(GreaterThan_int32(MyRealmWindow.GetPowerfulVassalLawVoteCount, '(int32)0'), Not(IsNomad(GetPlayer))), "
            "Not(GetPlayer.GetGovernment.HasRule('deny_powerful_vassal')))")
VOTES = Scalar('votes_vassals', join(["'Aprobación de vasallos poderosos: '", 'IntToString(MyRealmWindow.GetPowerfulVassalLawApproves)',
                                      "' a favor, '", 'IntToString(MyRealmWindow.GetPowerfulVassalLawOpposes)', "' en contra, de '",
                                      'IntToString(MyRealmWindow.GetPowerfulVassalLawVoteCount)']), POWERFUL,
               "Localize('game_concept_powerful_vassal_desc')")
# La frase gris bajo la barra es texto de la ventana, no un tooltip: fila propia (0.31.0).
VOTES_NOTE = Scalar('votes_vassals_note', "Localize('MY_REALM_WINDOW_LAWS_PROGRESS_BAR_DESC')", POWERFUL)
# La ventana lo oculta sin votos; aquí solo se condiciona a ser nómada: un kurultai nulo no se consulta fuera de su contenedor.
KURULTAI_ON = 'IsNomad(GetPlayer)'
KURULTAI = Scalar('votes_kurultai', join(["'Aprobación de sucesión de kurultái: '", 'IntToString(KurultaiSuccession.GetObedientCount)',
                                          "' aprueban, '", 'IntToString(KurultaiSuccession.GetDisobedientCount)', "' se oponen, de '",
                                          'IntToString(KurultaiSuccession.GetVoteCount)']), KURULTAI_ON,
                  context='MyRealmWindow.GetKurultaiSuccession', lazy=True)
KURULTAI_NOTE = Scalar('votes_kurultai_note', "'Los personajes obedientes aceptarán al sucesor que elijas.'", KURULTAI_ON)


# --- grupos con botón «Cambiar» (widget_my_realm_law_item) ---
SUCCESSION_GROUPS = f"And({G}.IsAvailable, {either(*(flag(f) for f in ('succession_order_laws', 'succession_gender_laws', 'imperial_policy', 'church_policy')))})"
# Los dos onclick de widget_my_realm_law_item, en su orden. La ventana tiene hoja (law_change_sheet), que se anuncia sola.
CHANGE_VIEW = f"OpenGameViewData( 'law_change', {G}.Self )"
CHANGE_GROUP = "GetVariableSystem.Set( 'law_change_open_group', LawGroup.GetKey )"
# 0.31.1: antes de abrir, se vacía la petición de cierre de la ventana anterior (law_change_sheet.SHUT): si abrir una ficha la cerró
# antes de atenderla, la ventana nueva nacería con ella puesta y se cerraría sola.
CHANGE_READY = "GetVariableSystem.Set( 'aac_cg_shut', '' )"
CHANGE = Act(CHANGE_READY, enabled=CAN_CHANGE, reason=f'{G}.GetCanChangeTooltip', reread=False, then=(CHANGE_VIEW, CHANGE_GROUP))
# El número bajo la flecha de cada casilla: las leyes que puedes elegir ahora; el juego solo lo pone si puedes cambiarla.
AVAILABLE_LAWS = (f"Select_CString({CAN_CHANGE}, Concatenate('. Leyes disponibles: ', "
                  f"{num(f'{G}.GetNumberOfAvailableLaws( GetPlayer.Self )')}), '')")
CHANGE_TEXT = group_text(AVAILABLE_LAWS, f"Select_CString({CAN_CHANGE}, '. Intro: cambiar', '. No se puede cambiar')")
CHANGE_DETAIL = join([law_tooltip(LEVEL), f"Select_CString({CAN_CHANGE}, '', Concatenate('. No se puede cambiar: ', {G}.GetCanChangeTooltip))"])
SUCCESSION = NestedRows('succession_laws', 'MyRealmWindow.GetRealmLaws', CHANGE_TEXT, None, detail=CHANGE_DETAIL, context=GROUP,
                        visible=SUCCESSION_GROUPS, numbered=False, lazy=True, action=CHANGE)
# 0.31.2: sin esta condición, Abajo desde la autoridad recorría otra vez los grupos de leyes, todos ocultos: 1,7 s (4d588648).
REPUBLIC_LAW_ON = f"{PLAYER}.GetActiveLawInGroupWithFlag('republican_type_law').IsValid"
REPUBLIC_LAW = NestedRows(
    'republic_law', 'MyRealmWindow.GetRealmLaws',
    join(["GetLawGroup('republic_type').GetName", "': '", f'{LEVEL}.GetNameNoTooltip',
          f"Select_CString({CAN_CHANGE}, '. Intro: cambiar', '. No se puede cambiar')"]), None, detail=CHANGE_DETAIL, context=GROUP,
    visible=f"And(And({flag('realm_law')}, {REPUBLIC}), {G}.IsAvailable)", available=REPUBLIC_LAW_ON, numbered=False, lazy=True,
    action=Act(CHANGE_READY, enabled=CAN_CHANGE, reason=f'{G}.GetCanChangeTooltip', reread=False,
               then=(f'OpenLawChangeWindow( {G}.Self )',)))


# --- elecciones: el título primario y los títulos con leyes de sucesión propias ---
TITLES = 'MyRealmWindow.GetTitlesCanVote'
PRIMARY = f'ObjectsEqual(Title.Self, {PLAYER}.GetPrimaryTitle.Self)'
VOTE = Act("OpenGameViewData('title_election', Title.Self)", reread=False)
ELECTION = NestedRows('election_primary', TITLES, join(["'Ver elección: '", 'Title.GetNameNoTooltip', "'. Intro: abrir'"]), None,
                      detail=VOTE_TOOLTIP, context='TitleItem.GetTitle', visible=PRIMARY, available='MyRealmWindow.CanVote',
                      numbered=False, lazy=True, action=VOTE)
SPECIFIC = Scalar('election_header', "Localize('MY_REALM_WINDOW_LAWS_SPECIFIC_SUCCESSION_LAWS')", 'MyRealmWindow.CanVote')
BY_TITLE = NestedRows('election_titles', TITLES,
                      join(['Title.GetNameNoTooltip', "': '", 'Title.GetTitleLawsTooltip', "'. Intro: ver elección'"]), None,
                      detail=VOTE_TOOLTIP, context='TitleItem.GetTitle', visible=f'Not({PRIMARY})',
                      available='MyRealmWindow.CanVote', numbered=False, lazy=True, action=VOTE)


# --- leyes provinciales (administrativos) y presupuesto del tesoro ---
PROVINCIAL_ON = f'ProvincialLawCharacter({PLAYER})'
PROVINCIAL_GROUPS = f"And({G}.IsAvailable, {flag('admin_law')})"
PROVINCIAL_CHANGE = Act(CHANGE.action, enabled=f'And(Not({HAS_OVERLORD}), {CAN_CHANGE})',
                        reason=f"Select_CString({HAS_OVERLORD}, {only_the_top('las leyes provinciales')}, {G}.GetCanChangeTooltip)",
                        reread=False, then=CHANGE.then)
PROVINCIAL_DETAIL = join([law_tooltip(LEVEL), f"Select_CString({HAS_OVERLORD}, Concatenate('. ', {only_the_top('las leyes provinciales')}), '')"])
PROVINCIAL_TEXT = group_text(AVAILABLE_LAWS, f"Select_CString(And(Not({HAS_OVERLORD}), {CAN_CHANGE}), '. Intro: cambiar', '. No se puede cambiar')")
PROVINCIAL_NOTE = Scalar('provincial_note', only_the_top('las leyes provinciales'), PROVINCIAL_ON)
PROVINCIAL = NestedRows('provincial_laws', 'MyRealmWindow.GetRealmLaws', PROVINCIAL_TEXT, None, detail=PROVINCIAL_DETAIL,
                        context=GROUP, visible=PROVINCIAL_GROUPS, numbered=False, lazy=True, action=PROVINCIAL_CHANGE)

BUDGET_LAWS_ON = f'And({PLAYER}.HasTreasury, MyRealmWindow.HasBudgetLaws)'
BUDGET_GROUPS = f"And({G}.IsAvailable, {flag('treasury_budget_law')})"
BUDGET_DETAIL = join([law_tooltip(LEVEL), f"Select_CString({HAS_OVERLORD}, Concatenate('. ', {only_the_top('las leyes de presupuesto del tesoro')}), '')"])
BUDGET = NestedRows('budget_laws', 'MyRealmWindow.GetRealmLaws', group_text(), None, detail=BUDGET_DETAIL, visible=BUDGET_GROUPS,
                    available=BUDGET_LAWS_ON, numbered=False, lazy=True)
# 0.31.0: CK3 1.21 cambió la condición del botón (antes, ser independiente).
MANAGE_ON = (f"And3({PLAYER}.IsRealmTreasuryBudgetController, {PLAYER}.HasTreasury, "
             f"Not({PLAYER}.GetGovernment.HasGovernmentFlag('government_is_ecclesiastical')))")
# El botón primario de treasury_budget_change hereda Intro (confirm) y está habilitado con CanEnact: con F2 aún con el foco, una
# segunda pulsación podría cambiar el presupuesto sin que el jugador lo sepa. Mientras la ventana no tenga hoja, solo se anuncia.
MANAGE = Scalar('budget_manage', "'Gestionar presupuesto del tesoro. Su ventana aún no tiene lectura'", MANAGE_ON)

CATEGORIES = (
    Category('laws_realm', "Localize('MY_REALM_WINDOW_LAWS_REALM_LAWS')", (AUTHORITY, REPUBLIC_LAW, VOTES, VOTES_NOTE, KURULTAI, KURULTAI_NOTE),
             empty="'Sin leyes del señorío.'", tab='laws'),
    Category('laws_succession', "'Leyes de sucesión'", (SUCCESSION, ELECTION, SPECIFIC, BY_TITLE),
             empty="'Sin leyes de sucesión.'", tab='laws'),
    Category('laws_provincial', "Localize('MY_REALM_WINDOW_LAWS_PROVINCIAL_LAWS')", (PROVINCIAL_NOTE, PROVINCIAL),
             PROVINCIAL_ON, empty="'Sin leyes provinciales.'", tab='laws'),
    Category('laws_budget', "Localize('MY_REALM_WINDOW_LAWS_TREASURY_BUDGET_LAWS')", (BUDGET, MANAGE),
             f'Or({BUDGET_LAWS_ON}, {MANAGE_ON})', empty="'Sin leyes de presupuesto.'", tab='laws'),
)
VARIABLES = (OPEN_VARIABLE,)
