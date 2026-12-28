# Eventos de las actividades (0.16.2)

Estado: la lectura está **probada en una partida**. Elegir una opción cerraba CK3; **corregido en 0.16.3 y probado en una partida** (sesión `81cf7ed9`): seis eventos de un festín respondidos sin cierre.

## Qué pasó

Sesión `22efc015`, 28 de diciembre de 2026. Durante el festín salió «Feast: Making Time». El reloj dijo «Paused by Event: Making Time», pero el foco siguió en Campaña: las flechas, Intro y Alt+E no hacían nada, y Espacio no podía reanudar.

En `debug.log` hay mensajes del reloj, del menú de pausa y de Campaña, así que el emisor funcionaba. No hay ningún `AACW1` ni `AACE1` del evento: el lector nunca tomó el foco.

## Causa

El lector de estos eventos existe desde la primera versión de eventos, pero no hay constancia de que se hubiera probado en una partida. La toma del foco dependía de `trigger_on_create` y `_show`. Una ventana de evento normal se crea con su evento y ahí funcionan. Un evento de actividad se inserta en una ventana que ya existe. Con el evento de corte pasó lo mismo en [0.6.23](corte-real-0.6.23.md) y se corrigió solo allí.

El registro no permite saber si falló el reclamo o la marca `aac_activity_window_active`, que también se escribía en `_show`. Se corrigen los dos.

## Qué eventos se benefician

| Lector | Ventanas de los guiones | Actividades |
|---|---|---|
| `activity_event` | la habitual, `tour_arrival_event`, `chariot_race_pivotal_moment_widget` | festines, cacerías, bodas, funerales, giras, peregrinaciones, carreras de carros… |
| `activity_locale_event` | la habitual dentro de un lugar | torneos y otras actividades con lugares |
| `activity_locale_fullscreen` | `widget_activity_locale_fullscreen_event`, `tournament_fullscreen_pivotal_event_widget` | torneos y concursos |
| `court_event` | la de la corte real | celebrar corte (ya funcionaba) |

Los guiones de CK3 1.21.2 tienen 1584 líneas `type = activity_event`. Las demás ventanas (`big_event_window`, `scheme_*`, `visit_settlement_window`, `duel_event`, cartas, `fullscreen_event`) traen su propia ventana y ya tenían lector. `test_every_scripted_event_window_has_a_reader` recorre los guiones y falla si un parche añade una ventana sin lector.

## Qué cambia

- `Provider.insert` e `insert_claim` (`tools/event_accessibility.py`): un latido toma el foco mientras el evento esté presente. No lo quita con la ficha de un protagonista abierta, ni a otro evento insertado que siga vivo. Un evento encadenado se reclama una vez, cuando su texto se ha visto igual en dos pasos.
- La marca de la ventana se repone con un latido, guardado por `ActivityWindow.HasActiveEvent` o `ActivityLocaleWindow.HasActiveEvent`.
- `meta_info`, que aloja el emisor, sigue visible con la ventana de lugar abierta. Es preventivo: no se ha comprobado si esa ventana cambia el modo de la interfaz.
- Planificador: «Destino» dice la baronía elegida («Loch Garman») y no el condado («Leinster»).

## Comprobaciones

Pasan `test_events`, `test_activity_sheets`, `test_translation`, `test_front_menus`, `test_expression_budget`, `test_neighbors_sheet`, `test_interaction_menu_outliner`, `test_station_probe` y las pruebas de `test_war_sheets` sobre la visibilidad del emisor. `check_engine_api` sin funciones ausentes ni argumentos distintos. Las simulaciones no reproducen por qué CK3 no ejecuta `_show`. Sin ejecutar: la suite completa y `tests/test-dev-install.ps1`.

## Prueba del jugador y cierre al elegir (0.16.3)

Sesión `919400d7`, 28 de diciembre de 2026. «Making Time» tomó el foco al reanudar y se leyó entero: título, descripción, dos protagonistas («Master Iacob, Your Client, opinion +26») y la opción. **La toma del foco queda comprobada.** Intro a las 20:19:34 UTC; CK3 se cerró dos segundos después.

**Volcado** (`crashes/ck3_20261228_051935`): C0000005 en `ck3.exe+1b84ec7`, con `right_portrait` como argumento. Es la función que hay detrás de `EventWindowData.HasPortraitCharacter`: lee la lista de retratos (`[objeto+0x260]`) sin comprobar que exista, y valía 0. El objeto no estaba liberado, sino reiniciado: título vacío, sin opciones y sin lista.

**Causa**: era del mod. Consultaba los retratos en cada latido y en las condiciones de las teclas. Una ventana de evento normal desaparece con su evento; la de una actividad sigue viva con los datos ya vacíos. El evento de corte se cerró por lo mismo en 0.6.23 y entonces se le quitaron los protagonistas.

**Corrección** (`event_names.persons`, `event_accessibility.py`), conservando los protagonistas:

- Los retratos solo se consultan en los estados de captura, una vez por toma del foco en los eventos insertados. Las teclas y la navegación usan variables.
- Elegir una opción marca el evento como resuelto antes de `EventOption.Select`, también con Mayús+número o el clic nativo. Resuelto, no se vuelve a consultar.
- Un evento sin título ni opciones (`LOADED`) no se reclama ni retiene el teclado en las ventanas de actividad.

**Límite**: Intro sobre un protagonista aún consulta su retrato en el clic, con el evento sin resolver.

## Qué probar

1. Guardar la partida y responder un evento del festín (0.16.3).
2. Que el evento siguiente del mismo festín también se lea.
3. Consultar a un protagonista y volver con Escape.

En el registro: `AACW1` seguido de `event_focus` con superficie `activity_event`.

## Sin lectura

El resto de la ventana de una actividad en curso: progreso, conclusión, lista de invitados, registro e intención.
