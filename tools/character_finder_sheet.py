"""Buscador de personajes (tecla C, character_finder_window) con el motor de hojas (0.17.0, AACFI1).

La primera categoría lleva el recuento, la búsqueda por texto, sus coincidencias y los personajes; la segunda, orden y filtros.
Intro abre la ficha y Mayús+Intro el menú de interacciones, como el retrato de la fila nativa. 0.18.0: cada personaje ocupa tres
líneas (courtier_item): nombre y estado; habilidades; casa, rasgos, reclamaciones, rito y cultura. Ctrl+Arriba y Ctrl+Abajo
saltan de nombre a nombre (NestedRows.leaps).

**Tope de resultados.** El juego busca entre miles de personajes y recicla las filas que se ven (fixedgridbox). La hoja crea los
widgets de cada fila, así que lee solo los LIMIT primeros en el orden elegido y dice cuántos hay: para llegar a los demás se
busca o se filtra.

**Texto.** El panel de filtros es un tipo común (window_character_filter). El buscador usa su propia copia (PANEL), con el campo
visible solo mientras se escribe: toma el foco al verse y, si no, se quedaría con el teclado al abrirse el panel. Escribir no
filtra: el juego propone coincidencias (nombre, casa, rasgo, cultura, fe…) y se elige una, con las tres acciones del botón nativo.
0.17.1 (sesión del 29 de diciembre de 2026): al salir del campo el juego llama a FinishEdit, que solo vacía las coincidencias
(ck3.exe 1.21.2, 0x141A844A0). Con ratón se eligen antes; con teclado se perdían siempre. La copia no la llama: se vacían con
ClearPattern al empezar otra búsqueda, al elegir y al cerrar, y con FinishEdit al volver a abrir.
0.17.2: con texto en el campo la fila lo avisa y la compañera pone el texto escrito (keyboard_trace.TypedSearch).
En la copia, Escape no cierra el panel (nadie lo oiría), sino el buscador.
Sin lectura: filtros guardados (elegir uno solo es posible con el evento del desplegable, SelectPresetIndex: sin él, guardarlos o
borrarlos no sirve con el teclado) y los iconos de bando de tres situaciones (ciclo dinástico, güelfos y gibelinos).
"""
from __future__ import annotations

from pathlib import Path

import campaign_sheets
import character_list_controls as controls
import courtier_item
import main_tab_sheet
from gui_expr import num, tick
from gui_source import apply_edits, parse
from pause_save_sheet import span
from sheet_engine import Act, Category, Rows, Scalar, Sheet, Variant, sheet_options
from shortcut_diagnostics import get, join, set_value

SPEC = campaign_sheets.spec('character_finder')
SOURCE = 'game/gui/window_character_finder.gui'
FILTERS = 'game/gui/window_character_filter.gui'
PANEL = 'aac_finder_filter'
ROOT = 'character_finder_window'
NOTICES = ('', 'open', 'category', 'native', 'nativekey')
W = 'CharacterFinderWindow'
LIST = f'{W}.GetCharacterList'
LISTS = 'game/gui/shared/lists.gui'
SORT = 'aac_finder_sort'
LIMIT = 100   # el mismo número está en la frase del recuento
EDIT, FIN, WAIT, RESULT = 'aac_fi_edit', 'aac_fi_fin', 'aac_fi_wait', 'aac_fi_result'
RELATION, CRITERION = 'aac_fi_relation', 'aac_fi_criterion'   # espejos: filtro Relación y «Ordenar por»
EDITING = f"GetVariableSystem.HasValue('{EDIT}', 'yes')"
END = f"GetVariableSystem.Set('{FIN}', 'end')"
MATCHES = f"DataModelFirst({LIST}.GetMatchedPatterns, '(int32)30')"
HAS_MATCHES = f'DataModelHasItems({LIST}.GetMatchedPatterns)'
# La primera vez que se abre, la lista tarda: hasta entonces hay 0 personajes en total (0.17.1).
READY = f"And(Not({LIST}.IsBuildingList), GreaterThan_int32({LIST}.GetTotalNumber, '(int32)0'))"
SHOWN = f'{LIST}.NumberOfShownCharacters'
FILTER_KEYS = ('relation_filter', 'range_filter', 'ruler_filter', 'government_filter', 'vassal_stance_filter', 'adult_filter',
               'gender_filter', 'trait_filter', 'married_filter', 'sexuality_filter', 'imprisoned_filter', 'hook_filter',
               'inspiration_filter', 'artifact_filter', 'hostage_filter', 'religion_filter', 'culture_filter', 'dynasty_filter')
