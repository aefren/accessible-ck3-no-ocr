# Eventos de las situaciones (0.10.4)

Pedido del jugador (8 de diciembre de 2026), con una captura del evento «The Dynastic Cycle — Tension» al empezar en China (marcador de 867, «Autumn of Virtue», Huáng Chāo): «Hay que trabajar en hacer visible estos eventos. En estos momentos no los puede leer el mod, revisa el registro».

## Diagnóstico (sesión dd376a37)

`reader.jsonl` muestra que el evento sí se detecta (superficie `fullscreen_event`, título «The Dynastic Cycle — Tension»), pero al bajar a la descripción la compañera la rechaza:

```
protocol_error: AACE1: Descripción de colección con caracteres de control.
tolk_output: This part of the event could not be read. The error was logged. You can go on with the arrows.
```

El mensaje crudo de `debug.log` empieza por `\x15ONCLICK:SITUATION_SUBREGION,0 \x15TOOLTIP:SITUATION_SUB_REGION,0 \x15L; China\x15!`: el enlace a la región de la situación. `_clean_description` solo retira tipos de enlace conocidos (un tipo desconocido o un id 0 siguen siendo un error, por seguridad), y estos dos no estaban; el `\x15` que quedaba hacía rechazar la descripción entera. El jugador no llegó a las opciones: su lectura sigue sin comprobar.

La tabla de enlaces del motor (las cadenas `TIPO,` de `ck3.exe` 1.21.1.1, junto a `tag_clickable_callbacks.cpp`) tiene 90 tipos; de las situaciones: `SITUATION`, `SITUATION_SUBREGION` (ONCLICK) y `SITUATION_SUB_REGION` (TOOLTIP).

Además, la ventana enseña bajo la descripción el widget de la situación (`event_window_widgets/event_window_widget_situation_info*.gui`, controlador `EventWindowCustomWidgetSituationInfo`, cuya única función es `GetSituation`): «You are in the Unaligned of The Dynastic Cycle.», «Inspect each icon to view details about the Situation.» y dos iconos con su nombre, «Tension Era» y «Unaligned». El mod no lo leía.

## Cambios

1. **Compañera** (`event_model.clean_event_text`): retira los enlaces `SITUATION`, `SITUATION_SUBREGION` y `SITUATION_SUB_REGION` con id numérico, **0 incluido** (la subregión es un índice, como RITE). En los demás tipos el 0 y los tipos desconocidos siguen siendo un error.
2. **Bloque de la situación** (`tools/event_situation.py`): como la Contienda ibérica (`event_accessibility.struggle`), un widget propio en la raíz de cada una de las cinco variantes escribe el texto en `aac_event_extra`, que la fila de descripción lee tras la narración. Solo mientras el evento tiene el foco (`event_accessibility.OWNED`), despachado con `TriggerAnimation` porque `Select_CString` no cortocircuita. Párrafos por variante:
   - genérica: la frase de inicio (`SITUATION_START_EVENT_DESC`);
   - ciclo dinástico: la frase de inicio, la era («Tension Era»), la descripción de la era (`SituationPhaseType.GetDesc`, el tooltip del icono) y «My Movement (Unaligned)» (cabecera del tooltip del movimiento, solo si estás en uno de los siete grupos, como el `visible` nativo);
   - Iglesia cristiana: la frase de inicio, el capítulo y tu poder en la Iglesia (`GetMyChurchPowerNoTooltip`, con la misma condición de grupo);
   - güelfos y gibelinos: su frase de inicio, la fase y su descripción;
   - Gran Estepa: la frase de inicio y los tres apartados (fertilidad, estaciones, migración).
   
   No se lee «Inspect each icon…», que es una instrucción para el ratón, ni los tooltips con variables de script (poder y líder del movimiento): el juego solo los evalúa al pasar el ratón y pueden apuntar a objetos nulos.
3. **Localización**: `Localize` no recibe el contexto del widget, así que seis claves nativas (`SITUATION_START_EVENT_DESC`, `GG_SITUATION_START_EVENT_DESC`, `GG_INFO_WINDOW_CURRENT_PHASE`, `DYNASTIC_CYCLE_WINDOW_CURRENT_ERA`, `DYNASTIC_CYCLE_EVENT_MY_MOVEMENT_HEADER`, `CHRISTIAN_CHURCH_EVENT_CURRENT_CHAPTER`) se copian a `aac_events_l_<idioma>.yml` como `AAC_EVENT_<clave>`, con los objetos cambiados por las variables `aac_sit_name`, `aac_sit_group`, `aac_sit_phase` y `aac_sit_movement`, que el estado captura antes.
4. **Contrato** (`event_contract.json`): las cinco variantes como salidas con su hash y los archivos de localización de situaciones de los nueve idiomas. El instalador las agrupa aparte (`$script:SituationFiles`, con `$script:BeforeSituationFiles` como inventario anterior aceptado): metidas en `EventFiles` desde el contrato, la primera instalación se negó («Incompatible installation inventory») porque ningún inventario conocido coincidía con el de 0.10.3. `test-dev-install.ps1` las retira con los demás grupos nuevos al simular versiones anteriores. Versión 0.10.4.

