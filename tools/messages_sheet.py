"""Configuración de mensajes (tecla M, window_message_settings.gui) con el motor de hojas (0.3.10; Configuración, 0.27.0).

Pestañas nativas (Ctrl+1…2, variables 'settings' y 'log'): Configuración y Registro de mensajes.

**Configuración** (0.27.0, docs/configuracion-de-mensajes-0.27.0.md), en el orden de la pantalla: la búsqueda, los nombres de
las columnas, los grupos con sus mensajes y los botones del pie. Cada mensaje se lee como su fila: nombre, aspecto y casilla de
pausa; Mayús+V, su tooltip. Los grupos salen desplegados, como en la ventana; el plegado nativo es un PdxGuiFoldOut ligado a
su widget, así que el mod guarda el suyo por posición (aac_ms_fold_N, como Decisiones) y lo borra cuando la ventana se crea.
Con texto en la búsqueda la ventana cambia los grupos por una lista seguida, y la hoja también. Intro marca la pausa.
Ctrl+Intro, desde cualquier fila, es «Aplicar cambios»: el botón nativo lo hace con Intro, que aquí es de la fila.

**El aspecto se cambia con Izquierda y Derecha** (0.27.2, docs/aspecto-de-los-mensajes-0.27.2.md), como las listas de Configuración del
juego. MessageFilterItem.OnSelectOption no recibe la opción como argumento: la toma del evento de la lista desplegable, y ese evento solo
lo lanza el clic sobre una opción (visto en ck3.exe 1.21.2; enlazar selectedindex a otra variable solo mueve la marca, sin evento). El
jugador autorizó ese clic el 2 de enero de 2027. La hoja pone en el centro de la ventana una lista invisible con una sola opción, la
pedida; la compañera (station_model.ListClick) lleva allí el puntero, y solo hace clic cuando el juego confirma que está sobre ella: un
clic la abre y otro, más abajo, elige la opción (0.27.3: la lista va debajo del control; en 0.27.2 el juego la apartaba del puntero).
El resultado se lee del juego y se dice también si falla.

**Mensaje personalizado** (N): abre otra ventana con campos de texto que pide el teclado y que aún no se lee. Con la hoja activa
la tecla lo dice en vez de abrirla.

**Registro** (0.3.10, docs/evaluacion-notificaciones-2026-10-12.md): los últimos 75 mensajes (MESSAGE_HISTORY_LOG_MAX_MESSAGES),
«Título, fecha. Descripción»; Mayús+V: su tooltip. Run 70cfe571: el modelo va del más reciente al más antiguo y la hoja lo
recorre en ese orden. Izquierda y Derecha recorren los enlaces del mensaje, como los bienes de Comercio, e Intro los abre
(message_links.py, 0.30.0).

Apertura: latido en la raíz más la marca de sus _show/_hide, como las propuestas. El juego no consulta
IsGameViewOpen('message_settings') en ninguna parte (run 40fddfa9: una consulta inventada coincidió con un fallo de CK3).
Cerrar con cambios sin aplicar abre una confirmación del juego (base_dialog), que lee game_dialog_sheet.
"""
from __future__ import annotations

from pathlib import Path

import campaign_sheets
import main_tab_sheet
import message_links
import station_probe
from gui_expr import INDEX, PLAIN, any_of, chain, num, q, tick
from gui_source import apply_edits
from sheet_engine import Act, Category, NestedRows, Rows, Scalar, Sheet, Tab, sheet_options
from shortcut_diagnostics import get, join, set_value

SPEC = campaign_sheets.spec('messages')
SOURCE = 'game/gui/window_message_settings.gui'
ROOT = 'window_message_settings'
NOTICES = ('', 'category', 'tab', 'native', 'nativekey')
M = 'MessageSettingsWindow'
MESSAGE = 'PlayerMessageItem'
FILTER = 'MessageFilterItem'
NEVER = "'(bool)no'"
EMPTY = "''"
TABS = (
    Tab('settings', "GetVariableSystem.Exists('settings')", "Localize('message_settings_tab_settings')"),
    Tab('log', "GetVariableSystem.Exists('log')", "Localize('message_settings_tab_log')"),
)


