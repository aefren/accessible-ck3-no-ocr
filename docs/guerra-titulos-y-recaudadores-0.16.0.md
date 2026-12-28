# Guerra, títulos, conjuras, recaudadores e invitados (0.16.0)

24 de diciembre de 2026. Pedido del jugador, tras ofrecerle seis grupos de vistas pendientes: «Si, implementa también la 1 y 2. También de la 3, creo que se ueden implementar los recaudadores y lo de las conjuras. También lo de los invitados.» Se prueba junto con la [0.15.0](elegir-y-sucesion-0.15.0.md).

Estado: **implementado y comprobado técnicamente**. Probados en una partida la historia del título y el motivo de no poder nombrar heredero; lo demás, sin probar (al final).

## Hojas nuevas

| Ventana | Hoja | Cómo se abre | Ctrl+Intro |
| --- | --- | --- | --- |
| Resultado de una guerra | `war_results_sheet` (`AACWR1`) | La abre el juego | La da por vista |
| Asedio | `siege_sheet` (`AACSI1`) | La abre el juego al seleccionar un asedio o un ejército que asedia | Asalta o detiene el asalto |
| Elegir comandante | `commander_sheet` (`AACSC1`) | «Cambiar comandante» en la hoja del ejército | Nombra, recluta a un invitado o quita al actual |
| Nombrar heredero | `designate_heir_sheet` (`AACDH1`) | «Nombrar heredero» en F2, Sucesión | Nombra al elegido |
| Buscar vasallo | `find_vassal_sheet` (`AACFV1`) | Vista de título o de condado | Crea un noble y le da el título |
| Historia del título y añadir ley | `title_child_sheet` (`AACTH1`), dos variantes | Vista de título | Añade la ley elegida |
| Agente de una conjura | `scheme_agent_sheet` (`AACSA1`) | Un puesto vacío en Intriga (F7) | Invita |
| Jurisdicciones tributarias | `tax_sheet` (`AACTX1`) | F2, Resumen | Despide al recaudador (el juego confirma) |
| Recaudador, decreto y contribuyentes | `tax_slot_sheet` (`AACTC1`), tres variantes | La hoja anterior | Nombra, aplica, quita o asigna |
| Invitados de una actividad | `guests_sheet` (`AACGU1`) | Planificador de actividades | Quita a un invitado de honor |

En Intriga, las conjuras propias pasan a tener sus puestos de agente debajo y una fila de invitación automática. El planificador de actividades lee además los invitados de honor.

## Decisiones

- **Un clic nativo que actúa al momento va con Ctrl+Intro**, e Intro abre la ficha: comandante y agentes. Donde el juego tiene un botón de confirmar, Intro elige.
- **Buscar vasallo cede G y H.** Crean un noble y le dan el título sin confirmación, y nada lo anunciaría.
- **El resultado de una guerra no ofrece minimizar.** Ningún `.gui` vuelve a abrir la ventana. Por lo mismo, el rival se lee pero Intro no abre su ficha.
- **Contribuyentes**: las dos pestañas del juego son dos categorías. Ctrl+Intro actúa solo sobre los marcados de la categoría en la que estás.
- **Objetos que pueden faltar** (titular de una época, rival, recaudador, defensor, agente, ley elegida): se leen en filas que solo existen con ellos. La primera versión de la historia consultaba la casa en épocas sin titular; la prueba lo detectó y se corrigió.
- `main_tab_sheet.adapt_beating(states=False)`: apertura solo por latido, para raíces sin `_show` ni `_hide` propios.
- El asedio tiene dos `_show`. La marca de la hoja va en el que fija `siege_view_open`.
- La compañera rechaza una categoría ajena al contrato: el de `tax_slot` reúne las de sus tres variantes.

## Sin lectura

- `window_tax_slot_assign_vassal` (asignar un vasallo desde su propia lista): lo mismo se hace en Contribuyentes.
- `window_change_law` (ley de sucesión de todo el señorío).
- La lista de invitados de una actividad ya empezada: la hoja está preparada, pero ninguna hoja abre la ventana todavía.
- La intención en una actividad, los títeres, los grandes proyectos y el buscador de personajes, que no se pidieron. Tampoco cancelar una conjura.
- El mérito de cada candidato al buscar vasallo (gobierno administrativo).

## Tamaño de la interfaz

