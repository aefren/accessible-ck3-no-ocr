# Vista de condado y cola de construcción (1.13.1)

Pedido del jugador (16 de diciembre de 2026, con una captura de la vista del condado de Ulster, posesión tribal de Dún Pádraig, con el botón del mercado «1st», +60 de producción y -3 de necesidades del mercado): «Revisa la parte de la vista de condados. Hay que corregir lo de las expresiones grandes y lo de la vista que falta implementar del condado». Preguntado qué faltaba entre la cola de construcción (coma), los caminos, el mercado de la posesión con sus necesidades e Intro sobre «Posesión seleccionada» (fallo conocido): «a las 4 que mencionas».

## 1. Expresiones gigantes: Arriba y Abajo enlazados

**Diagnóstico.** En el mod instalado, `window_county_view.gui` llevaba dos `onclick` de 478.066 y 447.619 caracteres (los botones `aac_co_down` y `aac_co_up` de la vista) y la construcción otros dos de 126.846 y 121.894. `Sheet.root_moves` escribía, para cada dato fijo, la cadena de presencia de todos los segmentos que le siguen: el tamaño crece con el cuadrado de los segmentos (102 en la vista de condado). `tests/test_expression_budget` pone el límite en 128 KB.

**Implementado.** `Sheet(linked=True)` (`tools/sheet_engine.py`): cada segmento tiene dos variables, `<prefijo>nx_<clave>` y `<prefijo>pv_<clave>`, con la primera entrada presente del segmento siguiente o anterior (o el vecino del vecino si no está presente). Se calculan en el propio `onclick` de Abajo y Arriba, antes del movimiento (`linked_statements`, sentencias en orden, como el precálculo de Re Pág y Av Pág), recorriendo cada categoría de atrás adelante. El movimiento desde un dato fijo es `GetVariableSystem.Get(Concatenate('<prefijo>nx_', cursor))` y se queda si está vacío; un cursor `empty:<categoría>` va a la primera entrada de su categoría. La vista de condado (`county_sheet.SHEET`) y la construcción (`county_building_sheet`) usan `linked=True`; las demás hojas no cambian.

Medido: el movimiento de la raíz de la vista pasa a 936 caracteres y la sentencia más larga a 749 (102 sentencias); en la construcción, 830 y 721 (45). `LinkedMovesTests` (`tests/test_sheet_engine.py`) recorre una hoja de prueba con datos ocultos, una lista en medio y dos categorías con los dos métodos y comprueba que dan el mismo recorrido y que el tamaño crece en línea.

## 2. Caminos, tamaño, mercado y producción

En `tools/county_sheet.py`, con los textos de los tooltips nativos (`window_county_view.gui`, `shared/cooltip.gui`):

- **Camino** (Posesión seleccionada, tras el terreno; `hbox_holding_road_indicator` y `road_tooltip`): `Province.GetHighestTierRoad`, con la condición nativa (válido y nivel mayor que 0, o mejorando, o deteriorándose). «Camino: <nombre>, nivel X de Y», «mejorando» o «deteriorándose»; Mayús+V lee los efectos del nivel, sus reglas, las rutas comerciales activas, cuándo cambiará y los demás caminos.
- **Tamaño del asentamiento** (antes del impuesto): nombre del nivel, nivel X de Y y tendencia mensual con su desglose (Intro lo despliega, `AccessProvinceSizeChange`); Mayús+V lee los efectos del nivel y el progreso.
- **Mercado de la posesión** (antes del impuesto; el botón `county_trade_market_button`): «Mercado: <nombre>. Prioridad N. Intro: ver el mercado». Intro abre la ventana del mercado (`OpenGameViewData('trade_market_window', TradeMarket.Self)`), que ya tenía hoja; Mayús+V arma `HOLDING_MARKET_PRIORITY_EXPLAINED` con la prioridad en el condado y la del condado. La hoja del mercado pasa antes que la vista en el registro (`campaign_sheets`) para tomar el foco encima de ella.
- **Producción** (Estadísticas, tras la prosperidad): cada bien producido con su cantidad (`HoldingView.GetProductionItems`) y la producción posible (`GetPotentialTradeGoodTypes`).
- **Necesidades del mercado** (tras la producción): «Necesidades sin cubrir de tus posesiones en <mercado>: N», cada necesidad con las variantes de F5 (`trade_sheet.NEED_VARIANTS`) y las ocultas tras «Y N más».

## 3. Intro sobre la baronía

El fallo conocido «Intro sobre "Posesión seleccionada" no hace nada» era la primera fila de la categoría (el nombre de la baronía), que no tenía acción. Ahora Intro hace el clic de su escudo (`DefaultOnCoatOfArmsClick(Title.GetID)`, dentro del contexto `HoldingView.GetTitle`). En las dos capitales de condado probadas, el escudo abrió la vista del título del condado: Salisbury → Earldom de Wiltshire en 0.4.4 y, en la prueba del jugador, Dún Pádraig → Earldom de Ulster. Falta una baronía que no sea la capital (en 0.7.4, el escudo de una baronía de Pestes abría la vista de la baronía). La fila lo dice: «… Intro: abrir el título del condado» (la primera versión decía «abrir el título»). Sin titular, igual.