def text(key: str) -> str:
    return f"Localize('MESSAGE_SETTINGS_WINDOW_{key}')"


# --- búsqueda: el campo nativo solo se ve mientras se escribe, como en Buscar título ---
EDIT, FIN, WAIT = 'aac_ms_edit', 'aac_ms_fin', 'aac_ms_wait'
EDITING = f"GetVariableSystem.HasValue('{EDIT}', 'yes')"
# Mientras se escribe o cambia un aspecto (0.27.2), las teclas que moverían la lista, la ventana o su cierre esperan.
PICK, PICKING = campaign_sheets.APPEARANCE_PICK, campaign_sheets.APPEARANCE_PICKING
BUSY = f'Or({EDITING}, {PICKING})'
CHANGING = "'El aspecto todavía está cambiando'"
END = f"GetVariableSystem.Set('{FIN}', 'end')"
WRITTEN, NO_TEXT = f'{M}.GetTextFilter', f'{M}.IsTextFilterEmpty'
FOUND = f'{M}.GetFilteredFilterItems'
COUNT = f'GetDataModelSize({FOUND})'
SOME = f"GreaterThan_int32({COUNT}, '(int32)0')"
SEARCH = Scalar(
    'search', f'Select_CString({EDITING}, ' + join([
        "'Escribe el nombre del mensaje. '",
        f"Select_CString({NO_TEXT}, '', Concatenate('Ahora pone: ', Concatenate({WRITTEN}, '. Mantén Retroceso para borrarlo. ')))",
        "'Intro o Escape terminan'"]) +
    f", Select_CString({NO_TEXT}, 'Buscar por nombre. Intro: escribir', " +
    join(["'Buscar por nombre: '", WRITTEN, "'. Intro: cambiarlo'"]) + '))',
    action=Act(f"GetVariableSystem.Set('{FIN}', '')", enabled=f'Not({BUSY})', reason=f'Select_CString({PICKING}, {CHANGING}, {EMPTY})',
               then=(f"GetVariableSystem.Set('{WAIT}', '')", f"GetVariableSystem.Set('{EDIT}', 'yes')")))

# --- fila de un mensaje: nombre, aspecto y pausa ---
# GetHoveredIndex es (0, posición) y las opciones van en el orden del juego; «Nunca» es la última y falta en siete mensajes.
POSITION = f'GetY_CVector2i({FILTER}.GetHoveredIndex)'
APPEARANCES = ('FEED', 'TOAST', 'POPUP', 'HIDDEN')
APPEARANCE = chain([(f"EqualTo_int32({POSITION}, '(int32){n}')", text(f'APPEARANCE_{name}')) for n, name in enumerate(APPEARANCES)],
                   "'sin valor'")
ROW = join([f'{FILTER}.GetName', "', '", APPEARANCE, "', '", text('COLUMN_AUTO_PAUSE'), "': '",
            f"Select_CString({FILTER}.HasAutoPause, 'sí', 'no')"])
PAUSE = Act(f'{FILTER}.ToggleAutoPause')

# --- cambiar el aspecto: una lista con la opción pedida bajo el puntero y el clic verificado de la compañera ---
# Fase («»: nada pendiente) → aim: pedir el puntero → aimed: esperar a que esté sobre la lista → pressed: pedido el clic, esperar el
# valor → ok o late: resultado dicho → leave: avisada la compañera, la lista aún tapa la ventana por si queda una pulsación → «».
STEP, KEY, GROUP, ENTRY_ROW, TO, AT, LABEL, OVER, HIT, AGE, ASK, ASK_KEY, START = PICKS = tuple(
    f'{PICK}_{name}' for name in ('step', 'key', 'group', 'row', 'to', 'at', 'label', 'over', 'hit', 'age', 'ask', 'ask_key', 'start'))