# Qué es cada coincidencia (window_character_filter.gui): su nombre solo existe en su tipo.
P = 'PatternItem'
HOUSE, DYNASTY, CULTURE, RITE = f'{P}.GetHouse', f'{P}.GetDynasty', f'{P}.GetCulture', f'{P}.GetRite'
KINDS = (('IsName', f'{P}.GetName'), ('IsTrait', f'{P}.GetTrait.GetNameNoTooltip( GetNullCharacter )'),
         ('IsFaith', f'{P}.GetFaith.GetNameNoTooltip'), ('IsHouse', f'{P}.GetHouse.GetBaseNameNoTooltip'),
         ('IsDynasty', f'{P}.GetDynasty.GetBaseNameNoTooltip'), ('IsCulture', f'{P}.GetCulture.GetNameNoTooltip'),
         ('IsHeritage', f'{P}.GetHeritage.GetNameNoTooltip'), ('IsReligion', f'{P}.GetReligion.GetNameNoTooltip'),
         ('IsGovernment', f'{P}.GetGovernment.GetNameNoTooltip'), ('IsRite', f'{P}.GetRite.GetNameNoTooltip'))
PREFIX = SPEC.prefix
# Al elegir una coincidencia la lista de coincidencias cambia: el cursor vuelve al recuento.
SIGNATURE = join([get('aac_generation'), "'/count/'", get(PREFIX + 'detail')])
BACK = (f"GetVariableSystem.Set('{PREFIX}cursor', 'count')", f"GetVariableSystem.Set('{PREFIX}sig', {SIGNATURE})")


def choose(name: str) -> Act:
    """Las tres acciones nativas. Lo elegido se guarda antes (OnClick lo cambia) y watcher() lo dice con el recuento: las
    búsquedas se suman y dos pueden dejar 0 personajes (0.17.3). ApplyFiltersSort filtra y ordena en el acto."""
    chosen = join([f"Select_CString({P}.IsSelected, 'Búsqueda quitada: ', 'Buscando: ')", name, "'. '"])
    return Act(f"GetVariableSystem.Set('{RESULT}', {chosen})", reread=False,
               then=(f'{P}.OnClick', f'{LIST}.ClearPattern', f'{LIST}.ApplyFiltersSort', *BACK,
                     f"GetVariableSystem.Set('{WAIT}', 'yes')"))


def label(test: str, name: str) -> str:
    # 0.17.3: el nombre de pila no tiene tipo; el juego lo rotula con CHARACTER_LIST_TEXT_FILTER_MATCH_NAME.
    if test == 'IsName':
        return join(["'Nombre de pila que coincide con '", name])
    return join([name, "', '", f'{P}.GetType', *MORE.get(test, ())])


# 0.18.0: con «don» salieron dos casas Dong distintas que sonaban igual. En pantalla las distinguen el escudo y el tooltip
# (dynasty_house_tooltip): la fila dice la cabeza y los miembros vivos, y Mayús+V el resto.
def head(who: str, label: str) -> str:
    return f"Select_CString({who}.IsValid, Concatenate('{label}', {who}.GetUINameNoTooltip), '')"


MORE = {'IsHouse': (head(f'{HOUSE}.GetHeadOfHouse', ', cabeza: '), "', miembros vivos: '", num(f'{HOUSE}.GetNumberOfMembers')),
        'IsDynasty': (head(f'{DYNASTY}.GetDynast', ', dinasta: '), "', miembros vivos: '", num(f'{DYNASTY}.GetNumberOfLivingMembers'))}