## 4. Cola de construcción (coma)

`tools/build_queue_sheet.py`, hoja `build_queue` (`AACBQ1`, prefijo `aac_bq_`) de `window_build_queue.gui`. Su apertura es el `visible` nativo: `IsGameViewOpen('build_queue')` sin barbería ni ventana derecha. La sonda AACZ1 de la sesión a39d268f dio la vista de condado con todas las clases a 0: no es una ventana derecha y se ve a la vez que la cola. La cola va antes que la vista en el registro (toma el foco al abrirse encima; al cerrarse, lo recupera la vista) y declara las dos clases centrales (`CLASSES`) para no ceder ante sí misma: la sonda AACZ1 de la prueba del jugador dio «C1 I1 M0» con la cola abierta (la primera versión declaraba también la del mapa, sin medirlo).

- **Activa**: primero «Construcciones. Activa: N. Cola: M» (`BUILD_QUEUE_WINDOW_TITLE` y las etiquetas nativas): al abrir una hoja solo se dice su primer dato, y así la categoría existe también sin obras activas (la ventana oculta entonces el bloque, pero el motor abre siempre en la primera categoría fija). Después, las obras en curso con qué se construye, dónde (residencia y nivel, distrito nuevo en la posesión, o tipo de distrito en la posesión), el progreso (`GetConstructingProgress`, de 0 a 100) y el tiempo que queda.
- **Cola**: obras en espera con su puesto en la cola de su posesión (`GetLocalQueuePosition`); Mayús+V, `GetDetailsTooltip` («Esperando para empezar la obra: …»). Sin obras, `BUILD_QUEUE_NO_ITEMS`; al final, `QUEUE_EXPLANATION`.
- **Reserva**: una línea por categoría con la cantidad reservada; Intro pulsa el botón de la siguiente (ninguna, 100, 250, 500 y vuelta). Al final, `RESERVES_EXPLANATION`.
- En una obra, Intro es el clic nativo (`OnClick`, «Clic para seleccionar») seguido de `CloseGameView('build_queue')`, para que hable la ventana que abre el clic; Ctrl+Intro, el botón de cerrar (`OnCancelClick`, con `CanCancel` y `GetCancelTooltip`).
- Reordenar solo se puede arrastrando (`DropAbove`/`DropBelow` con `GetDraggedDatacontext`): sin equivalente de teclado, no se ofrece.

Los textos de la ubicación (`BUILD_QUEUE_ITEM_NAME_LEVEL`, `BUILD_QUEUE_ITEM_LOCATION_…_NO_TOOLTIP`) se arman en la hoja: `Localize` no recibe el contexto del widget. Cada tipo de obra tiene su productor (`lazy`), porque `GetDomicile` y `GetDistrict` son nulos en las otras.

Archivo nuevo en el paquete: `gui/window_build_queue.gui` (lista de copia sin hojas de `build_mod`, grupo `$script:BuildQueueFiles` de `dev-common.ps1` con su inventario anterior, `test-dev-install.ps1`, `TRANSLATED_OUTPUTS`). 31 frases nuevas en `gui_phrases_english_county.py` (23 de la vista y 8 de la cola); se retira `', sin titular'`, que ya no usa nadie (la baronía sin titular dice «, sin titular. Intro: abrir el título del condado»). `tests/translation_pending.json` cuenta los dos textos del contrato de la hoja (atajos del manifiesto, como en las demás).

## 5. Otros

- `campaign_sheets.FILTER_VIEWS` añade `('trade_planner', 'results')`: faltaba la categoría Resultados de la ruta de 0.11.1 y `test_every_sheet_with_edges_or_reset_is_listed_in_filter_views` fallaba ya en HEAD (su Inicio y el nativo, ir a la capital, actuaban a la vez).
- Versión 1.13.1 (`1.13.1-experimental`): el número lo decide el jugador.

## 6. Prueba del jugador y correcciones

Prueba del 16 de diciembre de 2026 (sesión `e9653490`, dos arranques; `reader.jsonl`, `debug.log` y `error.log`). **Confirmado por el jugador** (lo oyó y el registro lo muestra):

- Arriba y Abajo en la vista de condado y en la construcción del distrito: orden correcto en todas las categorías, filas ocultas saltadas, Abajo en la última fila la repite y Arriba vuelve. Re Pág y Av Pág, igual que antes.
- Producción («Fish +60.0», «Horses +22.0»), producción posible y necesidades del mercado («Unmet needs in your holdings in The Ulsterian Market: 1», «Cereals: missing 3.0»), que coinciden con la captura del jugador (+60 de producción, −3 de necesidad).
- Tamaño del asentamiento («Hamlet, level 1 of 10. Monthly Trend: +0.19»), Intro despliega su desglose; mercado con su prioridad, Mayús+V la explica e Intro abre la ventana del mercado.
- Intro sobre el nombre de la posesión abre la vista del título (del condado: ver la sección 3).
- La cola se abre con la coma desde la partida: «Constructions. Active: 0. Queue: 0.» (sin obras).

