# Elegir en decisiones e interacciones, y la sucesión (0.15.0)

24 de diciembre de 2026. Pedido del jugador, sobre la [investigación de vistas pendientes](investigacion-vistas-pendientes-2026-12-24.md): «Empieza por los siguientes: 1. Decisiones que piden elegir personaje, condado, rito, dogma, lugar sagrado y otros […]. 2. Elegir título, artefacto, distrito u hombres de armas en la ventana común de interacciones […]. 3. Una sola hoja para cinco ventanas: revocar título, conceder títulos, chantaje, puesto del consejo y puesto de la corte […]. Y de paso, como es importante, lo de leer la vista de sucesión, cuando muere el gobernante.»

Estado: **implementado y comprobado técnicamente**. Probada en parte en una partida la ventana de conceder un puesto de la corte; lo demás, sin probar (al final).

## 1. Decisiones que piden elegir (`decision_detail_sheet.py`)

- Once widgets `decision_view_widget_select_*.gui`: personaje, condado del señorío, rito, dogma, lugar sagrado, ruta comercial, mercado, artefacto, edificio, categoría de bienes y monopolio. Todos usan `select_scope_object`, con la misma lista y otro tipo de objeto. `SELECT_WIDGETS` da para cada archivo su contexto y su nombre.
- Se manejan como las opciones de 0.7.6: Intro elige y Ctrl+Intro pulsa el botón de la ventana.
- De los 41 usos, 34 tienen un segundo paso, uno es de prueba y seis no tienen vista propia: mejorar una ciudad, maldecir a un enemigo, enviar una misión legatina, erigir un jachkar, ungir un artefacto y sacrificar riqueza. En esas seis el widget sale en la vista por defecto, y la lista se lee también ahí (`WIDGET_VIEW`).
- **Sin lectura y sin aviso**: crear una orden sagrada (11 usos), revocar el arriendo de una orden (1), elegir reino (3) y elegir condado o baronía de un título del señorío (2). Son otros widgets.

## 2. Objetivos en la ventana común de interacciones (`interaction_parts.py`, `interaction_sheet.py`)

- `targets()` da para título, artefacto, hombres de armas y distrito el elegido (o que falta), el rótulo y la lista. Sustituye a «Elegir otro: lectura pendiente». Intro llama a la selección nativa y cierra la lista desplegable, como el clic.
- Los títulos dicen si tienes un derecho, si son capital de un mercado, si tienen posesiones arrendadas y si están sin crear o sin titular.
- El juego no marca en la lista qué hombres de armas están elegidos: se oyen en su dato.
- La hoja pasa a `linked=True`. Su expresión más larga baja de 110.283 a 20.021 caracteres.

## 3. Cinco ventanas, una hoja (`interaction_choice_sheet.py`, `AACIC1`)

| Ventana | Lista | Lo propio |
| --- | --- | --- |
| Revocar título | Títulos, varios a la vez | Nuevo tamaño de dominio |
| Conceder títulos | Títulos, varios a la vez | Filtro de títulos recientes, dominio y gobierno |
| Chantaje o exponer | Secretos, con el anzuelo que darían | Exponer no muestra respuesta |
| Puesto del consejo | Puestos, con quién lo ocupa y tu habilidad | Sin efectos |
| Puesto de la corte | Puestos, con la aptitud y el salario | Sin efectos |

- Una variante por ventana con las mismas variables, como llamar a la guerra. Ctrl+Intro envía desde cualquier fila y el botón nativo cede Intro.
- Intro hace el clic y relee la fila. El cursor no se mueve aunque aparezcan o desaparezcan efectos.

## 4. Sucesión (`succession_sheet.py`, `AACSU1`)

`window_succession_event.gui` tiene dos raíces con el mismo contexto: la ventana y la de elegir otro destino. Cada una lleva su variante de la hoja, y la primera calla con `IsSelectDestinyOpen`.