OPTIONS = f'{FILTER}.GetValidOptions'
NEW_VALUE = join([text('COLUMN_APPEARANCE'), "': '", APPEARANCE])
SIDE = 400              # lado de la tapa, en unidades de la interfaz
HALF = SIDE // 2        # el control ocupa su mitad de arriba; la lista se abre en la de abajo
LATE = 28               # pulsos de 0,06 s medidos: 1,7 s para dos clics de la compañera (1,05 s) y el emisor
LEAVE = 7               # 0,4 s desde que sale el aviso «done»
ENTER = f"[GetVariableSystem.Set('{OVER}', 'yes')]"     # el juego encuentra la lista bajo el puntero


def is_(name: str, value: str) -> str:
    return f"GetVariableSystem.HasValue('{name}', '{value}')"


def same(left: str, right: str) -> str:
    return f'EqualTo_string({left}, {right})'


def appearance_keys(name: str, group: str):
    """Izquierda y Derecha dejan una petición; la fila enfocada la atiende cuando no queda otro cambio a medias.

    Así una segunda pulsación durante el cambio no se pierde. Si el cursor se va a otra fila, edit_watch la olvida.
    """
    def widgets(sheet: Sheet, focused: str) -> str:
        cursor = sheet.g('cursor')
        keys = ''.join(sheet.button(f'{sheet.p}{name}{shortcut}', shortcut, f'And({focused}, {PLAIN})', [(ASK, q(ask)), (ASK_KEY, cursor)])
                       for shortcut, ask in (('_left', 'prev'), ('_right', 'next')))
        waiting = f"And({focused}, And(Not({same(get(ASK), EMPTY)}), And({same(get(ASK_KEY), cursor)}, Not({PICKING}))))"
        forward = is_(ASK, 'next')
        fits = (f"Or(And({forward}, LessThan_int32(Add_int32({POSITION}, '(int32)1'), GetDataModelSize({OPTIONS}))), "
                f"And(Not({forward}), GreaterThan_int32({POSITION}, '(int32)0')))")
        wanted = (f"Select_CString({forward}, IntToString(Add_int32({POSITION}, '(int32)1')), "
                  f"IntToString(Subtract_int32({POSITION}, '(int32)1')))")
        go = is_(START, 'go')
        # El ciclo corre una vez al crearse la fila aunque no tenga el foco: la condición va en cada sentencia.
        statements = '\n'.join((
            set_value(START, f"Select_CString({waiting}, Select_CString({fits}, 'go', 'edge'), '')"),
            set_value(sheet.v('said'), f"Select_CString({is_(START, 'edge')}, 'Sin más opciones.', {sheet.g('said')})"),
            *(set_value(variable, f'Select_CString({go}, {value}, {get(variable)})') for variable, value in (
                (KEY, cursor), (GROUP, group), (ENTRY_ROW, f'IntToString({INDEX})'), (TO, wanted), (AT, num(POSITION)),
                (LABEL, NEW_VALUE), (OVER, EMPTY), (HIT, EMPTY), (AGE, EMPTY), (PICK, "'aim'"))),
            # La última: «forward» y el destino la leen.
            set_value(ASK, f"Select_CString({same(get(START), EMPTY)}, {get(ASK)}, '')")))
        return keys + f'''widget = {{ name = {sheet.p}{name}_start size = {{ 1 1 }} alwaystransparent = yes
            visible = "[{waiting}]"
            {tick(f'{sheet.p}{name}_start', statements)}
        }}'''
    return widgets


