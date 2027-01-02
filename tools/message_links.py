"""Enlaces de un mensaje del registro (tecla M): Izquierda y Derecha los recorren e Intro los abre (0.30.0).

docs/enlaces-de-los-mensajes-0.30.0.md. En la pantalla un enlace es un trozo del texto que se puede pulsar, y la GUI no da una lista de
ellos ni su objeto. Sí da el texto, con los códigos de CK3: «\\x15ONCLICK:CHARACTER,62135 \\x15TOOLTIP:CHARACTER,62135 \\x15L Fiachnae\\x15!…».
Solo los ONCLICK se pueden pulsar; un TOOLTIP suelto (un concepto, un rasgo) no abre nada en el juego y tampoco se recorre aquí.

La hoja analiza ese texto con TrimFrontChars(texto, conjunto), que quita del principio los bytes que estén en el conjunto (visto en
ck3.exe 1.21.2; el juego solo usa TrimBackChars, su gemela). De marca en marca (\\x15) llega a cada ONCLICK, lee su tipo y su número, y
abre la ventana con la misma función que el juego usa con ese número. Detrás van los retratos y escudos de la fila que no estén ya en el
texto: también se pueden pulsar, y hay mensajes sin más acceso a su personaje («War Declared»). Los iconos de fe, rito, dogma, doctrina
y artefacto solo llevan explicación: el juego tampoco los abre.

0.30.1 (docs/enlaces-de-los-mensajes-0.30.1.md): mercados, fes, pestes y leyendas se abren por número; dogmas y doctrinas, en las creencias
personales, como en el juego; un rito, solo con su objeto (RITES), porque la ventana de la fe toma un número como el de una fe.

El análisis corre una vez fuera de las filas y solo con trabajo pendiente. Fases (PH): load, la fila copia su texto y sus iconos; seen, se
quitan los iconos que ya están en el texto; go, se busca el enlace número TARGET; parse, su tipo y su número; «», nada pendiente.
Los ordinales son cadenas de «x», porque las variables de la GUI solo guardan texto.
"""
from __future__ import annotations

import campaign_sheets
from gui_expr import INDEX, PLAIN, YES, any_of, chain, q, tick
from sheet_engine import PORTRAITS, Sheet
from shortcut_diagnostics import get, join, set_value

P = 'aac_ms_ln_'
MESSAGE = 'PlayerMessageItem'
EMPTY = "''"
# Marca del texto que lee la compañera (character_sheet_model.link_speech) y del nombre de un retrato o escudo.
LINK, ICON, ICON_END = 'AAC_LINK ', 'AAC_ICON ', ' AAC_ICON_END'
SUFFIX = '/link'                # el cursor de un enlace es el de su fila más esto
DIGITS = 10                     # las cifras de un uint32
ROUNDS, JUMPS = 4, 8            # por pulso: enlaces contados y marcas saltadas antes de cada uno
LATE = 12                       # pulsos de espera a los iconos

VARS = ('ask', 'ask_row', 'row', 'ph', 'text', 's', 'n', 'before', 'target', 'hit', 'old', 'age', 'act', 'found',
        'cur', 'cur_n', 'cur_before', 'type', 'rest', 'digits', 'd', 'tail', 'mark', 'plain', 'go', 'view', 'seen', 'gone', 'rite', 'tab')
ASK, ASK_ROW, ROW, PH, TEXT, S, N, BEFORE, TARGET, HIT, OLD, AGE, ACT, FOUND, CUR, CUR_N, CUR_BEFORE, TYPE, REST, NUMBER, D, TAIL, MARK, PLAIN_SET, \
    GO, VIEW, SEEN, GONE, RITE, TAB = (P + name for name in VARS)

# Retratos y escudos pulsables de la fila: (función, contexto, tipo del enlace, nombre).
ICONS = tuple((f'{MESSAGE}.Get{side}{what}', context, kind, name) for side in ('Left', 'Right') for what, context, kind, name in (
    ('Character', 'Character', 'CHARACTER', 'Character.GetUINameNoTooltip'),
    ('Dynasty', 'Dynasty', 'DYNASTY', 'Dynasty.GetNameNoTooltip'),
    ('House', 'DynastyHouse', 'DYNASTY_HOUSE', 'DynastyHouse.GetNameNoTooltip'),
    ('Title', 'Title', 'TITLE', 'Title.GetNameNoTooltip')))
