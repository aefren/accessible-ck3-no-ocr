"""Pestaña Prisioneros de la Corte (F6, Ctrl+3; 0.29.0).

Pedido del jugador con una captura de la pestaña («Se debe mostrar todo lo que se ve, y se debe acceder a todas las opciones
disponibles»). Hasta 0.28.1 cada prisionero decía solo su nombre, su prisión y el tiempo.

La ventana tiene dos diseños (MAX_PRISONER_COUNT_GRID, 4 prisioneros):

- Hasta cuatro, tarjetas: iconos del retrato, corona si tiene tierras, opinión, nombre, prisión, tiempo y cuatro botones.
- Con más, la lista del buscador (edad, habilidades, casa, rasgos, reclamaciones, rito y cultura), la casilla que lo aparta de las
  acciones masivas y los mismos botones, con orden, filtros y recuento.

Cada prisionero es su nombre y, debajo, lo demás: Arriba y Abajo lo recorren y Ctrl+Arriba y Ctrl+Abajo saltan de nombre a nombre.
Rescatar, liberar y ejecutar van con Ctrl+Intro: son los OnClick nativos y no se ha visto si preguntan antes de actuar.
"""
from __future__ import annotations

import character_list
import courtier_item as card
from gui_expr import INDEX, ZERO, any_of, num, size, years
from proposal_parts import HISTORICAL
from sheet_engine import Act, NestedRows, RowAction, Scalar
from shortcut_diagnostics import get, join, set_value

MODEL = 'CourtWindow.GetPrisoners'
LIST = f'{MODEL}.GetList'
TOTAL, SHOWN = f'{MODEL}.GetTotalNumber', f'{MODEL}.NumberOfShownCharacters'
# El diseño de lista, con la misma condición que la ventana.
BIG = f"GreaterThan_int32({TOTAL}, GetDefine('NGui', 'MAX_PRISONER_COUNT_GRID'))"
KEY, TRAIT_PREFIX = 'prisoner_rows', 'aac_ct_pr'
ITEM = card.ITEM
HELD = 'And(Character.IsAlive, Character.IsImprisoned)'
NO_CHILDREN = "GetNullCharacterDataModel('(int32)0')"
FILTERS = ('adult_filter', 'ruler_filter', 'claim_filter', 'religion_filter', 'culture_filter', 'trait_filter', 'hook_filter',
           'married_filter', 'gender_filter', 'health_filter', 'inspiration_filter', 'tutor_filter', 'dynasty_filter')
# Iconos de portrait_status_icons que no están en las tarjetas de cortesano (además de card.MORE_STATUS).
ICONS = (("', fuera de casa'", 'And(Not(Character.IsTraveling), Character.IsAwayFromHome)', "'Está fuera de casa.'"),
         ("', tu señor'", 'And(ObjectsEqual(GetPlayer.GetLiege, Character.Self), Not(GetPlayer.IsIndependentRuler))', "'Es tu señor.'"),
         ("', tu hijo favorito'", 'Character.IsFavoriteChildOf(GetPlayer)', "Localize('SUCCESSION_IS_FAVORITE_CHILD_TT')"))
# «encarcelado» ya lo dice el tipo de prisión; los de amigo, rival o amante se oyen en la relación.
SKIP = ('encarcelado',)


def name_line() -> str:
    """«Paltoi, In House Arrest, Imprisoned for 2 days, opinion -25, landed»."""
    relation = 'Character.GetRelationToString(GetPlayer)'
    return join([
        'Character.GetUINameNoTooltip', card.when(BIG, "', '", years('Character.GetAge')), card.dead(),
        card.when('Character.IsImprisoned', "', '", f"{ITEM}.GetText('tooltip')"),
        card.when(HELD, "', '", f"{ITEM}.GetText('imprisoned_time')"),
        card.when(f"Not(EqualTo_string({relation}, ''))", "', '", relation),
        *card.portrait(SKIP), *card.labels(card.MORE_STATUS), *(card.when(shown, label) for label, shown, _ in ICONS),
        card.when(HISTORICAL, "', personaje histórico'")])


def name_detail() -> str:
    return join([*card.portrait_detail(), *card.tooltips((*card.MORE_STATUS, *ICONS)), card.when(HISTORICAL, "'. '", "'Personaje histórico.'")])