def option_list() -> str:
    """Lista desplegable nativa del mensaje (datos y callbacks de la suya), sin dibujo y con una sola opción: la pedida.

    Estructura de dropdown_menu_standard (shared/lists.gui). La opción se reconoce por su posición o por su nombre; las demás no se
    ven, y la lista no les deja sitio. Se abre justo debajo del control, como la del juego: si lo pisara, CK3 la subiría encima de él
    (ck3.exe 1.21.2, 144133900). Por eso falló 0.27.2, que la ponía en el mismo sitio (sesión aca15dcf). El borde entre los dos cae en
    el centro de la ventana a cualquier escala. maximumsize deja sitio a las cuatro opciones: así, al abrirse no hay nada que desplazar.
    """
    name = chain([(is_(TO, str(n)), text(f'APPEARANCE_{name}')) for n, name in enumerate(APPEARANCES)], EMPTY)
    wanted = f"Or({same(f'IntToString({INDEX})', get(TO))}, {same('NotificationOption.GetName', name)})"
    face = f'size = {{ {SIDE} {HALF} }} alwaystransparent = no button = {{ size = {{ {SIDE} {HALF} }} button_trigger = none }}'
    return f'''dropDown = {{ name = {PICK}_list size = {{ {SIDE} {HALF} }} alwaystransparent = no
            datamodel = "[{OPTIONS}]" onselectionchanged = "[{FILTER}.OnSelectOption]" selectedindex = "[{FILTER}.GetHoveredIndex]"
            active_item = {{ widget = {{ onmousehierarchyenter = "{ENTER}" {face} }} }}
            item = {{ widget = {{ visible = "[{wanted}]" onmousehierarchyenter = "[GetVariableSystem.Set('{HIT}', 'option')]" {face} }} }}
            list = {{ scrollarea = {{ position = {{ 0 {HALF} }} maximumsize = {{ {SIDE + 20} {len(APPEARANCES) * HALF + 20} }} autoresizescrollarea = yes
                scrollbarpolicy_horizontal = always_off scrollbarpolicy_vertical = always_off
                scrollwidget = {{ dynamicgridbox = {{ alwaystransparent = no ignoreinvisible = yes }} }}
            }} }}
        }}'''


def pick_cover() -> str:
    """Tapa del centro de la ventana mientras dura el cambio: la fila pedida con su lista y, debajo, un botón que absorbe el clic.

    HIT queda en el registro y dice dónde cayó el segundo clic: «option», sobre la opción; «shield», la lista no estaba; vacío, ni eso.
    Como en NestedRows, quien mira su INDEX no lleva datamodel propio: su índice sería otro.
    """
    box = f'size = {{ {SIDE} {SIDE} }} alwaystransparent = yes allow_outside = yes'
    # El ciclo corre una vez al crearse cada fila, también las ocultas; cuando importa el valor («pressed»), solo escribe la pedida.
    moved = f"Not({same(SHEET.g('cursor'), get(KEY))})"
    mirror = '\n'.join(set_value(variable, f"Select_CString(Or({is_(PICK, 'aimed')}, {is_(PICK, 'pressed')}), {value}, {get(variable)})") for variable, value in (
        (AT, num(POSITION)), (LABEL, f'Select_CString({moved}, {ROW}, {NEW_VALUE})')))
    row = f'''item = {{ widget = {{ name = {PICK}_entry {box}
                visible = "[{same(f'IntToString({INDEX})', get(ENTRY_ROW))}]"
                onmousehierarchyenter = "{ENTER}"
                onmousehierarchyleave = "[GetVariableSystem.Set('{OVER}', '')]"
                {tick(f'{PICK}_mirror', mirror)}
                {option_list()}
            }} }}'''
    return f'''widget = {{ name = {PICK}_cover {box} parentanchor = center
        visible = "[{PICKING}]"
        button = {{ name = {PICK}_shield size = {{ {SIDE} {SIDE} }} onclick = "[GetVariableSystem.Set('{HIT}', 'shield')]" }}
        widget = {{ name = {PICK}_groups {box}
            visible = "[Not({is_(GROUP, 'found')})]" datamodel = "[{M}.GetMessageGroupItems]"
            item = {{ widget = {{ name = {PICK}_group {box}
                visible = "[{same(f'IntToString({INDEX})', get(GROUP))}]"
                widget = {{ name = {PICK}_entries {box} datamodel = "[MessageGroupItem.GetFilterItems]"
                    {row}
                }}
            }} }}
        }}
        widget = {{ name = {PICK}_found {box}
            visible = "[{is_(GROUP, 'found')}]" datamodel = "[{FOUND}]"
            {row}
        }}
    }}'''


