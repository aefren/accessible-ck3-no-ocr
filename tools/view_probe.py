"""AACVP1: sonda opcional que mide cuánto cuesta enviar la vista entera de F1 (0.18.3, dev_install.bat -ViewProbe).

Decide si la compañera puede tener una copia de la vista (docs/investigacion-lectura-anticipada-2026-12-29.md).
No va en la generación normal ni en la release, no cambia el foco y no toca aac_generation ni aac_revision:

- En el menú principal, una vez por arranque: comandos de 1, 2, 4… 32 KB. Ahí no hay partida que perder si uno
  cierra CK3, y la prueba de F1 no empieza sin haberlos pasado todos.
- En F1, PHASES medidas por arranque, solo en silencio. Se alternan control (nada), dos categorías y todos los datos
  fijos. Cada dato se evalúa en su propio widget, con su contexto y su disponibilidad: juntos en una expresión se
  leerían objetos nulos, porque Select_CString y And no cortocircuitan.

La GUI no puede cronometrar un cálculo que cabe en un fotograma: el tiempo lo mide la compañera (stall_watch).
"""
from __future__ import annotations

from gui_expr import any_of, tick
from gui_source import apply_edits, parse
from sheet_engine import Scalar, Sheet
from shortcut_diagnostics import get, join, set_value

PROTOCOL = 'AACVP1'
MENU_OUTBOX = 'aac_vp_menu_pending'
OUTBOX = 'aac_vp_outbox'
FIRST = 1024
RUNGS = 6                       # 1 KB × 2^5 = 32 KB, unas seis veces los datos fijos de F1
SETTLE = 'd' * 4                # dos segundos de menú antes del primer comando
CATEGORIES = ('identity', 'persons')
KINDS = ('control', *CATEGORIES, 'all')
ROUNDS = 6
PHASES = len(KINDS) * ROUNDS
ITEM = '|D|'
# Pasos del latido (0,06 s) de cada medida: vaciar, calcular y, cuatro después, unir y enviar.
CLEAR, COMPUTE, FILL, RESET = 'a', 'aa', 'a' * 6, 'a' * 8


def has(name: str, value: str) -> str:
    return f"GetVariableSystem.HasValue('{name}', '{value}')"


def empty(name: str) -> str:
    return f"EqualTo_string({get(name)}, '')"


LADDER_DONE = has('aac_vp_rung', 'n' * RUNGS)


def menu_widgets(session: str) -> str:
    go = has('aac_vp_go', 'yes')
    ready = (f"And(And(GetVariableSystem.Exists('aac_active'), {has('aac_vp_settle', SETTLE)}), "
             f"And(Not({LADDER_DONE}), And({empty(MENU_OUTBOX)}, {empty('aac_pending')})))")
    first = "'" + 'x' * FIRST + "'"
    pad, rung = get('aac_vp_pad'), get('aac_vp_rung')
    wire = join([f"'help help {PROTOCOL}|{session}|size|'", rung, "'|'", pad, "'|AAC_END| " + 'x' * 8192 + "'"])
    statements = '\n'.join((
        set_value('aac_vp_go', f"Select_CString({ready}, 'yes', '')"),
        set_value('aac_vp_settle', f"Select_CString({has('aac_vp_settle', SETTLE)}, '{SETTLE}', Concatenate({get('aac_vp_settle')}, 'd'))"),
        set_value('aac_vp_pad', f"Select_CString({go}, Select_CString({empty('aac_vp_rung')}, {first}, Concatenate({pad}, {pad})), {pad})"),
        set_value('aac_vp_rung', f"Select_CString({go}, Concatenate({rung}, 'n'), {rung})"),
        set_value(MENU_OUTBOX, f"Select_CString({go}, {wire}, {get(MENU_OUTBOX)})")))
    return f'''widget = {{ name = aac_vp_ladder size = {{ 1 1 }} alwaystransparent = yes
        visible = "[And(GetVariableSystem.Exists('aac_active'), Not({LADDER_DONE}))]"
        {tick('aac_vp_ladder', statements, '0.5')}
    }}'''


def adapt_menu(source: str, session: str) -> str:
    root = next(b for b in parse(source).children if b.get('name') == 'mainmenu_panel_bottom')
    return apply_edits(source, [(root.closing, root.closing, '\n' + menu_widgets(session) + '\n')])


def measured(sheet: Sheet) -> list[tuple[str, list[Scalar]]]:
    result = [(c.key, [s for s in c.segments if isinstance(s, Scalar)]) for c in sheet.categories]
    return [(key, scalars) for key, scalars in result if scalars]