KEYS = tuple(f'{P}k{n}' for n in range(len(ICONS)))         # «CHARACTER,62135»
NAMES = tuple(f'{P}name{n}' for n in range(len(ICONS)))
WAITS = tuple(f'{P}wait{n}' for n in range(len(ICONS)))     # «yes»: el icono existe y aún no ha dejado su clave
# 0.30.1: ritos a mano para abrir un enlace RITE: los del mensaje (en la fila), el del jugador y el principal de su fe (fuera). Son los
# únicos de los que avisa el juego (religion_on_actions.txt, msg_rite_updated). Se reconocen por su nombre, que trae el mismo enlace;
# la GUI del juego no usa ningún Rite.GetID.
RITES = (f'{MESSAGE}.GetLeftRite', f'{MESSAGE}.GetRightRite', 'GetPlayer.GetRite', 'GetPlayer.GetFaith.GetMainRite')
ROW_RITES = 2
RITE_LINKS = tuple(f'{P}rite{n}' for n in range(len(RITES)))        # «ONCLICK:RITE,1 …», desde su marca
RITE_WAITS = tuple(f'{P}rite_wait{n}' for n in range(len(RITES)))
PLACES = tuple(f'{P}c{n}' for n in range(DIGITS))           # una cifra por variable, de izquierda a derecha

# La marca y los caracteres que se saltan hasta la siguiente. TrimFrontChars compara bytes: hacen falta todos los de UTF-8, no todas
# las letras. À…ÿ dan las continuaciones (80–BF); el resto, un carácter por cada byte inicial. «@warning_icon!» da \x16. Faltan
# [ ] # $ @ y la barra invertida, que la localización interpreta: el análisis se para en ellos y lo dice.
MARK_KEY, PLAIN_KEY = 'AAC_LINK_MARK', 'AAC_LINK_PLAIN'
LEADS = chr(0xA1) + ''.join(chr(c) for c in range(0xC0, 0x100)) + ''.join(chr((lead & 0x1F) << 6) for lead in range(0xC4, 0xE0)) + ''.join(
    chr(c) for c in (0x0E01, 0x1000, 0x2013, 0x3001, 0x4E00, 0x5000, 0x6000, 0x7000, 0x8000, 0x9000, 0xA000, 0xB000, 0xC000, 0xD000,
                     0xFF01, 0x1F600))
TEXTS = {
    MARK_KEY: '#L #!',
    PLAIN_KEY: ("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 .,;:!?'()*+-/<=>%&^_`{|}~\\\"\\n\\t" + LEADS + '@warning_icon!'),
}
CAPITALS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ_:'


def localization_lines() -> list[str]:
    return [f' {key}:0 "{text}"' for key, text in TEXTS.items()]


def is_(name: str, value: str) -> str:
    return f"GetVariableSystem.HasValue('{name}', '{value}')"


def same(left: str, right: str) -> str:
    return f'EqualTo_string({left}, {right})'


def trim(text: str, chars: str) -> str:
    return f'TrimFrontChars({text}, {chars})'


def jump(text: str) -> str:
    """Lo que sigue a la próxima marca de un texto; vacío si no queda ninguna."""
    return trim(trim(text, get(PLAIN_SET)), get(MARK))


def is_link(text: str) -> str:
    return same(f"Concatenate('ONCLICK', {trim(text, q('ONCLIK'))})", text)


def when(condition: str, name: str, value: str) -> str:
    return set_value(name, f'Select_CString({condition}, {value}, {get(name)})')


# --- abrir por número -----------------------------------------------------------------------------------------------------------------
def _digit(name: str) -> str:
    result = "'(int32)0'"
    for n in range(9, 0, -1):
        result = f"Select_int32({is_(name, str(n))}, '(int32){n}', {result})"
    return result


def value() -> str:
    """El número del enlace como int32: las cifras ausentes del final multiplican por uno y suman cero.

    Un número mayor que 2^31 da la vuelta y vuelve a ser él mismo como uint32.
    """
    result = _digit(PLACES[0])
    for name in PLACES[1:]:
        scale = f"Select_int32({same(get(name), EMPTY)}, '(int32)1', '(int32)10')"
        result = f'Add_int32(Multiply_int32({result}, {scale}), {_digit(name)})'
    return result