def pick_watcher(session: str) -> str:
    """Fases del cambio, peticiones a la compañera (AACSP1, el buzón de la sonda de acantonamiento) y resultado dicho."""
    outbox, token, said = station_probe.OUTBOX, station_probe.v('tok'), SHEET.v('said')
    free = same(get(outbox), EMPTY)
    phase = lambda *names: any_of([is_(PICK, name) for name in names])
    old = lambda pulses: same(get(AGE), q('x' * pulses))
    step = chain([
        (f"And({phase('aim')}, {free})", "'aim'"),
        (f"And({phase('pressed')}, {same(get(AT), get(TO))})", "'ok'"),
        (f"And({phase('aimed')}, And({is_(OVER, 'yes')}, {free}))", "'press'"),
        (f"And({phase('aimed', 'pressed')}, {old(LATE)})", "'late'"),
        (f"And({phase('ok', 'late')}, {free})", "'done'"),
        (f"And({phase('leave')}, {old(LEAVE)})", "'end'")], EMPTY)
    now = lambda *names: any_of([is_(STEP, name) for name in names])
    wire = lambda kind, fields: station_probe.wire(kind, fields).replace('{session}', session)
    statements = '\n'.join((
        set_value(STEP, step),
        set_value(token, f"Select_CString({now('aim', 'press', 'done')}, Concatenate({get(token)}, 'a'), {get(token)})"),
        set_value(outbox, chain([(now('aim'), wire('aim', [q(SPEC.window), get(KEY), get(AT), get(TO)])),
                                 (now('press'), wire('press', [get(KEY), get(TO)])),
                                 (now('done'), wire('done', [get(KEY), get(PICK), get(AT), get(TO), get(OVER), get(HIT)]))], get(outbox))),
        set_value(said, chain([(now('ok'), get(LABEL)),
                               (now('late'), join([get(LABEL), "'. No se ha podido cambiar'"]))], get(said))),
        # La espera cuenta desde que la petición sale hacia la compañera, no desde que se escribe.
        set_value(AGE, f"Select_CString({same(get(STEP), EMPTY)}, Select_CString({free}, Concatenate({get(AGE)}, 'x'), {get(AGE)}), '')"),
        set_value(PICK, chain([(now('aim'), "'aimed'"), (now('press'), "'pressed'"), (now('ok'), "'ok'"), (now('late'), "'late'"),
                               (now('done'), "'leave'"), (now('end'), EMPTY)], get(PICK)))))
    return f'''widget = {{ name = {PICK}_watch size = {{ 1 1 }} alwaystransparent = yes
        visible = "[{PICKING}]"
        {tick(f'{PICK}_watch', statements)}
    }}'''


FOLDS = 64      # el juego trae 33 grupos
FOLD = f"Concatenate('aac_ms_fold_', IntToString({INDEX}))"
GROUPS = NestedRows(
    'groups', f'{M}.GetMessageGroupItems', 'MessageGroupItem.GetGroupTitle', 'MessageGroupItem.GetFilterItems', ROW,
    child_detail=f'{FILTER}.GetTooltip', expanded=f'Not(GetVariableSystem.Exists({FOLD}))',
    toggle=f'GetVariableSystem.Toggle({FOLD})', child_action=PAUSE, available=NO_TEXT, leaps=True,
    child_unfolded=appearance_keys('group_appearance', get('aac_ms_groups_g')))
# Con cada letra cambia el modelo (hasta 211 filas): sus widgets esperan a que se termine de escribir.
RESULTS = NestedRows('results', FOUND, ROW, None, detail=f'{FILTER}.GetTooltip', action=PAUSE,
                     available=f'And(Not({NO_TEXT}), Not({EDITING}))', focused_unfolded=appearance_keys('result_appearance', "'found'"))

# --- pie y botón de la cabecera ---
APPLY, RESET = f'{M}.SaveAndClose', f'{M}.ResetToDefault'
CUSTOM = "'Su ventana todavía no se puede leer.'"
CAN_APPLY = f"And({TABS[0].shown}, Not({BUSY}))"
APPLY_ACT = Act(APPLY, enabled=CAN_APPLY, said="'Configuración guardada.'", reread=False, reason=(
    f"Select_CString({EDITING}, 'Termina antes de escribir con Intro o Escape', "
    f"Select_CString({PICKING}, {CHANGING}, 'Los cambios se aplican en la primera pestaña: Ctrl+1'))"))