- **Sucesión**: el encabezado (muerte, destronamiento, retiro o fin de la partida), las dos descripciones del juego, el personaje con los años jugados, el heredero (parentesco, en guerra, sin heredero propio) y los botones. Sin heredero: la dinastía, elegir otro personaje, observar y salir.
- **Títulos**: heredados y perdidos, estos por heredero. **Linaje**: los personajes jugados. El juego los pone en pestañas animadas; la hoja, en categorías.
- **Continuar es Ctrl+Intro**. Llama a la animación nativa `ruler_transition_reset`, que es la que cierra la ventana. Los siete botones nativos que heredan Intro o cambian de ventana lo ceden.
- **Elegir otro destino**: cada candidato con su tipo, edad, parentesco, si tiene tierras, dificultad y sus tres aspectos más interesantes (`list_text`: la fila se lee cuando termina de reunirlos). Intro elige o quita. En los destinos al azar solo se lee el tipo: el juego no dice quién es y la hoja tampoco.
- La misma ventana puede mostrar solo el linaje (`IsLineage`), fuera de una sucesión. Entonces la hoja no consulta al fallecido, Ctrl+Intro no continúa nada y dice que Escape la cierra. En la sucesión no hay Escape nativo y no se anuncia.
- Los datos del heredero, del fallecido y de la dinastía cuelgan de contenedores que solo existen con su condición (`lazy`): leer un objeto nulo puede cerrar CK3.
- `event_contract.json` ya incluía este archivo. El generador de eventos toma la versión con hoja y le añade su guarda.

## 5. Instalador, idioma y registro

- 16 archivos nuevos en `$script:ChoiceFiles` (`dev-common.ps1`), con la comprobación del inventario anterior. Una instalación de 0.14.0 se actualiza.
- Los textos nuevos tienen traducción inglesa en `gui_phrases_english_sheets.py`, con los términos del juego.
- Registro de hojas: `succession` tras las confirmaciones del juego e `interaction_choice` antes de la ventana común. Son 81 hojas.

## 6. Comprobaciones

- Generación completa con CK3 1.21.2 y `check_engine_api`: ninguna función ausente y ninguna con argumentos distintos.
- Módulos de prueba que pasan: `test_succession_sheet` (10, nuevo), `test_interaction_choice_sheet` (7, nuevo), `test_interaction_sheets`, `test_main_tab_sheets`, `test_sheet_engine`, `test_character_sheet`, `test_translation`, `test_expression_budget`, `test_neighbors_sheet`, `test_front_menus`, `test_interaction_menu_outliner`, `test_station_probe`, `test_events`, `test_county_sheet`, `test_courtier_item`, `test_battle_summary_sheet`, `test_war_choice_sheet`, `test_war_sheets`, `test_vassal_election_sheets`, `test_royal_court_sheet`, `test_activity_sheets`, `test_trade_sheet`, `test_trade_market_sheet`, `test_trade_planner_sheet`, `test_raid_sheet`, `test_proposals_memories`, `test_title_sheet`, `test_pause_menu_sheet`, `test_pause_save_load`, `test_core` y `test_dev_payload`.
- Instalado en el perfil habitual (sesión `286b5464`) y arrancado con `start.bat` fuera del árbol de procesos de Claude: el menú se lee y `error.log` queda vacío.
- **Sin ejecutar**: la suite completa y `tests/test-dev-install.ps1`, que se pasan cuando los pide el jugador. El segundo tiene un caso nuevo, actualizar desde 0.14.0; solo se ha comprobado que su sintaxis es válida.

## 7. Qué mirar en la primera prueba

- `reader.jsonl`: `AACIC1` y `AACSU1` con texto al abrir cada ventana. `AACZ1`: qué clases activan; se declararon sin sonda.
- `error.log`: `pdx_data_factory`, `jomini_eventtarget` y `console.cpp:1245`.
- Sucesión con un evento abierto a la vez: el evento conserva el foco y la sucesión debe leerse al cerrarlo.
- Sin heredero: que el emisor siga activo. El HUD no lo condiciona a que haya jugador, pero no se ha visto en una partida.

## 8. Primera prueba del jugador (28 de diciembre de 2026)

Sesión `97895095`, `reader.jsonl`, 18:39:32 a 18:40:00 UTC.

- **Conceder un puesto de la corte**, a Gwenllian ferch Bleddyn: se abre, dice «Select a Court Position» y se leyeron dos de los cinco puestos («Personal Physician, aptitude Terrible, salary Gold. 0.12/month» y «Caravan Master, aptitude Average»). Escape devolvió el foco a su ficha. No eligió puesto ni envió.
- **Conceder títulos** aparecía como no disponible en el menú de interacciones (18:39:10): entonces el jugador tenía un solo condado.
- **Sin abrir**: las otras cuatro ventanas, la sucesión, los selectores de decisiones y los objetivos de la ventana común.
