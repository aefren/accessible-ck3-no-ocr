"""Filtros y botones de habilidades de CharacterSelectionList, reutilizables (0.5.9).

SortBySkill y RevertSortOrder ordenan. Cada opción de filtro usa su propio
OnClick e IsSelected (contratos data_types), sin invocar el evento del desplegable.
"""
from __future__ import annotations

from gui_expr import tick
from gui_source import apply_edits, parse
from pause_save_sheet import span
from sheet_engine import Act, NestedRows, Scalar
from shortcut_diagnostics import get, join, set_value


def sorting(model: str, criterion: str | None = None, tag: str = '') -> tuple[Scalar, ...]:
    """Orden de la lista. Con «criterion» (0.18.0, el buscador), la variable donde un espejo deja el criterio de «Ordenar por», y
    el sentido del orden, que la ventana dice en el tooltip de su botón (CHARACTER_SORT_BY). 0.29.0: «tag» distingue las claves
    cuando una hoja tiene dos listas con filtros (cortesanos y prisioneros)."""
    if criterion:
        way = "Select_CString(CharacterSelectionList.GetSortOrder, 'ascendente', 'descendente')"
        other = "Select_CString(CharacterSelectionList.GetSortOrder, 'descendente', 'ascendente')"
        rows = [Scalar(tag + 'sort_by', join(["'Ordenado por: '", get(criterion)]), f"Not(EqualTo_string({get(criterion)}, ''))",
                       "'Este criterio solo se cambia con el ratón. Con el teclado puedes ordenar por una habilidad'"),
                Scalar(tag + 'sort_reverse', join(["'Orden '", way, "'. Intro: invertir'"]), context=model,
                       action=Act('CharacterSelectionList.RevertSortOrder', said=join(["'Orden '", other])))]
    else:
        rows = [Scalar(tag + 'sort_reverse', "'Invertir orden. Intro'", context=model, action=Act('CharacterSelectionList.RevertSortOrder'))]
    for i, key in enumerate(('diplomacy', 'martial', 'stewardship', 'intrigue', 'learning')):
        rows.append(Scalar(tag + 'sort_' + key,
                           join(["'Ordenar por '", f"Localize('game_concept_{key}')",
                                 f"Select_CString(CharacterSelectionList.IsSortingBySkill('(int32){i}'), ', activo', '')"]),
                           context=model, action=Act(f"CharacterSelectionList.SortBySkill('(int32){i}')")))
    return tuple(rows)


RESET = Act('CharacterSelectionList.OnResetFilters', said="'Filtros restablecidos.'")


def reset_filters(model: str, tag: str = '') -> Scalar:
    return Scalar(tag + 'reset_filters',
                  join(["Localize('CHARACTER_RESET_FILTERS')", "'. Restablecer filtros. Intro. También X'"]),
                  context=model, action=RESET)


def reset_key(model: str) -> tuple[str, Act]:
    """X restablece los filtros desde cualquier elemento de la categoría (0.6.10)."""
    return model, RESET


def open_variable(prefix: str) -> str:
    return f'{prefix}filter_open'


def filters(model: str, keys: tuple[str, ...], prefix: str, tag: str = '') -> tuple[NestedRows, ...]:
    """Una fila por filtro con su valor («Cultura: francesa»); Intro despliega sus opciones (0.6.10).

    Solo hay un filtro desplegado a la vez (variable <prefix>filter_open). Al elegir una opción se pliega,
    el cursor vuelve a la fila del filtro y se anuncia «Cultura: francesa»: el valor del espejo del padre se
    actualiza un pulso después del callback nativo, por eso el aviso usa el nombre de la opción pulsada.
    """
    opened = open_variable(prefix)
    result = []
    for key in keys:
        row = f'{tag}filter_{key}/0'
        marked = f"GetVariableSystem.HasValue('{opened}', '{tag}{key}')"
        said = join(['CharacterListFilter.GetName', "': '", 'CharacterListFilterOption.GetName'])
        signature = join([get('aac_generation'), "'/'", f"'{row}'", "'/'", get(prefix + 'detail')])
        back = (f"GetVariableSystem.Set('{opened}', '')", f"GetVariableSystem.Set('{prefix}cursor', '{row}')",
                f"GetVariableSystem.Set('{prefix}sig', {signature})")
        result.append(NestedRows(
            f'{tag}filter_{key}', "GetNullCharacterDataModel('(int32)1')",
            'CharacterListFilter.GetName', 'CharacterListFilter.GetOptions',
            join(['CharacterListFilterOption.GetName',
                  "Select_CString(CharacterListFilterOption.IsSelected, ', seleccionado', '')"]),
            context=(model, f"CharacterSelectionList.GetFilter('{key}')"),
            child_detail='CharacterListFilterOption.GetDescription',
            child_action=Act('CharacterListFilterOption.OnClick', enabled='Not(CharacterListFilterOption.IsSelected)',
                             reason="'Ya está seleccionado.'", said=said, then=back),
            numbered=False, expanded=marked,
            toggle=f"GetVariableSystem.Set('{opened}', Select_CString({marked}, '', '{tag}{key}'))",
            current=('CharacterListFilterOption.IsSelected', 'CharacterListFilterOption.GetName'),
        ))
    return tuple(result)


def once(source: str, old: str, new: str) -> str:
    if source.count(old) != 1:
        raise ValueError(f'Texto nativo no único: {old}')
    return source.replace(old, new)


def sort_dropdown(lists: str, kind: str, group: str, criterion: str) -> str:
    """Copia de «Ordenar por» (tipo «kind») que deja su criterio en «criterion»: solo su elemento activo lo sabe (CharacterListSortItem).

    Conserva el nombre sort_options, por el que el juego lo llena (la ventana puede darle otro al usarla). No hay función que
    elija un criterio. 0.18.0 en el buscador; 0.24.0 también en la Corte.
    """
    start, end = span(lists, 'type dropdown_sort_characterlist = dropDown {')
    own = once(lists[start:end], 'type dropdown_sort_characterlist = dropDown {', f'type {kind} = dropDown {{')
    if 'name = "sort_options"' not in own or own.count('text = "[CharacterListSortItem.GetName]"') != 2:
        raise ValueError('Desplegable de orden no reconocido.')
    active = parse(own).children[0]
    active = next(b for b in active.children if b.kind == 'active_item').children[0]
    mirror = tick(criterion, set_value(criterion, 'CharacterListSortItem.GetName'), '0.25')
    own = apply_edits(own, [(active.closing, active.closing, f'''
        widget = {{ name = {criterion} size = {{ 1 1 }} alwaystransparent = yes
            {mirror}
        }}
''')])
    return f'types {group} {{\n\t{own}\n}}\n'