# Fila del registro, en el orden en que se ve: título, fecha a la derecha y descripción debajo.
ENTRY = join([f'{MESSAGE}.GetTitle', "', '", f'{MESSAGE}.GetArrivalDate.GetStringShort',
              f"Select_CString(EqualTo_string({MESSAGE}.GetDescription, ''), '', Concatenate('. ', {MESSAGE}.GetDescription))"])


def titled(tab: Tab) -> str:
    """Al abrirse dice antes el nombre de la ventana; con Ctrl+1 y Ctrl+2, solo la pestaña."""
    return f"Select_CString(GetVariableSystem.HasValue('aac_ms_changed', 'yes'), {join([text('NAME'), chr(39) + ': ' + chr(39), tab.label])}, {tab.label})"


CATEGORIES = (
    Category('filters', titled(TABS[0]), (
        SEARCH,
        Scalar('columns', join([text('COLUMN_FILTER_TYPE'), "', '", text('COLUMN_APPEARANCE'), "', '", text('COLUMN_AUTO_PAUSE')]),
               detail=join([text('COLUMN_FILTER_TYPE'), "': '", text('COLUMN_FILTER_TYPE_TT'), "'. '", text('COLUMN_APPEARANCE'), "': '",
                            text('COLUMN_APPEARANCE_TT'), "'. '", text('COLUMN_AUTO_PAUSE'), "': '", text('COLUMN_AUTO_PAUSE_TT')])),
        GROUPS,
        RESULTS,
        Scalar('no_match', "'Ningún mensaje coincide'", f'And(Not({NO_TEXT}), Not({SOME}))'),
        Scalar('custom', join([text('CUSTOM_MESSAGE_TITLE'), "'. '", CUSTOM]), detail=text('CUSTOM_MESSAGE_TT'),
               action=Act('NOP', enabled=NEVER, reason=CUSTOM)),
        Scalar('reset', join([text('RESET'), "'. Intro'"]), detail=text('RESET_TT'),
               action=Act(RESET, enabled=f'Not({PICKING})', reason=CHANGING, said="'Valores predeterminados. Falta aplicar los cambios.'")),
        Scalar('apply', join([text('APPLY'), "'. Ctrl+Intro'"]), detail=text('APPLY_TT')),
    ), tab='settings'),
    Category('log', titled(TABS[1]), (
        Rows('messages', f'{M}.GetMessageLogHistoryItems', ENTRY, f'{MESSAGE}.GetTooltip',
             context='MessageLogHistoryItem.GetMessage', extra=message_links.row_widgets),
    ), empty="'Sin mensajes.'", tab='log'),
)


class MessagesSheet(Sheet):
    def opening(self) -> tuple[str, str, str]:
        category, first, _ = super().opening()
        return category, first, "'category'"

    def extra_keys(self) -> str:
        """N: el botón de la cabecera abriría una ventana sin lectura que se queda con el teclado."""
        said = join([text('CUSTOM_MESSAGE_TITLE'), "'. '", CUSTOM])
        return self.button(f'{self.p}custom_key', 'new_custom_message', f'And({self.keys_live}, {PLAIN})', [(self.v('said'), said)])


# «Enviar», el botón primario de la ventana del mensaje personalizado, también lleva CustomMessageWindow.Toggle.
CEDED = (f'[{APPLY}]', '[CustomMessageWindow.Toggle]')
SHEET = MessagesSheet(
    **sheet_options(SPEC), root=M, root_widget='aac_messages_sheet', identity="'messages'",
    categories=CATEGORIES, tabs=TABS, fixed_count=0, notices=NOTICES, typing=BUSY, ceded=CEDED, confirm=(APPLY_ACT,))