Visto en el registro, del juego: abrir el mercado o el título desde la vista cierra la vista de condado (AACZ1: solo `trade_market` o `title`), así que Escape vuelve a la partida. Los errores de localización de `error.log` al abrir la vista del título (`CAN_CREATE_TITLE_PIETY_LEVEL`, 2 × `CREATE_TITLE_TOOLTIP_GAIN`) son los ya anotados en 0.6.8 y 0.7.1, de crear la ventana. El camino no salió en Dún Pádraig: sin nivel ni cambio, el juego tampoco lo muestra.

**Corregido tras la prueba**:

1. Mayús+V sobre el tamaño decía «… Food Supply Required: +50 Settlement Size progress: 104», sin separar ni decir hasta dónde. Ahora, como el tooltip del modo de mapa del tamaño (`SETTLEMENT_SIZE_MAPMODE_SETTLED`): «… . Progreso del tamaño: X de Y. Tamaño base: Z» (`GetNextSizeLevelValue` y `GetProvinceSizeBaseline`).
2. El dueño del mercado (F5 y el botón del mercado) decía «Market owner: you (you)»: `GetShortUIName` ya da «tú» para el jugador. Ahora usa `GetNameNoTooltip`, el nombre de `MARKET_TT_MARKET_OWNER`, como el comandante de los ejércitos; debería decir «Dueño del mercado: Cathalán (tú)» (sin oír todavía). Venía de 0.10.3.
3. La fila del nombre de la posesión dice «Intro: abrir el título del condado» (sección 3).
4. La cola declara solo las dos clases centrales (sección 4).

## Verificación

**Comprobado técnicamente**:
- Módulos afectados, primera pasada (192 pruebas: `test_translation`, `test_expression_budget`, `test_sheet_engine`, `test_county_sheet`, `test_county_building_sheet`, `test_trade_market_sheet`, `test_build_queue_sheet`, `test_war_sheets` y las cuatro de versión): dos fallos de `test_translation`, la frase `', sin titular'` sin uso y los dos textos del contrato de la cola sin contar en `translation_pending.json`. Corregidos, la segunda pasada (`test_translation`, `test_expression_budget`, `test_build_queue_sheet`, `test_county_sheet`: 61 pruebas) es correcta. `test_expression_budget` pasó en las dos.
- `tests/test-dev-install.ps1`: 45 pruebas de instalación correctas (inventario con `$script:BuildQueueFiles`).
- Sobre una generación de prueba: `check_engine_api` sin funciones ausentes ni aridades distintas; `translate_gui` sin frases sin traducir en `window_county_view.gui` ni en `window_build_queue.gui`. La expresión más larga de la vista de condado es el publicador común (19.911 caracteres).
- Instalado (sesión `e9653490`) y arrancado con `start.bat` fuera del árbol de procesos de Claude: menú leído, `error.log` vacío tras cargar el menú (CK3 carga ahí toda la GUI: los tipos de `GetConstructingProgress`, pasado a `whole`, y de `GetLocalQueuePosition`, pasado a `IntToString`, se aceptaron), sin `console.cpp:1245` ni `protocol_error`.

Sin ejecutar: la suite completa.

**Correcciones tras la prueba, comprobado técnicamente**: `test_county_sheet`, `test_trade_market_sheet`, `test_build_queue_sheet`, `test_translation` y `test_sheet_engine` (90 pruebas; en la primera pasada, 8 errores de `test_trade_market_sheet` por un dato sin simular, `GetNameNoTooltip` del dueño, añadido a la prueba; después, sus 9 pruebas correctas). Sobre una generación nueva, `check_engine_api` sin funciones ausentes ni aridades distintas; las frases nuevas están en las localizaciones generadas.

**Pendiente de la prueba del jugador**: la cola con obras (la línea de cada obra, qué abre su clic nativo, Ctrl+Intro) y la reserva; Mayús+V sobre el tamaño y el dueño del mercado corregidos; Intro sobre el nombre de una baronía que no sea la capital (Bangor en Ulster), para ver en AACZ1 qué título abre. Un error con un objeto nulo solo aparecería con obras en la cola (`error.log`).

Prueba de la cola con obras, pospuesta por el jugador (16 de diciembre de 2026: «Lo de la cola agrégalo a los pendientes»). Todo cambia la partida de verdad:

1. Poner una obra en cola: Alt+X dos veces (vista de condado), Av Pág hasta Distritos, Intro sobre un distrito e Intro sobre el nivel siguiente (gasta oro).
2. En la cola (coma): Abajo por las obras; Mayús+V sobre una en cola (qué espera); Intro (clic nativo y cierre de la cola: qué ventana abre); Ctrl+Intro (cancela); Av Pág hasta Reserva, Intro (cambia la cantidad reservada).
3. En el registro: la línea de cada obra (ubicación, progreso y tiempo, puesto en la cola), la hoja que toma el foco tras el clic, `error.log` sin nulos.