UNSIGNED = f'IntToUnsigned({value()})'
# Funciones del juego para cada tipo. Las tres primeras comprueban el número; las vistas son las que abren otras ventanas del juego.
OPENERS = {
    'CHARACTER': f'DefaultOnCharacterClick({UNSIGNED})',
    'TITLE': f'DefaultOnCoatOfArmsClick({UNSIGNED})',
    'DYNASTY_HOUSE': f'DefaultOnHouseCoatOfArmsClick({UNSIGNED})',
    'DYNASTY': f'DefaultOnDynastyCoatOfArmsClick({UNSIGNED})',
    'PROVINCE': f"OpenGameViewData('holding_view', {value()})",
    'CULTURE': f"OpenGameViewData('culture_window', {UNSIGNED})",
    'ARTIFACT': f"OpenGameViewData('artifact_details', {UNSIGNED})",
    'TRADE_MARKET': f"OpenGameViewData('trade_market_window', {UNSIGNED})",
    'FAITH': f"OpenGameViewData('faith', {UNSIGNED})",
    'EPIDEMIC': f"OpenGameViewData('epidemics', {UNSIGNED})",
    'LEGEND': f"OpenGameViewData('legends', {UNSIGNED})",
    # Su enlace lleva una clave, no un número, y el juego no la usa: abre las creencias del jugador en la pestaña de KEYED.
    'DOCTRINE': "OpenGameViewData('personal_beliefs_window', GetPlayer.Self)",
    'TENET': "OpenGameViewData('personal_beliefs_window', GetPlayer.Self)",
}
KEYED = {'DOCTRINE': 'tab_doctrines', 'TENET': 'tab_tenets'}
OPEN_RITE = "OpenGameViewData('faith', Rite.Self)"
REFUSED = "'Este enlace todavía no se puede abrir'"
# Hoja de la ventana que abre cada tipo. Con una de ellas abierta desde un enlace, la de mensajes le cede el foco y lo recupera al
# cerrarse. Las que ya estaban abiertas debajo (M sobre F1) no cuentan, salvo que el enlace cambie su contenido.
LEADS_TO = {'CHARACTER': 'character', 'TITLE': 'title', 'DYNASTY_HOUSE': 'house', 'DYNASTY': 'house', 'PROVINCE': 'county',
            'CULTURE': 'culture', 'ARTIFACT': 'artifact_details', 'TRADE_MARKET': 'trade_market', 'FAITH': 'faith', 'RITE': 'faith',
            'EPIDEMIC': 'epidemics', 'LEGEND': 'legends', 'DOCTRINE': 'personal_beliefs', 'TENET': 'personal_beliefs'}
TARGETS = tuple(dict.fromkeys(LEADS_TO.values()))
WAS = {focus: f'{P}was_{focus}' for focus in TARGETS}
VIEWING = campaign_sheets.LINK_VIEWING
VARIABLES = tuple(P + name for name in VARS) + KEYS + NAMES + WAITS + RITE_LINKS + RITE_WAITS + PLACES + tuple(WAS.values())
if TAB != campaign_sheets.LINK_TAB or VIEWING != is_(VIEW, 'yes'):
    raise ValueError('Las variables de los enlaces no coinciden con las de campaign_sheets.')


def idle() -> str:
    return same(get(PH), EMPTY)


def opener(sheet: Sheet, name: str, kind: str, condition: str, action: str) -> str:
    """Botón de Intro que abre un enlace: anota las ventanas que ya estaban abiertas y cede el foco a la que se abra."""
    was = chr(10).join(set_value(WAS[f], EMPTY if f == LEADS_TO[kind] else f"Select_CString({campaign_sheets.spec(f).raw}, 'yes', '')",
                                 'onclick') for f in TARGETS)
    return f'''button = {{ name = {P}open_{name} {BUTTON}
        enabled = "[And({enter(sheet)}, And({is_(TYPE, kind)}, {condition}))]"
        {set_value(GO, "'yes'", 'onclick')}
        {set_value(SEEN, EMPTY, 'onclick')}
        {set_value(GONE, EMPTY, 'onclick')}
        {was}
        {set_value(TAB, q(KEYED.get(kind, '')), 'onclick')}
        {set_value(sheet.v('detail'), EMPTY, 'onclick')}
        {set_value(sheet.v('sig'), sheet.signature(), 'onclick')}
        onclick = "[{action}]"
    }}'''