DETAILS = {
    'IsTrait': f'{P}.GetTrait.GetFullDescription(GetNullCharacter, GetPlayer.GetRite.Self)',
    'IsHouse': join(["'Dinastía: '", f'{HOUSE}.GetDynasty.GetBaseNameNoTooltip', "'. Esplendor: '", f'{HOUSE}.GetDynasty.GetPrestigeLevelName',
                     f"Select_CString({HOUSE}.IsPlayerMember, '. Es tu casa', '')",
                     f"Select_CString(EqualTo_string({HOUSE}.GetMotto, ''), '', Concatenate('. Lema: ', {HOUSE}.GetMotto))"]),
    'IsDynasty': join(["'Esplendor: '", f'{DYNASTY}.GetPrestigeLevelName']),
    'IsCulture': join(["'Etos: '", f'{CULTURE}.GetEthos.GetNameNoTooltip', "'. Herencia: '", f'{CULTURE}.GetHeritage.GetNameNoTooltip',
                       "'. Idioma: '", f'{CULTURE}.GetLanguage.GetNameNoTooltip', "'. Tradición marcial: '", f'{CULTURE}.GetMartial.GetNameNoTooltip']),
    'IsRite': join([f"Select_CString({RITE}.IsMain, 'Rito principal de fe ', 'Rito de fe ')", f'{RITE}.GetFaith.GetAdjective',
                    f"Select_CString(EqualTo_string({RITE}.GetDescription, ''), '', Concatenate('. ', {RITE}.GetDescription))"]),
}


PATTERNS = Rows('matches', MATCHES, "''", lazy=True, variants=tuple(
    Variant(f'{P}.{test}', join([label(test, name),
                                 f"Select_CString({P}.IsSelected, ', elegida. Intro: quitar', '. Intro: elegir')"]), DETAILS.get(test, "''"), action=choose(name))
    for test, name in KINDS))
WRITE = (f'{LIST}.ClearPattern', f"GetVariableSystem.Set('{FIN}', '')", f"GetVariableSystem.Set('{EDIT}', 'yes')")
SEARCH = Scalar(
    'search', f"Select_CString({EDITING}, 'Escribe el nombre, la casa, un rasgo, la cultura o la fe. Intro o Escape terminan', "
              f"Select_CString({LIST}.HasTextInEdit, 'Buscar por texto. Hay texto escrito. Intro: empezar otra búsqueda', "
              "'Buscar por texto. Intro: escribir'))",
    detail="Localize('CHARACTER_LIST_TEXT_FILTER_TOOLTIP')",
    action=(Act(f'{LIST}.OnToggleFilters', enabled=f'And(Not({EDITING}), Not({LIST}.FiltersShown))', then=WRITE),
            Act(f'{LIST}.ClearPattern', enabled=f'And(Not({EDITING}), {LIST}.FiltersShown)', then=WRITE[1:])))
FOUND = join([num(SHOWN), f"Select_CString(EqualTo_int32({SHOWN}, '(int32)1'), ' personaje de ', ' personajes de ')", num(f'{LIST}.GetTotalNumber')])
# 0.18.0: el filtro Relación viene puesto de fábrica y la búsqueda solo mira dentro de él; el aviso rojo de la ventana
# (CHARACTER_FINDER_FILTER_SET) dice si hay filtros cambiados.
CONTEXT = join([f"Select_CString(EqualTo_string({get(RELATION)}, ''), '', Concatenate('. ', {get(RELATION)}))",
                f"Select_CString({LIST}.IsAllDefault, '', Concatenate('. ', Localize('CHARACTER_FINDER_FILTER_SET')))"])
PEOPLE, TRAIT_VARIABLES = courtier_item.courtiers('people', f"DataModelFirst({LIST}.GetList, '(int32){LIMIT}')", 'aac_fi_tr', 'GetPlayer',
                                                  everyone=True, available=READY)
# Inicio y Fin (edges): el recuento y el último personaje leído (0.17.3).
CATEGORIES = (
    Category('finder', "Localize('CHARACTER_FINDER_TITLE')", (
        Scalar('count', f"Select_CString({READY}, " + join([
            FOUND, CONTEXT,
            f"Select_CString(GreaterThan_int32({SHOWN}, '(int32){LIMIT}'), "
            "'. Se leen los 100 primeros: busca o filtra para encontrar a los demás', '')"]) + ", 'Buscando personajes')"),
        SEARCH,
        PATTERNS,
        Scalar('clear', "'Borrar el texto buscado. Intro'", f'And({LIST}.HasTextInEdit, Not({EDITING}))',
               action=Act(f'{LIST}.ClearPattern', said="'Texto borrado'", then=BACK)),
        PEOPLE,
        Scalar('no_match', "Localize('CHARACTER_FINDER_NO_MATCH')", f'And({READY}, Not({LIST}.HasItems))'),
    ), edges=True),
    Category('filters', "'Ordenar y filtrar'",
             (*controls.sorting(LIST, CRITERION), *controls.filters(LIST, FILTER_KEYS, PREFIX), controls.reset_filters(LIST)),
             edges=True, reset=controls.reset_key(LIST)),
)
SHEET = Sheet(
    **sheet_options(SPEC), root=W, root_widget='aac_character_finder_sheet', identity="'finder'",
    categories=CATEGORIES, tabs=(), fixed_count=2, notices=NOTICES, linked=True, typing=EDITING)