def shown_once(name: str, condition: str, statements: str) -> str:
    """Trabajo de una sola vez al cumplirse la condición. Solo _show, como el emisor: trigger_on_create lo haría al crearse."""
    return f'''widget = {{ name = {name} size = {{ 1 1 }} alwaystransparent = yes
        visible = "[{condition}]"
        state = {{ name = _show duration = 0.01
            {statements}
        }}
    }}'''


def sheet_widgets(sheet: Sheet, session: str, categories: tuple[str, ...] = CATEGORIES) -> str:
    groups = measured(sheet)
    if missing := set(categories) - {key for key, _ in groups}:
        raise ValueError(f'Categorías sin datos fijos que medir: {sorted(missing)}')
    kinds = ('control', *categories, 'all')
    phases = len(kinds) * ROUNDS
    stage, kind = get('aac_vp_stage'), get('aac_vp_kind')
    current = f"Select_CString({empty('aac_vp_kind')}, 'control', {kind})"
    ready = f"And({empty(OUTBOX)}, {has('aac_console_quiet', 'yes')})"
    advance = (f"Select_CString({has('aac_vp_stage', RESET)}, '', Select_CString({empty('aac_vp_stage')}, "
               f"Select_CString({ready}, '{CLEAR}', ''), Concatenate({stage}, 'a')))")
    director = '\n'.join((
        set_value('aac_vp_stage', advance),
        set_value('aac_vp_on', f"Select_CString({has('aac_vp_stage', COMPUTE)}, {current}, "
                               f"Select_CString({has('aac_vp_stage', RESET)}, '', {get('aac_vp_on')}))")))
    clears = '\n'.join(set_value(f'aac_vp_v_{s.key}', "''") for _, scalars in groups for s in scalars)
    following = "'control'"
    for before, after in zip(kinds, kinds[1:]):
        following = f"Select_CString({has('aac_vp_kind', before)}, '{after}', {following})"
    following = f"Select_CString({empty('aac_vp_kind')}, '{kinds[1]}', {following})"
    text = join([get(f'aac_vp_c_{key}') for key, _ in groups])
    wire = join([f"'help help {PROTOCOL}|{session}|view|'", get('aac_vp_n'), "'|'", current, "'|'", text, "'|AAC_END|'"])
    fill = '\n'.join((
        *(set_value(f'aac_vp_c_{key}', join([get(f'aac_vp_v_{s.key}') for s in scalars])) for key, scalars in groups),
        set_value('aac_vp_n', f"Concatenate({get('aac_vp_n')}, 'n')"),
        set_value(OUTBOX, wire),
        set_value('aac_vp_kind', following), set_value('aac_vp_on', "''"), set_value('aac_vp_stage', "''")))
    collectors = ''
    for key, scalars in groups:
        wanted = any_of([has('aac_vp_on', k) for k in ((key, 'all') if key in categories else ('all',))])
        for scalar in scalars:
            name = f'aac_vp_d_{scalar.key}'
            value = set_value(f'aac_vp_v_{scalar.key}', join([f"'{ITEM}'", scalar.text]))
            collectors += sheet.scalar_scope(scalar, shown_once(name, f'And({wanted}, {scalar.available})', value), name)
    # Terminada la prueba el contenedor deja de verse y no queda nada evaluándose en la ficha.
    return f'''widget = {{ name = aac_vp_run size = {{ 1 1 }} alwaystransparent = yes
        visible = "[And({sheet.live}, And({LADDER_DONE}, Not({has('aac_vp_n', 'n' * phases)})))]"
        widget = {{ name = aac_vp_director size = {{ 1 1 }} alwaystransparent = yes
            {tick('aac_vp_director', director)}
        }}
        {shown_once('aac_vp_clear', has('aac_vp_stage', CLEAR), clears)}
        {shown_once('aac_vp_fill', any_of([has('aac_vp_stage', FILL), has('aac_vp_stage', FILL + 'a')]), fill)}
        {collectors}
    }}'''


def adapt_character(source: str, session: str) -> str:
    """Junto a la hoja de F1, en el contexto de su ventana."""
    from character_sheet import SHEET
    sheet = next(b for b in parse(source).descendants() if b.get('name') == SHEET.root_widget)
    assert sheet.parent is not None
    return apply_edits(source, [(sheet.parent.closing, sheet.parent.closing, '\n' + sheet_widgets(SHEET, session) + '\n')])


def contract() -> dict[str, object]:
    return {'protocol': PROTOCOL, 'sizes': [FIRST * 2 ** n for n in range(RUNGS)], 'kinds': list(KINDS), 'phases': PHASES}