def enter(sheet: Sheet) -> str:
    """Intro es del enlace enfocado: el cursor está en él y no hay una búsqueda en marcha."""
    opened = f"And({sheet.live}, {same(sheet.g('cursor'), f'Concatenate({get(ROW)}, {q(SUFFIX)})')})"
    return f'And({opened}, And({PLAIN}, {idle()}))'


BUTTON = 'size = { 1 1 } alpha = 0 shortcut = confirm shortcut = confirm_2'


def copied(name: str, getter: str, loading: str, wait: str, fill: list[tuple[str, str]]) -> str:
    """Copia de un objeto que puede no existir.

    Un personaje o un título nulo no se lee: un ciclo corre una vez al crearse aunque no se vea, así que arranca con IsValid y no con
    trigger_on_create (domicile_guard.guarded, 0.6).
    """
    cycle = tick(f'{name}_fill', '\n'.join((*(when(loading, variable, value_) for variable, value_ in fill), when(loading, wait, EMPTY))))
    return f'''widget = {{ name = {name} size = {{ 1 1 }} alwaystransparent = yes datacontext = "[{getter}]"
            visible = "[{getter}.IsValid]"
            widget = {{ name = {name}_fill size = {{ 1 1 }} alwaystransparent = yes
                visible = "[And({loading}, {is_(wait, 'yes')})]"
                {cycle.replace('trigger_on_create = yes', f'trigger_when = "[{getter}.IsValid]"')}
            }}
        }}'''


def rite_widgets(sheet: Sheet, numbers, loading: str, here_: str) -> tuple[str, str]:
    """La copia del enlace de cada rito a mano y el botón que lo abre. El botón solo existe con el rito que coincide (RITE)."""
    load = ''.join(copied(f'{P}rite_icon{n}', RITES[n], loading, RITE_WAITS[n], [(RITE_LINKS[n], jump('Rite.GetName'))]) for n in numbers)
    return load, ''.join(f'''widget = {{ name = {P}rite_open{n} size = {{ 1 1 }} alwaystransparent = yes datacontext = "[{RITES[n]}]"
            visible = "[And({is_(RITE, str(n))}, {here_})]"
            {opener(sheet, f'rite{n}', 'RITE', is_(RITE, str(n)), OPEN_RITE)}
        }}''' for n in numbers)


# --- en la fila -----------------------------------------------------------------------------------------------------------------------
def row_widgets(sheet: Sheet, session: str, rows, row: str, moves: dict[str, str]) -> str:
    """Teclas de la fila y de su enlace, la copia de su texto y de sus iconos, y el productor del enlace."""
    link = f"Concatenate({row}, '{SUFFIX}')"
    on_row = f'And({sheet.live}, {sheet.cursor_is(row)})'
    on_link = f'And({sheet.live}, {sheet.cursor_is(link)})'
    cursor, quiet, name = sheet.v('cursor'), sheet.quiet(), f'{sheet.p}{rows.key}'
    ask = lambda way: [(ASK, q(way)), (ASK_ROW, row)]
    keys = (sheet.button(f'{name}_right', '_right', f'And({on_row}, {PLAIN})', ask('first')) +
            sheet.button(f'{name}_left', '_left', f'And({on_row}, {PLAIN})', quiet) +
            sheet.button(f'{name}_link_right', '_right', f'And({on_link}, {PLAIN})', ask('next')) +
            sheet.button(f'{name}_link_left', '_left', f'And({on_link}, {PLAIN})', ask('previous')) +
            ''.join(sheet.button(f'{name}_link{key}', key, f'And({on_link}, {PLAIN})', [(cursor, target), *quiet])
                    for key, target in moves.items()))
    loading = f'And({is_(PH, "load")}, {same(get(ROW), row)})'
    ready = '\n'.join((
        when(f'And({loading}, {same(get(AGE), EMPTY)})', TEXT, join([f'{MESSAGE}.GetTitle', "' '", f'{MESSAGE}.GetDescription'])),
        *(when(f'And({loading}, {same(get(AGE), EMPTY)})', wait, f"Select_CString({getter}.IsValid, 'yes', '')")
          for wait, getter in (*zip(WAITS, (icon[0] for icon in ICONS)), *zip(RITE_WAITS, RITES))),
        when(f"And({loading}, Not({same(get(AGE), q('x' * LATE))}))", AGE, f"Concatenate({get(AGE)}, 'x')")))
    icons = ''.join(copied(f'{P}icon{n}', getter, loading, WAITS[n],
                           [(NAMES[n], label), (KEYS[n], join([q(kind + ','), f'UIntToString({context}.GetID)']))])
                    for n, (getter, context, kind, label) in enumerate(ICONS))
    rites, openers = rite_widgets(sheet, range(ROW_RITES), loading, same(get(ROW), row))
    return keys + f'''widget = {{ name = {P}load size = {{ 1 1 }} alwaystransparent = yes
            visible = "[{loading}]"
            {tick(P + 'load', ready)}
            {icons}{rites}
        }}''' + openers + sheet.publisher(session, f'{name}_link_publish', on_link, 'row', join([q(LINK), get(CUR)]), EMPTY, INDEX, sheet.size(rows))