VARIABLES = (SHEET.variables() + message_links.VARIABLES + (main_tab_sheet.seen(SHEET), EDIT, FIN, WAIT, PICK, *PICKS) + tuple(f'aac_ms_fold_{n}' for n in range(FOLDS)))
CLOSE = f'onclick = "[{M}.CloseWithConfirmation]"'
FIELD, EDITED = 'editbox_search_field = {', f'ontextedited = "[{M}.OnEditTextFilter]"'
CREATED = "on_start = \"[GetVariableSystem.Set( 'settings', 'true'  )]\""
MARKERS = ("GetVariableSystem.Exists( 'settings' )", "GetVariableSystem.Exists( 'log' )",
           'shortcut = "tab_1"', 'shortcut = "tab_2"', 'text = "message_settings_tab_log"',
           f'datamodel = "[{M}.GetMessageLogHistoryItems]"', 'flipdirection = yes',
           'datacontext = "[MessageLogHistoryItem.GetMessage]"', f'text = "[{MESSAGE}.GetTitle]"',
           f'text = "[{MESSAGE}.GetDescription]"', f'text = "[{MESSAGE}.GetArrivalDate.GetStringShort]"',
           CLOSE, FIELD, EDITED, CREATED, f'text = "[{WRITTEN}]"', f'visible = "[{NO_TEXT}]"', f'visible = "[Not( {NO_TEXT} )]"',
           f'datamodel = "[{M}.GetMessageGroupItems]"', f'datamodel = "[{FOUND}]"', 'text = "[MessageGroupItem.GetGroupTitle]"',
           'datamodel = "[MessageGroupItem.GetFilterItems]"', 'oncreate = "[PdxGuiFoldOut.Unfold]"',
           f'text = "[{FILTER}.GetName]"', f'tooltip = "[{FILTER}.GetTooltip]"', f'onselectionchanged = "[{FILTER}.OnSelectOption]"',
           f'selectedindex = "[{FILTER}.GetHoveredIndex]"', f'checked = "[{FILTER}.HasAutoPause]"',
           f'onclick = "[{FILTER}.ToggleAutoPause]"', f'onclick = "[{RESET}]"', f'onclick = "[{APPLY}]"',
           'shortcut = new_custom_message')


def watcher() -> str:
    """Fin de la escritura (Intro del campo, Escape o cambio de pestaña), fuera del callback del campo, y su resultado.

    La espera va en WAIT, no en FIN: al ocultarse, el campo puede volver a avisar de que se dejó de editar (Buscar título).
    """
    said = SHEET.v('said')
    wait = lambda value: f"GetVariableSystem.HasValue('{WAIT}', '{value}')"
    ending = f"And({EDITING}, Or(GetVariableSystem.HasValue('{FIN}', 'end'), Not({TABS[0].shown})))"
    finish = '\n'.join((
        set_value(WAIT, f"Select_CString({ending}, 'wait', {get(WAIT)})"),
        set_value(EDIT, f"Select_CString({ending}, '', {get(EDIT)})"),
        set_value(FIN, "''"),
        # Una petición de Izquierda o Derecha solo vale para la fila en la que se hizo.
        set_value(ASK, f"Select_CString({same(get(ASK_KEY), SHEET.g('cursor'))}, {get(ASK)}, '')")))
    found = join([num(COUNT), f"Select_CString(EqualTo_int32({COUNT}, '(int32)1'), ' mensaje', ' mensajes')", "'. Abajo: recorrerlos'"])
    result = (f"Select_CString({NO_TEXT}, 'Búsqueda vacía: se ven todos los grupos', "
              f"Select_CString({SOME}, {found}, 'Ningún mensaje coincide'))")
    tell = '\n'.join((
        set_value(said, f"Select_CString(And({wait('say')}, {TABS[0].shown}), {result}, {get(said)})"),
        set_value(WAIT, f"Select_CString({wait('say')}, '', Select_CString({wait('wait')}, 'say', {get(WAIT)}))")))
    return f'''widget = {{ name = aac_ms_edit_watch size = {{ 1 1 }} alwaystransparent = yes
        {tick('aac_ms_edit_watch', finish)}
    }}
    widget = {{ name = aac_ms_tell size = {{ 1 1 }} alwaystransparent = yes
        {tick('aac_ms_tell', tell, '0.25')}
    }}
    button = {{ name = aac_ms_end size = {{ 1 1 }} alpha = 0
        shortcut = close_window enabled = "[And({SHEET.live}, {BUSY})]"
        {set_value(FIN, "'end'", 'onclick')}
    }}'''