De 81 a 91 hojas, `hud.gui` pasa de 9,34 a 11,74 MB. La expresión más larga sube de 25 a 29 KB (tope de la prueba: 64 KB) y la suma de cuadrados del mod, de 6,5e11 a 7,7e11. Es la métrica que siguió el pico de memoria en [0.7.14](pico-memoria-arranque-0.7.14.md); aquel pico venía de dos expresiones de 1,1 MB. En el primer arranque, el pico de memoria reservada fue de 8,75 GB, igual que en 0.7.14 (8,6 a 8,9 GB). El crecimiento sigue siendo con el cuadrado de las hojas: el coordinador de foco que propone ese documento es lo que conviene hacer antes de añadir otro lote grande.

## Instalador

Diez archivos nuevos en `$script:RealmWindowFiles` (`dev-common.ps1`), con la comprobación del inventario de 0.15.0. Asedio, buscar vasallo y contribuyentes ya eran salidas del generador de eventos.

## Comprobaciones

- Generación completa con CK3 1.21.2 y `check_engine_api`: ninguna función ausente y ninguna con argumentos distintos.
- Módulos de prueba que pasan: `test_realm_windows` (25, nuevo), `test_realm_sheet`, `test_army_sheet`, `test_main_tab_sheets`, `test_title_sheet`, `test_activity_sheets`, `test_county_sheet`, `test_raid_sheet`, `test_courtier_item`, `test_sheet_engine`, `test_character_sheet`, `test_war_sheets`, `test_war_choice_sheet`, `test_vassal_election_sheets`, `test_interaction_sheets`, `test_interaction_choice_sheet`, `test_succession_sheet`, `test_battle_summary_sheet`, `test_translation`, `test_expression_budget`, `test_neighbors_sheet`, `test_front_menus`, `test_interaction_menu_outliner`, `test_station_probe`, `test_core` y `test_dev_payload`.
- Tipos de retorno de las funciones con números, textos e identificadores: coinciden con el volcado `data_types`. Las variantes de `title_child` y de `tax_slot` generan el mismo HUD.
- Instalado en el perfil habitual (sesión `97895095`) y arrancado con `start.bat` hasta el menú: `error.log` vacío, sin `pdx_data_factory`, `jomini_eventtarget` ni `console.cpp:1245`.
- **Sin ejecutar**: la suite completa y `tests/test-dev-install.ps1`, que se pasan cuando los pide el jugador. El segundo tiene un caso nuevo, actualizar desde 0.15.0.

## Qué mirar en la primera prueba

- `reader.jsonl`: texto de cada protocolo nuevo al abrir su ventana. `AACZ1`: qué clases activan; se declararon sin sonda.
- `error.log`: `pdx_data_factory`, `jomini_eventtarget` y `console.cpp:1245`.
- Resultado de una guerra con F1 u otra hoja abierta: debe tomar el foco y devolverlo al cerrarse.
- Cerrar comandante, heredero y agentes con Escape: el foco vuelve a la hoja de la que salieron.

## Primera prueba del jugador (28 de diciembre de 2026)

Sesión `97895095`, `reader.jsonl` hasta las 19:05 UTC. Campaña de 1066 con el conde Murchad de Dubhlinn.

- **Historia del título** (18:34:22): se abre y dice «History of Earldom of Dubhlinn: 7 changes». Se oyeron las filas 1 a 5, con fecha, titular, transferencia y casa. No llegó a las dos últimas ni pulsó Intro sobre un titular.
- **Fallo, corregido en [0.16.1](festin-y-escape-0.16.1.md)**: Escape (18:34:46) llevó a F2, «Earldom of Dubhlinn. Enter: open the title», y no a la vista del título. En los pretendientes, Escape (18:36:10) sí volvió a «4 claimants». Causa probable: Escape lo recibe el cierre de `window_title.gui`, que ejecuta `TitleViewWindow.Close` y `CloseHistory`. Es lo que se corrigió para los pretendientes en [0.6.12](pretendientes-foco-0.6.12.md), con `enabled` mientras están abiertos. Falta la misma cesión con `aac_th_open`; añadir ley usa esa misma variable y puede fallar igual.
- **Nombrar heredero** (18:36:38): «Not available», y Mayús+V dice que falta la autoridad absoluta de la corona. La ventana no se abrió.
- **Sin abrir**: resultado de una guerra, asedio, comandante, buscar vasallo, añadir ley, agentes, jurisdicciones tributarias e invitados. En Ejército, los ejércitos automatizados impedían reclutar a mano (18:44:56).
- **Registros**: sin `console.cpp:1245`. `error.log` tiene 57 errores de guion de los archivos de CK3 (49 de `00_debug_interactions.txt`) y algunos de personajes ajenos; ninguno de la interfaz ni de localización.