# --- fuera de las filas ---------------------------------------------------------------------------------------------------------------
def _search() -> list[str]:
    """Un pulso de la búsqueda del enlace número TARGET; en la fase «seen» recorre todo el texto para descartar iconos."""
    active, seen, go = f"Or({is_(PH, 'seen')}, {is_(PH, 'go')})", is_(PH, 'seen'), is_(PH, 'go')
    result = [set_value(OLD, get(S)), set_value(FOUND, EMPTY)]
    for _ in range(ROUNDS):
        result += [when(f'And({active}, Not({is_link(get(S))}))', S, jump(get(S)))] * JUMPS
        result.append(set_value(HIT, f"Select_CString(And({active}, And({same(get(FOUND), EMPTY)}, {is_link(get(S))})), 'yes', '')"))
        hit = is_(HIT, 'yes')
        result.append(set_value(TAIL, trim(get(S), q(CAPITALS + ',0123456789'))))
        result += [when(f"And({hit}, {same(join([q('ONCLICK:'), get(key), get(TAIL)]), get(S))})", key, EMPTY) for key in KEYS]
        result += [when(hit, BEFORE, get(N)), when(hit, N, f"Concatenate({get(N)}, 'x')"),
                   when(f'And({hit}, And({go}, {same(get(N), get(TARGET))}))', FOUND, "'yes'"),
                   when(f'And({hit}, {same(get(FOUND), EMPTY)})', S, jump(get(S)))]
    # Un byte que no esté en ningún conjunto dejaría el texto igual para siempre: cuenta como el final.
    over = f'And({same(get(FOUND), EMPTY)}, Or({same(get(S), EMPTY)}, {same(get(S), get(OLD))}))'
    icons = [f"Select_CString({same(get(key), EMPTY)}, '', {join([get(MARK), q('ONCLICK:'), get(key), q(' ' + ICON), get(name), q(ICON_END)])})"
             for key, name in zip(KEYS, NAMES)]
    result += [
        set_value(HIT, f"Select_CString({over}, Select_CString({seen}, 'seen', Select_CString({go}, 'go', '')), '')"),
        when(is_(HIT, 'seen'), TEXT, join([get(TEXT), *icons])),
        when(is_(HIT, 'seen'), S, jump(get(TEXT))), when(is_(HIT, 'seen'), N, EMPTY),
        *(when(is_(FOUND, 'yes'), kept, get(name)) for kept, name in ((CUR, S), (CUR_N, N), (CUR_BEFORE, BEFORE))),
        set_value(PH, chain([(is_(HIT, 'seen'), "'go'"), (is_(HIT, 'go'), EMPTY), (is_(FOUND, 'yes'), "'parse'")], get(PH)))]
    return result


def here(sheet: Sheet, row: str) -> str:
    """El cursor sigue en la fila guardada en una variable o en uno de sus enlaces."""
    return f"Or({same(sheet.g('cursor'), get(row))}, {same(sheet.g('cursor'), f'Concatenate({get(row)}, {q(SUFFIX)})')})"


