# Prisioneros de la Corte y desglose del oro (0.29.0)

Pedido del jugador (2 de enero de 2027, captura de la Corte, pestaña Prisoners, con un preso): «Es necesario terminar la accesibilidad de esta vista. Se debe mostrar todo lo que se ve, y se debe acceder a todas las opciones disponibles.»

## Investigado

En el registro de la sesión `535dc6e1`, la pestaña de la captura decía dos frases: «Mass Actions: Alt+1 Mass Ransom, Alt+2 Mass Release, Alt+3 Mass Execute» y «Paltoi, In House Arrest, Imprisoned for 2 days». Faltaba:

- la opinión (−25) y los iconos del retrato;
- los cuatro botones del preso: pedir rescate, liberar, ejecutar y las interacciones de prisión. No se podían pulsar;
- que Mass Ransom estaba apagado, y por qué: se anunciaba como disponible;
- en el tooltip del oro, los ingresos y gastos por conceptos. Alt+Z y Mayús+V solo daban el total y el balance.

El aviso «Enemy Combatants Captured» de la misma captura ya se leía.

`window_court.gui` tiene dos diseños. Hasta cuatro presos (`MAX_PRISONER_COUNT_GRID`) son tarjetas. Con más, es una lista con habilidades, casa, rasgos, fe, cultura, orden, filtros y una casilla por preso que lo deja fuera de las acciones masivas.

## Orden de lectura

Primero los presos y después las acciones masivas, como en la ventana.

| Línea | Qué dice con los datos de la captura | Teclas | Mayús+V |
| --- | --- | --- | --- |
| Nombre | «Paltoi, In House Arrest, Imprisoned for 2 days, opinion −25» y los iconos | Intro: ficha | relación, desglose de la opinión y cada icono |
| Habilidades * | las cinco | Intro: ficha | desglose |
| Casa, rasgos, fe y cultura * | «Lowborn» si no tiene casa | Intro: ficha | cada rasgo |
| Acciones masivas * | «Included in Mass Actions» o «Excluded…» | Intro: cambiar | tooltip |
| Rescatar, liberar, ejecutar | «Ransom Paltoi, not available», «Release Paltoi. Ctrl+Enter» | **Ctrl+Intro** | tooltip del botón |
| Interacciones de prisión | el menú del juego, filtrado | Intro | |
| Mass Ransom, Mass Release, Mass Execute | «not available» o sus teclas | Ctrl+Intro, o Alt+1, 2 y 3 | a quién afecta o qué falta |
| Recuento * | «Prisoners: 3 of 7», y si hay filtros | | |

\* Solo con más de cuatro presos, como en la ventana.

Ctrl+Arriba y Ctrl+Abajo saltan de preso a preso. Con más de cuatro, Av Pág lleva a «Sort and filter prisoners», con el orden y los 13 filtros, y X los restablece.

## Decisiones

- **Ctrl+Intro en los botones que cambian algo.** Intro nunca lo hace. Las acciones masivas tienen textos de confirmación en el juego («Release 3 characters from your dungeons»); en su archivo de textos (`prison_window_l_english.yml`) no hay nada parecido para un solo preso. En la prueba, «Execute» abrió la ventana de la interacción antes de actuar (sesión `f17b15f5`).
- **Cada botón lleva el nombre del preso** y lo repite al pulsar Ctrl+Intro («Release Paltoi»). Arriba entra en los botones del preso anterior sin pasar por su nombre, y una ejecución no se deshace.
- **Un botón apagado dice el motivo** al pulsar Ctrl+Intro, y también en Mayús+V. La acción no se envía.
- **La edad** no está en las tarjetas y solo se dice en la lista larga, donde sí está.
- **Cuando entra o sale un preso, el cursor vuelve al principio** y se dice la pestaña. Sin eso, tras liberar al único preso las flechas callaban. Solo ocurre con el cursor en esta pestaña, y no mientras la ventana rehace la lista.
- **Si otra persona ocupa la fila** porque cambia el orden, el cursor vuelve al nombre y lo lee. El cursor es una posición: sin esto, la tecla habría actuado sobre alguien que no se ha leído.
- **Menú de interacciones.** Es el que abre Mayús+Intro, con la categoría de prisión. Lo lee la hoja de siempre (`AACJ1`).
- **Oro, tesoro y trueque** (Alt+Z, Mayús+V): tras el total se leen los ingresos y los gastos con su total. Solo el primer nivel del desglose (regla de 0.26.1).

## Piezas

- `prison_rows.py`: las filas, las acciones masivas, el recuento y los filtros. `court_sheet.py` las pone en la pestaña y copia el desplegable de orden para leer su criterio.
- `sheet_engine.RowAction.ready`: una línea puede esperar a un dato (los rasgos) sin desaparecer de la lista. Con `leaps`, Ctrl+Arriba y Ctrl+Abajo funcionan también desde las líneas de acción.
- `courtier_item.house_line` y las etiquetas de `character_list_controls`: dos listas de la misma ventana, cada una con sus filtros.
- `campaign_summary.Entry.flows`: dos lectores de lista (`list_text`) que trabajan al pedir el desglose.

**Regla**: la identidad de un lector no puede salir del sello del mensaje. El productor cambia el sello antes de montar el texto y el lector deja de reconocer su petición. Se copia al pulsar la tecla (`aac_summary_flow`). Lo encontró la prueba simulada: se habría oído «Loading».

## Tamaño

Los widgets de la hoja pasan de 1,36 a 2,72 MB de texto, casi todo por los 13 filtros, que solo trabajan con la pestaña abierta. La expresión más larga pasa de 29 a 39 KB, con un límite de 128.

## Comprobaciones

**Comprobado técnicamente**: pasan los módulos afectados, con 16 pruebas nuevas, y `check_engine_api` da 0/0/0. Comparado con el paquete de 0.28.1, solo cambian la ventana de la Corte, el HUD, la limpieza de variables del menú y los textos: las demás listas de personajes salen idénticas. **Instalada y lanzada**, sesión `f17b15f5`: llega al menú principal con `error.log` vacío. No se pasaron la suite completa ni `tests/test-dev-install.ps1`.

**Confirmado por el jugador** («Lo probé, funciona.»), sesión `f17b15f5`, con el mismo preso de la captura. En el registro: la línea del preso con su opinión −25, sus cuatro botones, las tres acciones masivas, el motivo de «Ransom» y el desglose del oro, con las mismas cifras que la captura (+3.5 y −6.0). **«Execute» no actúa al momento**: Ctrl+Intro abre la ventana de la interacción («Execute, to Paltoi»), con sus efectos, y Escape vuelve a la misma línea. Sin errores del mod ni `console.cpp:1245`.

**Liberar, confirmado en el registro** de la misma sesión (31 minutos de partida, 21:11 UTC): «Release» abre «Negotiate Release, to Paltoi» con sus efectos y sus opciones. Al enviarla, «Prisoner Released» y «Prisoners 0. Your Dungeons contain no important Prisoners.», con las flechas vivas.

**Sin probar en partida**: rescatar (estuvo apagado toda la partida), las interacciones de prisión, hacer una acción masiva y la lista de más de cuatro.

**Fallo encontrado en ese registro, sin corregir**: Alt+Z puede decir una unidad de más: «Gold: -27» y el juego «-26». `campaign_summary.resource` redondea (`whole`) y la barra corta (`GetPlayer.GetGold|0`).