VARIABLES = SHEET.variables() + (controls.open_variable(PREFIX), EDIT, FIN, WAIT, RESULT, RELATION, CRITERION,
                                 *TRAIT_VARIABLES)
CLOSE = f'onclick = "[{W}.Close]"'
MARKERS = (f'datacontext = "[{LIST}]"', CLOSE, 'datamodel = "[CharacterSelectionList.GetList]"',
           "GetFilterWithDefault('relation_filter', '(int32)1')",
           *(f"GetFilter('{key}')" for key in FILTER_KEYS if key != 'relation_filter'))


def watcher() -> str:
    """Fin de la escritura (Intro del campo o Escape): lo resuelve un ciclo, fuera del callback del campo."""
    said = SHEET.v('said')
    ending = f"And({EDITING}, GetVariableSystem.HasValue('{FIN}', 'end'))"
    waited = f"And(GetVariableSystem.HasValue('{WAIT}', 'yes'), {READY})"
    finish = '\n'.join((
        set_value(said, f"Select_CString({waited}, Select_CString(EqualTo_string({get(RESULT)}, ''), {join([FOUND, CONTEXT])}, "
                        f"Concatenate({get(RESULT)}, {FOUND})), {get(said)})"),
        set_value(RESULT, f"Select_CString({waited}, '', {get(RESULT)})"),
        set_value(WAIT, f"Select_CString({waited}, '', {get(WAIT)})"),
        set_value(said, f"Select_CString({ending}, Select_CString({HAS_MATCHES}, 'Escritura terminada. Abajo: elegir una "
                        f"coincidencia', 'Escritura terminada. Sin coincidencias'), {get(said)})"),
        set_value(EDIT, f"Select_CString({ending}, '', {get(EDIT)})"),
        set_value(FIN, "''")))
    return f'''widget = {{ name = aac_fi_watch size = {{ 1 1 }} alwaystransparent = yes
        {tick('aac_fi_watch', finish)}
    }}
    {relation_mirror()}
    button = {{ name = aac_fi_end size = {{ 1 1 }} alpha = 0
        shortcut = close_window enabled = "[And({SHEET.live}, {EDITING})]"
        {set_value(FIN, "'end'", 'onclick')}
    }}'''


def relation_mirror() -> str:
    """«Relación: Tu reino» en una variable: el recuento la dice sin recorrer las opciones (como NestedRows.current)."""
    chosen = 'CharacterListFilterOption.IsSelected'
    value = join(['CharacterListFilter.GetName', "': '", 'CharacterListFilterOption.GetName'])
    return f'''widget = {{ name = aac_fi_relation size = {{ 1 1 }} alwaystransparent = yes
        datacontext = "[{LIST}]" datacontext = "[CharacterSelectionList.GetFilter('relation_filter')]"
        widget = {{ size = {{ 1 1 }} alwaystransparent = yes datamodel = "[CharacterListFilter.GetOptions]"
            item = {{ widget = {{ size = {{ 1 1 }} alwaystransparent = yes
                state = {{ name = aac_fi_relation_mirror trigger_on_create = yes trigger_when = "[{chosen}]" duration = 0.01
                    {set_value(RELATION, f"Select_CString({chosen}, {value}, {get(RELATION)})")}
                }}
            }} }}
        }}
    }}'''


