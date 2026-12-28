# Cierre al planear un festín y Escape en las ventanas del título (0.16.1)

28 de diciembre de 2026. Pedido del jugador: «Hay dos cosas que corregir. VUelve a leer el registro. CK3 se cerró cuando planeaba un festín.»

Estado: **corregido y probado en una partida** el festín y la historia del título. Sin probar: añadir ley, buscar vasallo y la fila «ya estás allí».

## 1. CK3 se cerraba al planear un festín

- **Qué pasó** (sesión `97895095`): Mayús+F9, Festín, Ctrl+Intro sobre «Plan Feast» a las 04:06:26. CK3 falló a las 04:06:27 (`crashes/ck3_20261228_040626`, acceso inválido, `ck3.exe+127145b`).
- **Qué lo delata**: la pila guarda un mensaje `AACPN1` a medio construir. La función del fallo la llama solo el envoltorio registrado como `ActivityPlanner.GetTotalEstimatedTravelDays`.
- **Causa**: esa función lee la fecha de la última fase planificada sin comprobar que haya alguna. La lista estaba vacía. La fila «Destino» exigía `HasNextDestination`, que no garantiza que haya fases. Ningún archivo de la interfaz de CK3 usa esa función.
- **Antigüedad**: la fila viene de 0.7.16, no de los invitados de 0.16.0.
- **Corrección**: `TravelPlanData.GetFinalDestination.GetEstimatedArrivalDate.GetTimeDiffFromNow`, como en `window_travel_planner.gui`, con la misma condición. Sin destino pendiente se lee el texto del juego que dice que ya estás allí; antes el cursor iba a una fila inexistente.

## 2. Escape en la historia del título

- Escape lo recibía el cierre de la vista del título, que cierra las dos ventanas. Es el fallo de los pretendientes de [0.6.12](pretendientes-foco-0.6.12.md).
- Ese cierre cede ahora también con la historia o añadir ley (`aac_th_open`) y con buscar vasallo (`aac_fv_open`). En la partida solo se observó en la historia; en las otras dos es preventivo.
- Sin comprobar: buscar vasallo abierto desde la vista de condado, que tiene su propio cierre.

## Comprobaciones

- Pasan los once módulos afectados: `test_title_sheet`, `test_activity_sheets`, `test_realm_windows`, `test_realm_sheet`, `test_translation`, `test_sheet_engine`, `test_expression_budget`, `test_front_menus`, `test_neighbors_sheet`, `test_interaction_menu_outliner` y `test_station_probe`.
- `check_engine_api`: ninguna función ausente y ninguna con argumentos distintos. La función del cierre ya no está en la ventana generada.
- Antes de instalar no se reprodujo el cierre: la causa sale del volcado y del ejecutable.
- **Sin ejecutar**: la suite completa y `tests/test-dev-install.ps1`.

## Prueba del jugador (28 de diciembre de 2026)

Sesión `22efc015`, `reader.jsonl` hasta las 19:54:31 UTC.

- **Historia del título** (19:51:10): se abre y se leen dos filas; Escape (19:51:15) vuelve a «Title history. Enter: open it». Otro Escape (19:52:00) cierra el título y vuelve a F2. **Corrección comprobada.**
- **Festín** (19:52:25 a 19:53:53): planificador, tipo («Murder Feast, not available»), cinco lugares, Loch Garman elegido, «Destination: Leinster. Estimated travel: 35 days», intención, «Manage guests (12)», «Honorary Guest: nobody», platos y coste. Ctrl+Intro lo empezó («Travel Begins»). **Sin cierre.**
- **Registros**: sin `console.cpp:1245` ni volcados nuevos. `error.log` tiene 117 errores del guion `slander_scheme.txt` de CK3, ninguno de la interfaz. Hay dos «Failed to read key reference» de `start_activity_command` al empezar el festín (04:53:52, hora local); la actividad empezó igual. Causa sin determinar.

### Observado, sin corregir

- (Corregido en [0.16.2](eventos-actividad-0.16.2.md).) El destino dice el condado («Leinster») y no la baronía elegida («Loch Garman»): la fila usa `Province.GetName`; la lista de lugares, `GetBaronyNameExplicitlyNoTooltip`.
- A las 19:54:24, con la barra lateral abierta y el juego en marcha, se abrió una ventana sin lectura y la hoja quedó en espera hasta Escape. CK3 cargaba entonces jarras y copas: puede ser la ventana del festín en curso, que no tiene lectura. El registro no la identifica. El jugador la confirmó después: era el evento «Making Time» ([0.16.2](eventos-actividad-0.16.2.md)).

## Qué falta probar

1. «Gestionar invitados» y elegir un invitado de honor.
2. Escape en añadir ley y en buscar vasallo.
3. Planear una actividad donde ya estás.