## Verificación

- **Comprobado técnicamente**: `test_events` reproduce el mensaje crudo de la sesión dd376a37 y lo lee («China is an immense and prosperous land…»), y simula el estado del ciclo dinástico con objetos falsos («You are in the Unaligned of The Dynastic Cycle.», «Tension Era», la descripción y «My Movement (Unaligned)»); generación correcta (sesión 24c52679); `check_engine_api` sin funciones ausentes ni aridades distintas. Módulos ejecutados: `test_events`, `test_description_icons`, `test_battle_summary_sheet`, `test_geography_text`, `test_lifestyle_sheets`, `test_lobby_text`, `test_main_tab_sheets`, `test_translation`, `test_war_choice_sheet`, `test_war_sheets`. **Fallo previo**: `test_events.CampaignCycleResumeTests.test_campaign_cycles_resume_on_show` (`aac_tk_basic_goods_focused`, de la hoja de Comercio), que falla igual sin estos cambios. Sin ejecutar: la suite completa y `test-dev-install.ps1`.
- **Instalado** (sesión e5b52e49) y juego lanzado con `start.bat`.
- **Sin probar por el jugador**: la descripción, el bloque de la situación y las opciones («Wealth and honor depend upon Heaven!»). Para repetir: nueva partida en 867, «Autumn of Virtue», un personaje de China; el evento sale al cargar.

## Primera prueba del jugador (sesión e5b52e49): «Sigue sin poder leerse»

- **Funciona**: el bloque de la situación llega entero al registro («You are in the Unaligned of The Dynastic Cycle.», «Tension Era», la descripción de la era y «My Movement (Unaligned)») y la opción se lee («Option 1 of 1. Wealth and honor depend upon Heaven!», «No immediate effects…»).
- **Fallo**: la descripción se rechazó otra vez entera (`AACE1: Descripción de colección con caracteres de control`). El bloque añade dos tipos de enlace más, que no estaban en la tabla de `ck3.exe` con la forma `TIPO,`: el grupo, `TOOLTIP:SITUATION_PARTICIPANT_GROUP_TYPE,undecided_movement`, y las fases, `TOOLTIP:SITUATION_PHASE_TYPE,dynastic_cycle,situation_dynastic_cycle_phase_instability` (clave de la situación y de la fase). `clean_event_text` los retira ahora (claves, no ids).
- **Comprobado técnicamente**: el mensaje crudo de esta sesión es `tests/fixtures/aace1_dynastic_cycle_0.10.4.bin` y `test_events.EventProtocolTests.test_situation_block_links_read_in_full` lo lee entero, sin ``.

## Segunda prueba (sesión 6239b007): «Otro evento que no se puede leer» y limpieza general

«The Dynastic Cycle — Advancement» (1066) se rechazó por otro enlace: `TOOLTIP:OBLIGATION_LEVEL,celestial_provinces,2`, en la descripción de la era. El jugador pidió evaluar el patrón para cubrir todos los eventos de una vez.

**Causa de fondo**: `_clean_description` solo retira tipos de enlace, formatos e iconos de listas cerradas y rechaza el texto entero ante cualquier otro. Cada tipo nuevo costaba una prueba del jugador, y en una opción impide elegirla.

**Cambio** (`event_model.clean_event_text`): en los eventos la limpieza sigue la gramática del motor, no una lista:
- enlace: `ONCLICK:` o `TOOLTIP:`, un tipo y argumentos sin espacios, separados por comas, y un espacio; es metadato delante de la etiqueta visible y se retira cualquiera;
- formato: `nombre` (con parámetros, `indent_newline:3`, `color:{…}`, o encadenado, `L;V;`) hasta el espacio, que es como CK3 lo lee: no se ve en pantalla;
- icono sin nombre en el catálogo: se dice su clave (`imperial_grace_icon`, «Imperial grace»); los parámetros de un icono (`gold_icon:big`) se ignoran;
- lo que quede suelto (un enlace con espacios en la clave, un carácter de control) se retira en lugar de rechazar el texto;
- sigue siendo un error lo que el motor no resolvió (`[`, `]`, `$`): no hay etiqueta que leer.

Lo no catalogado (tipo de enlace fuera de la tabla de `ck3.exe`, formato fuera de `textformatting.gui`, icono sin nombre, resto suelto) se anota en `event_model.unrecognized` y `main.py` lo escribe una vez por sesión en `reader.jsonl` (`event_markup_unrecognized`), para aprenderlo desde el registro y no desde una prueba del jugador. `_clean_description` seguía estricta en el menú de partida, los controles, las provincias y las fechas (`test_lobby_text`, `test_geography_text`) hasta la tercera prueba.