def once(source: str, old: str, new: str) -> str:
    if source.count(old) != 1:
        raise ValueError(f'Texto nativo no único: {old}')
    return source.replace(old, new)


def adapt_window(source: str, session: str) -> str:
    adapted = main_tab_sheet.adapt_beating(source, SHEET, ROOT, MARKERS, session)
    # Una ventana recién creada trae los grupos desplegados y el campo sin escribir.
    fresh = '\n'.join((*(set_value(name, "''", 'on_start') for name in (EDIT, PICK, ASK)),
                       *(f'on_start = "[GetVariableSystem.Clear(\'aac_ms_fold_{n}\')]"' for n in range(FOLDS))))
    adapted = once(adapted, CREATED, f'{CREATED}\n{fresh}')
    # Mientras se escribe, Escape solo termina la escritura; mientras cambia un aspecto, espera.
    # Con una ventana abierta desde un enlace, Escape y Ctrl+1 y Ctrl+2 son de ella, que es la que se lee.
    adapted = once(adapted, CLOSE, f'{CLOSE}\n\t\t\t\tenabled = "[Not(Or({BUSY}, {campaign_sheets.LINK_VIEWING}))]"')
    for n in (1, 2):
        adapted = once(adapted, f'shortcut = "tab_{n}"', f'shortcut = "tab_{n}"\n\t\t\t\tenabled = "[Not({campaign_sheets.LINK_VIEWING})]"')
    adapted = once(adapted, FIELD, f'{FIELD}\n\t\t\t\t\tvisible = "[{EDITING}]"')
    adapted = once(adapted, EDITED, f'{EDITED}\n\t\t\t\t\t\tfocus_on_visible = yes\n\t\t\t\t\t\tonreturnpressed = "[{END}]"\n'
                                    f'\t\t\t\t\t\toneditingfinished = "[{END}]"')
    block = main_tab_sheet.root_block(adapted, ROOT)
    # Abierta o cerrada la ventana, ya no cede nada: su observador no late mientras no se ve.
    forget = '\n'.join(set_value(name, "''", 'on_start') for name in (message_links.GO, message_links.VIEW, message_links.TAB))
    states = [s for s in block.children if s.kind == 'state' and s.get('name') in ('_show', '_hide')]
    return apply_edits(adapted, [*((s.closing, s.closing, '\n' + forget + '\n') for s in states), (block.closing, block.closing, '\n' + watcher() + message_links.engine(SHEET) + pick_watcher(session) + pick_cover() + '\n')])


def build(game: Path, hud: str, session: str, bindings: dict[str, str]) -> tuple[str, dict[str, str]]:
    return main_tab_sheet.build(SHEET, SOURCE, adapt_window, game, hud, session, bindings, beating=True, fresh=True)


def contract() -> dict[str, object]:
    return main_tab_sheet.contract(SPEC, SHEET, tab_source="GetVariableSystem 'settings'/'log'", shortcuts={
        'open': 'M (nativo); Intro (escribir la búsqueda; plegar un grupo; marcar la pausa de un mensaje; restablecer)',
        'tabs': 'Ctrl+1…2 (nativo)', 'groups': 'Ctrl+Arriba/Abajo (grupo anterior o siguiente)',
        'confirm': 'Ctrl+Intro (aplicar los cambios y cerrar; el botón nativo cede Intro)',
        'appearance': 'Izquierda/Derecha (aspecto anterior o siguiente; clic verificado de la compañera)',
        'links': 'Derecha/Izquierda en el registro (enlace siguiente o anterior del mensaje); Intro (abrirlo); Escape en lo abierto vuelve',
        'custom_message': 'N (cedida: su ventana no se lee)',
        'close': 'Escape (nativo; con cambios, el juego pide confirmación); mientras se escribe, Escape termina'})