def adapt_window(source: str, session: str, filters: str, lists: str) -> str:
    adapted = main_tab_sheet.adapt_dialog(source, SHEET, ROOT, MARKERS, session)
    # Mientras se escribe, Escape solo termina la escritura.
    adapted = once(adapted, CLOSE, f'{CLOSE}\n\t\t\t\tenabled = "[Not({EDITING})]"')
    adapted = once(adapted, CLOSE, f'onclick = "[{LIST}.ClearPattern]"\n\t\t\t\t{CLOSE}')
    adapted = once(adapted, 'window_character_filter = {', f'{PANEL} = {{')
    block = main_tab_sheet.root_block(adapted, ROOT)
    edits = [(block.closing, block.closing, '\n' + watcher() + '\n')]
    show = next(state for state in block.children if state.kind == 'state' and state.get('name') == '_show')
    edits.append((show.closing, show.closing, f'\non_start = "[{LIST}.FinishEdit]"\n' + set_value(WAIT, "'yes'", 'on_start')))
    items = next(b for b in block.descendants() if b.kind == 'vbox_character_list')
    # Como «court_sort_options» en window_character.gui: el desplegable de orden se sustituye en su bloque.
    edits.append((items.closing, items.closing, f'\nblockoverride "sort_dropdown" {{ {SORT} = {{}} }}\n'))
    return panel(filters) + sort_dropdown(lists) + apply_edits(adapted, edits)


def once(source: str, old: str, new: str) -> str:
    if source.count(old) != 1:
        raise ValueError(f'Texto nativo no único: {old}')
    return source.replace(old, new)


def sort_dropdown(lists: str) -> str:
    """Copia de «Ordenar por» que deja su criterio en una variable: solo su elemento activo lo sabe (CharacterListSortItem).

    Conserva el nombre sort_options, por el que el juego lo llena. No hay función que elija un criterio.
    """
    start, end = span(lists, 'type dropdown_sort_characterlist = dropDown {')
    own = once(lists[start:end], 'type dropdown_sort_characterlist = dropDown {', f'type {SORT} = dropDown {{')
    if 'name = "sort_options"' not in own or own.count('text = "[CharacterListSortItem.GetName]"') != 2:
        raise ValueError('Desplegable de orden no reconocido.')
    active = parse(own).children[0]
    active = next(b for b in active.children if b.kind == 'active_item').children[0]
    mirror = tick('aac_fi_criterion', set_value(CRITERION, 'CharacterListSortItem.GetName'), '0.25')
    own = apply_edits(own, [(active.closing, active.closing, f'''
        widget = {{ name = aac_fi_criterion size = {{ 1 1 }} alwaystransparent = yes
            {mirror}
        }}
''')])
    return f'types AACFinderSort {{\n\t{own}\n}}\n'


def panel(filters: str) -> str:
    """Copia del panel de filtros común para el buscador; el archivo común no cambia."""
    start, end = span(filters, 'type window_character_filter = window {')
    own = once(filters[start:end], 'type window_character_filter = window {', f'type {PANEL} = window {{')
    own = once(own, 'editbox_search_field = {', f'editbox_search_field = {{\n\t\t\t\t\t\t\t\tvisible = "[{EDITING}]"')
    own = once(own, 'oneditingfinished = "[CharacterSelectionList.FinishEdit]"',
               f'onreturnpressed = "[{END}]"\n\t\t\t\t\t\t\t\t\toneditingfinished = "[{END}]"')
    if 'focus_on_visible = yes' not in own or 'name = "text_filter"' not in own:
        raise ValueError('Campo de búsqueda no reconocido.')
    # El primero es el botón de cerrar de la cabecera del panel.
    own = once(own, 'onclick = "[CharacterSelectionList.OnToggleFilters]"',
               'onclick = "[CharacterSelectionList.OnToggleFilters]"\n\t\t\t\t\tenabled = no')
    return f'types AACFinder {{\n\t{own}\n}}\n'


def build(game: Path, hud: str, session: str, bindings: dict[str, str]) -> tuple[str, dict[str, str]]:
    filters, lists = ((game / name).read_text(encoding='utf-8-sig') for name in (FILTERS, LISTS))
    return main_tab_sheet.build(SHEET, SOURCE, lambda source, ident: adapt_window(source, ident, filters, lists), game, hud, session,
                                bindings)


def contract() -> dict[str, object]:
    return main_tab_sheet.contract(SPEC, SHEET, tab_source=None, shortcuts={
        'open': 'Intro (ficha, escribir, elegir una coincidencia)', 'menu': 'Mayús+Intro (interacciones)',
        'close': 'Escape o C (nativos); mientras se escribe, Escape termina'})