**Validación**: antes y después sobre (1) los 9 textos de evento crudos que quedan en los registros (`debug.log` de hoy, copias antiguas y `runtime/`): ninguna salida aceptada cambia y la descripción del ciclo dinástico se lee; (2) un corpus sintético con los 43.062 textos con formato o icono de la localización inglesa y española, convertidos a la forma del registro (`#` y `@` a U+0015 y U+0016, comandos `[…]` y `$…$` sustituidos): antes se rechazaban 642, ahora ninguno; la única salida aceptada que cambia es `T;V X`, que antes dejaba «V» suelto. Pruebas: `test_events.EventProtocolTests.test_any_wellformed_markup_reads_like_the_screen_and_is_logged` con el mensaje de esta sesión (`tests/fixtures/aace1_dynastic_cycle_advancement_0.10.4.bin`) y casos de enlace, formato, icono y restos nuevos; `test_events` (salvo el fallo previo de Comercio), `test_description_icons`, `test_lobby_text`, `test_geography_text`, `test_character_sheet`, `test_gui_diagnostics`, `test_collection_accessibility`, `test_latency_report`, `test_character_callback_probe`.

## Tercera prueba (sesión 235bb3c9): «Esta vez fue bien» y limpieza en todas las superficies

**Confirmado por el jugador**: «Tension» y «Advancement» se leen enteros (descripción, bloque de la situación con «My Movement (Unaligned)», opción), igual que «To Serve the Son of Heaven» y sus dos opciones. Sin errores de evento ni marcas sin catalogar.

**Fallo fuera de los eventos**: 16 errores en Nueva partida, al pasar a los personajes destacados de «A Never-Waning Moon» (Japón, 1066): sus descripciones traen `TOOLTIP:GLOSSARY,KAMPAKU_GLOSS`, `TOOLTIP:GLOSSARY,FUJIWARA_GLOSS`… y el formato `G;`, y `_clean_description` seguía estricta fuera de los eventos. Se oyó tres veces «Collection incomplete or not available». En `error.log`, 176 errores de script a la vez que la apertura del consejo (`GetCouncillorKurultaiMember` con personaje no válido), probablemente del juego; sin comprobar.

Pedido del jugador: «Aplica las correcciones. De paso elimina lo de loading que se repite mucho al elegir un personaje para iniciar una campaña. También lo de contar items (1 of 5) debe ir al final de todo, para no cortar el ciclo de descripción del personaje. Tampoco se debe decir avalable, se supone que es available» (se da por hecho que está disponible).

**Cambios**:

1. **Limpieza general en todas las superficies**: la gramática de enlaces, formatos, iconos y restos (con `unrecognized` y la tabla de tipos de `ck3.exe`, más `WAR`) pasa de `event_model` a `collection_model._clean_description`, que usan Nueva partida (AAC4), los controles de los menús (AAC5), el diagnóstico (AACD1), las hojas (`clean_sheet_text`), las provincias (AACP1) y el reloj (AACT1). Desaparecen las listas cerradas de tipos de enlace. `event_model.clean_event_text` solo la llama. `main.py` escribe `markup_unrecognized` (antes `event_markup_unrecognized`) para cualquier superficie.
2. **Nueva partida, fila**: «Nombre. No seleccionado. Pulsa Intro para seleccionar.», la descripción y, al final, «1 de 5.» (`collection_position`). Ya no se dice «Disponible»; si no lo está, «No disponible. No se puede seleccionar.».
3. **Nueva partida, carga**: al entrar en una sección se dice solo su nombre («Personajes destacados»), sin «Cargando colección. Puedes cambiar de sección…»; la recarga de la misma sección (tras Intro) no se anuncia: la fila que llega después ya lo dice todo. Si el foco pasa a otro control (Empezar, Elegir otro personaje…), al volver se dice otra vez el nombre.

**Validación**: antes y después sobre (1) los campos con marcas de todos los mensajes AAC de los registros, fixtures y evidencias (70 campos): 10 rechazos antes (los personajes de Japón, el ciclo dinástico, los requisitos de una conjura de estudio, la familia del examen imperial), 0 después, y ninguna salida aceptada cambia; (2) el corpus sintético de 43.062 textos: 647 rechazos antes, 0 después; solo cambia `T;V X`, como en los eventos. Las pruebas que exigían rechazar enlaces, formatos o iconos desconocidos (`test_lobby_text`, `test_geography_text`, `test_description_icons`, `test_collection_accessibility`) exigen ahora leer la etiqueta; `[`, `]` y `$` siguen siendo error. Pruebas nuevas: `test_unavailable_row_says_so_and_position_goes_last` y `test_section_name_once_and_silent_reloads`. **Sin confirmar** por el jugador.