def button(key: str) -> RowAction:
    """Un botón redondo de la tarjeta: «Release Paltoi», con la palabra de la confirmación de la acción masiva.

    Lleva el nombre porque Arriba entra en los botones del preso anterior sin pasar por su nombre, y una ejecución no se deshace.
    """
    enabled, tooltip = f"{ITEM}.GetBool('can_{key}')", f"{ITEM}.GetText('{key}_tooltip')"
    label = join([f"Localize('MASS_PRISONER_ACTION_{key.upper()}_ACCEPT')", "' '", 'Character.GetUINameNoTooltip'])
    return RowAction(
        key, join([label, f"Select_CString({enabled}, '. Ctrl+Intro', ', no disponible')"]),
        ctrl=(Act(f"{ITEM}.OnClick('{key}')", enabled=enabled, reason=tooltip, said=label),), visible=HELD, detail=tooltip)


LOCKED = f"{ITEM}.GetBool('is_mass_action_locked')"
OUT, IN = "'Fuera de las acciones masivas'", "'Dentro de las acciones masivas'"
HOUSE = card.house_line(TRAIT_PREFIX)
ACTIONS = (
    RowAction('skills', card.line_two(), detail=card.detail_two(), person='Character', visible=BIG),
    RowAction('house', HOUSE.text, detail=HOUSE.detail, person='Character', visible=f'And({BIG}, Character.HasDynasty)', lazy=True,
              ready=HOUSE.settled),
    RowAction('lowborn', HOUSE.lowborn, detail=HOUSE.lowborn_detail, person='Character',
              visible=f'And({BIG}, Not(Character.HasDynasty))', lazy=True, ready=HOUSE.settled),
    RowAction('lock', join([f'Select_CString({LOCKED}, {OUT}, {IN})', "'. Intro: cambiar'"]),
              intro=Act(f"{ITEM}.OnClick('mass_action_lock')", said=f'Select_CString({LOCKED}, {IN}, {OUT})'),
              visible=BIG, detail=f"{ITEM}.GetText('mass_action_lock_tooltip')"),
    button('ransom'), button('release'), button('execute'),
    RowAction('interactions', join(["Localize('PRISON_INTERACTIONS_BUTTON_TOOLTIP')", "'. Intro'"]),
              intro=Act("ToggleFilteredCharacterInteractionMenu(Character.Self, 'interaction_category_prison')", reread=False),
              visible=HELD),
)
HOUSE_LINES = tuple(n for n, action in enumerate(ACTIONS) if action.key in ('house', 'lowborn'))


# Quién ocupa la fila del cursor: posición, número de presos e identidad, anotados al llegar a ella.
AT = tuple(f'aac_ct_prisoner_{n}' for n in ('row', 'count', 'id', 'moved'))
IDENTITY = 'UIntToString(Character.GetID)'


def _note(go: str, position: str) -> str:
    return chr(10).join(set_value(var, f'Select_CString({go}, {value}, {get(var)})')
                        for var, value in zip(AT, (position, num(size(LIST)), IDENTITY)))


def _on_name(sheet, focused: str) -> str:
    """Al llegar al nombre se anota quién es. _show no vuelve a correr si otro preso ocupa la fila con el cursor quieto."""
    note = _note(focused, num(INDEX))
    return f'''state = {{ name = _show duration = 0.01 {note} }}
            state = {{ name = {sheet.p}{KEY}_noted trigger_on_create = yes duration = 0.01 {note} }}'''


def _inside(sheet) -> str:
    """Los rasgos, con el cursor en la línea de la casa, y el aviso de que la fila es ahora de otro preso.

    El cursor es una posición. Si la lista cambia de orden con el mismo número de presos (con otro número salta `jump`), la tecla
    actuaría sobre alguien que no se ha leído: el cursor vuelve al nombre, que se lee.
    """
    position = get(sheet.v(KEY + '_g'))
    here = join([f"'{KEY}/'", position])
    lines = [sheet.cursor_is(f"Concatenate({here}, '/a{n}')") for n in range(len(ACTIONS))]
    inside = f'And({sheet.live}, {any_of(lines)})'
    row, count, identity, moved = AT
    known = f"And(EqualTo_string({get(identity)}, {IDENTITY}), EqualTo_string({get(row)}, {position}))"
    other = (f"And(And({inside}, Not(EqualTo_string({get(identity)}, {IDENTITY}))), "
             f"And(EqualTo_string({get(row)}, {position}), EqualTo_string({get(count)}, {num(size(LIST))})))")
    go = f"GetVariableSystem.HasValue('{moved}', 'yes')"
    back = ((sheet.v('cursor'), here), (sheet.v('detail'), "''"), (sheet.v('sig'), "''"))
    statements = chr(10).join([set_value(moved, f"Select_CString({other}, 'yes', '')"),
                               *(set_value(var, f'Select_CString({go}, {value}, {get(var)})') for var, value in back), _note(inside, position)])
    return f'''{HOUSE.reader(f'And({sheet.live}, {any_of([lines[n] for n in HOUSE_LINES])})')}
            widget = {{ size = {{ 1 1 }} alwaystransparent = yes visible = "[And({inside}, Not({known}))]"
                state = {{ name = _show duration = 0.01 {statements} }}
                state = {{ name = {sheet.p}{KEY}_who trigger_on_create = yes duration = 0.01 {statements} }}
            }}'''