def _parse(sheet: Sheet) -> list[str]:
    """Tipo y número del enlace encontrado; después se enfoca."""
    on = is_(PH, 'parse')
    result = [set_value(PH, f'Select_CString({here(sheet, ROW)}, {get(PH)}, {EMPTY})'), when(on, REST, trim(trim(get(CUR), q(CAPITALS)), q(','))),
              when(on, TYPE, chain([(same(join([q(f'ONCLICK:{kind},'), get(REST)]), get(CUR)), q(kind)) for kind in (*OPENERS, 'RITE')], EMPTY)),
              when(on, NUMBER, EMPTY)]
    for place in PLACES:
        run = [get(D)]
        for _ in range(DIGITS - 1):
            run.append(f'Concatenate({run[-1]}, {get(D)})')
        # TrimFrontChars quita de una vez las cifras repetidas: se prueba cuántas eran y se devuelven todas menos una.
        less = chain([(same(f'Concatenate({run[k]}, {get(TAIL)})', get(REST)),
                       f'Concatenate({run[k - 1]}, {get(TAIL)})' if k else get(TAIL)) for k in range(DIGITS)], get(REST))
        result += [when(on, D, chain([(f"Not({same(trim(get(REST), q(str(n))), get(REST))})", q(str(n))) for n in range(10)], EMPTY)),
                   when(on, TAIL, trim(get(REST), get(D))), when(on, place, get(D)), when(on, NUMBER, f'Concatenate({get(NUMBER)}, {get(D)})'),
                   when(f'And({on}, Not({same(get(D), EMPTY)}))', REST, less)]
    # Sin todas las cifras no se abre nada: sería otro personaje. Un dogma y una doctrina llevan una clave.
    keyed, rite = any_of([is_(TYPE, kind) for kind in KEYED]), f"And({on}, {is_(TYPE, 'RITE')})"
    result += [when(f'And({on}, Not(Or({keyed}, {same(f"UIntToString({UNSIGNED})", get(NUMBER))})))', TYPE, EMPTY),
               when(rite, RITE, chain(
                   [(same(join([q('ONCLICK:RITE,'), get(NUMBER), trim(get(known), q(CAPITALS + ',0123456789'))]), get(known)), q(str(n)))
                    for n, known in enumerate(RITE_LINKS)], EMPTY)),
               when(f'And({rite}, {same(get(RITE), EMPTY)})', TYPE, EMPTY),
               when(on, sheet.v('cursor'), f"Concatenate({get(ROW)}, '{SUFFIX}')"),
               *(when(on, name, value_) for name, value_ in sheet.quiet()),
               when(on, PH, EMPTY)]
    return result


def engine(sheet: Sheet) -> str:
    """Órdenes de las teclas, búsqueda y apertura."""
    act = lambda *names: any_of([is_(ACT, name) for name in names])
    icons_ready = f"And(Not({same(get(AGE), EMPTY)}), Or({same(get(AGE), q('x' * LATE))}, Not({any_of([is_(w, 'yes') for w in (*WAITS, *RITE_WAITS)])})))"
    said = sheet.v('said')
    statements = [
        set_value(MARK, f"Localize('{MARK_KEY}')"), set_value(PLAIN_SET, f"Localize('{PLAIN_KEY}')"),
        # Al pasar a otro mensaje se olvida lo que quedara pendiente del anterior.
        set_value(PH, f'Select_CString({here(sheet, ROW)}, {get(PH)}, {EMPTY})'),
        set_value(ASK, f'Select_CString({here(sheet, ASK_ROW)}, {get(ASK)}, {EMPTY})'),
        # Otra pulsación de Derecha antes de enfocar el primer enlace pide el segundo.
        when(f"And({is_(ASK, 'first')}, {sheet.cursor_is(f'Concatenate({get(ROW)}, {q(SUFFIX)})')})", ASK, "'next'"),
        set_value(ACT, f"Select_CString({idle()}, Select_CString(And({is_(ASK, 'previous')}, {same(get(CUR_BEFORE), EMPTY)}), 'row', {get(ASK)}), '')"),
        when(f'Not({same(get(ACT), EMPTY)})', ROW, get(ASK_ROW)), when(f'Not({same(get(ACT), EMPTY)})', ASK, EMPTY),
        when(act('row'), sheet.v('cursor'), get(ROW)), *(when(act('row'), name, value_) for name, value_ in sheet.quiet()),
        *(when(act('first'), name, EMPTY) for name in (*KEYS, *NAMES, *WAITS, *RITE_LINKS, *RITE_WAITS, TEXT, AGE)),
        set_value(TARGET, chain([(act('first'), "'x'"), (act('next'), f"Concatenate({get(CUR_N)}, 'x')"), (act('previous'), get(CUR_BEFORE))],
                                get(TARGET))),
        set_value(S, chain([(act('next'), jump(get(CUR))), (act('previous'), jump(get(TEXT)))], get(S))),
        set_value(N, chain([(act('next'), get(CUR_N)), (act('previous'), EMPTY)], get(N))),
        set_value(PH, chain([(act('first'), "'load'"), (act('next', 'previous'), "'go'")], get(PH))),
    ]
    loaded = f"And({is_(PH, 'load')}, {icons_ready})"
    begin = [set_value(HIT, f"Select_CString({loaded}, 'loaded', '')"), when(is_(HIT, 'loaded'), S, jump(get(TEXT))),
             when(is_(HIT, 'loaded'), N, EMPTY),
             *(when(f'And({is_(HIT, "loaded")}, {same(get(KEYS[n + 4]), get(KEYS[n]))})', KEYS[n + 4], EMPTY) for n in range(4)),
             when(is_(HIT, 'loaded'), PH, "'seen'")]
    after = [when(is_(HIT, 'go'), said, chain([(f'Not({same(get(S), EMPTY)})', "'No se pueden leer los demás enlaces de este mensaje.'"),
                                                 (same(get(N), EMPTY), "'Este mensaje no tiene enlaces.'")], "'Sin más enlaces.'"))]
    searching = f"Or({is_(PH, 'seen')}, {is_(PH, 'go')})"
    openers = ''.join(opener(sheet, kind.lower(), kind, PORTRAITS if kind == 'CHARACTER' else YES, action) for kind, action in OPENERS.items())
    rites, rite_openers = rite_widgets(sheet, range(ROW_RITES, len(RITES)), is_(PH, 'load'), YES)
    block = lambda name, visible, lines: f'''widget = {{ name = {P}{name} size = {{ 1 1 }} alwaystransparent = yes
        visible = "[{visible}]"
        {tick(P + name, chr(10).join(lines))}
    }}'''
    return (block('orders', f'And({sheet.live}, Not(And({same(get(ASK), EMPTY)}, {idle()})))', statements + begin) +
            block('search', f'And({sheet.live}, {searching})', _search() + after) +
            block('parse', f"And({sheet.live}, {is_(PH, 'parse')})", _parse(sheet)) +
            f'''widget = {{ name = {P}rites size = {{ 1 1 }} alwaystransparent = yes
        visible = "[{is_(PH, 'load')}]"
        {rites}
    }}''' + openers + rite_openers + f'''button = {{ name = {P}refused {BUTTON}
        enabled = "[And({enter(sheet)}, {same(get(TYPE), EMPTY)})]"
        {set_value(sheet.v('said'), REFUSED, 'onclick')}
    }}''' + viewer())


def viewer() -> str:
    """Lleva la cuenta de la ventana abierta desde un enlace (VIEWING), también sin el foco.

    GONE da un margen al cambio de una ventana por otra (del título a su dueño) y a la que aún no se ha abierto.
    """
    raw = {focus: campaign_sheets.spec(focus).raw for focus in TARGETS}
    opened = any_of([f"And({raw[focus]}, Not({is_(WAS[focus], 'yes')}))" for focus in TARGETS])
    going = is_(GO, 'yes')
    over = f"Or({same(get(GONE), q('x' * 30))}, And({is_(SEEN, 'yes')}, {same(get(GONE), q('x' * 4))}))"
    lines = [*(set_value(WAS[focus], f'Select_CString({raw[focus]}, {get(WAS[focus])}, {EMPTY})') for focus in TARGETS),
             set_value(VIEW, f"Select_CString(And({going}, {opened}), 'yes', '')"),
             when(is_(VIEW, 'yes'), SEEN, "'yes'"),
             set_value(GONE, f"Select_CString({is_(VIEW, 'yes')}, '', Concatenate({get(GONE)}, 'x'))"),
             set_value(GO, f'Select_CString({over}, {EMPTY}, {get(GO)})'),
             # La pestaña pedida a una ventana que no llegó a abrirse no le toca a la siguiente.
             set_value(TAB, f'Select_CString({going}, {get(TAB)}, {EMPTY})')]
    return f'''widget = {{ name = {P}viewer size = {{ 1 1 }} alwaystransparent = yes
        visible = "[Or({going}, {VIEWING})]"
        {tick(P + 'viewer', chr(10).join(lines))}
    }}'''