ROWS = NestedRows(KEY, LIST, name_line(), NO_CHILDREN, detail=name_detail(), context=character_list.ROW_CONTEXT, person=True,
                  actions=ACTIONS, numbered=False, leaps=True, unfolded=_inside, focused_unfolded=_on_name)


# Las teclas del juego para cada acción masiva, en el orden de sus botones.
MASS_KEYS = ("'. Ctrl+Intro o Alt+1'", "'. Ctrl+Intro o Alt+2'", "'. Ctrl+Intro o Alt+3'")


def mass(key: str, label: str, number: int) -> Scalar:
    """Una acción masiva: su nombre, sus teclas y, en Mayús+V, el tooltip del botón (a quién afecta o qué falta)."""
    enabled, tooltip = f"CourtWindow.CanDoMassPrisonerAction('{key}')", f"CourtWindow.GetMassPrisonerActionTooltip('{key}')"
    return Scalar(
        f'mass_{key}', join([f"Localize('{label}')", f"Select_CString({enabled}, {MASS_KEYS[number - 1]}, ', no disponible')"]),
        f'GreaterThan_int32({TOTAL}, {ZERO})', tooltip,
        ctrl=(Act(f"CourtWindow.MassPrisonerAction('{key}')", enabled=enabled, reason=tooltip, said=f"Localize('{label}')"),))


NO_MATCH = Scalar('prisoners_no_match', "Localize('NO_CHARACTERS_TO_SELECT')",
                  f'And({BIG}, And(Not({MODEL}.IsBuildingList), IsDataModelEmpty({LIST})))')
COUNT = Scalar('prisoners_count', join([
    "Localize('INTRIGUE_WINDOW_PRISONERS')", "': '",
    f"Select_CString(LessThan_int32({SHOWN}, {TOTAL}), Concatenate({num(SHOWN)}, ' de '), '')", num(TOTAL),
    f"Select_CString({MODEL}.IsAllDefault, '', Concatenate('. ', Localize('CHARACTER_FINDER_FILTER_SET')))"]), BIG)
VARIABLES = HOUSE.variables + AT


def jump(prefix: str) -> tuple[str, str, str]:
    """Al entrar o salir un preso, su fila ya no es la misma: el cursor vuelve al principio y se dice la pestaña.

    Sin esto, tras liberar al único prisionero el cursor quedaba en una fila que no existe y las flechas callaban; y con varios, la
    tecla habría actuado sobre otra persona sin haberla leído.
    Mientras la ventana rehace la lista (IsBuildingList) no se mira: pasaría por cero sin que nadie haya salido.
    """
    count = f"Select_CString({MODEL}.IsBuildingList, {get(prefix + 'jump0')}, {num(size(LIST))})"
    return count, get(f'{prefix}first_prisoners'), "'prisoners'"


def jump_unless(prefix: str) -> str:
    """Solo desde la lista, o desde sus filtros si la ventana los acaba de quitar (ya no hay más de cuatro)."""
    here, filters = (f"GetVariableSystem.HasValue('{prefix}cat', '{c}')" for c in ('prisoners', 'prisoners_sort'))
    return f'Not(Or({here}, And({filters}, Not({BIG}))))'


# Lo que se repite de los dos diseños de window_court.gui.
MARKERS = (
    "GetDefine( 'NGui', 'MAX_PRISONER_COUNT_GRID' )", 'widget_character_list_item_finder = {', 'portrait_status_icons = {}',
    'portrait_opinion = {}', 'coa_realm_tiny_crown = {', "onclick = \"[CharacterListItem.OnClick('mass_action_lock')]\"",
    "checked = \"[CharacterListItem.GetBool('is_mass_action_locked')]\"",
    *(f"onclick = \"[CharacterListItem.OnClick('{key}')]\"" for key in ('ransom', 'release', 'execute')),
    *(f"enabled = \"[CharacterListItem.GetBool('can_{key}')]\"" for key in ('ransom', 'release', 'execute')),
    *(f"enabled = \"[CourtWindow.CanDoMassPrisonerAction('{key}')]\"" for key in ('ransom', 'release', 'execute')),
    "onclick = \"[ToggleFilteredCharacterInteractionMenu(Character.Self, 'interaction_category_prison')]\"",
    'visible = "[And( CharacterListItem.GetCharacter.IsAlive, CharacterListItem.GetCharacter.IsImprisoned )]"')
