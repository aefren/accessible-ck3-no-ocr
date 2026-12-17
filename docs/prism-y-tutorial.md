# Voz con Prism y tutorial con las teclas del mod

Versión: sin asignar. El número lo decide el autor del mod (el último anunciado como siguiente arreglo es 1.13.1); `build_mod.VERSION` sigue en `1.13.0-experimental`.

## Pedido

Un jugador que usa el juego en polaco quiso adaptar el tutorial a las teclas del mod. Al probarlo: «nie chciało mi to działać na polskiej wersji… nic nie było czytane» (no funcionaba en la versión polaca; no se leía nada). Después: «jeszcze chcę żebyś Prisma dodał zamiast Tolk… ZDSR działa, nie NVDA… ale NVDA też powinno działać» (añadir Prism en lugar de Tolk; usa ZDSR, pero NVDA también debe funcionar).

## Diagnóstico

El silencio tenía dos causas independientes, ninguna ligada al idioma polaco.

1. **La campaña perdía el foco durante el tutorial.** La bienvenida del tutorial pone la variable de jugador `hide_ui_timeline` (junto con las demás `hide_ui_*`), y el `visible` nativo de `timeline_widget` la consulta. Hasta que la quita `lesson_basics_camera` (tutorial completo), `lesson_basics_quick_resources_time` (rápido) o `lesson_china_unpause` (China), la línea temporal no existe y con ella el latido `aac_timeline_alive` de `aac_campaign_clock`. Sin latido, `aac_campaign_owner` queda vacío: no hay foco de campaña, el aviso de la lección espera a un foco libre y Ctrl+Mayús+T no abre la hoja. Un recorrido de todos los `.gui` generados confirmó que solo el contenido de `timeline_widget` (el reloj y los cuatro botones nativos de velocidad) depende de `hide_ui_*`.
2. **Tolk no conoce ZDSR.** En `reader.jsonl` del jugador: `reader` nulo, `reader_unavailable` y cada anuncio `speech_rejected`. Con NVDA abierto, Tolk sí hablaba.

## Implementado

- `tools/campaign_clock.py`: `HIDDEN_BY_TUTORIAL`, la misma expresión que el `visible` nativo de `timeline_widget` sobre `hide_ui_timeline`.
- `tools/event_accessibility.py`: `aac_campaign_owner` vale `yes` con el latido o con la línea temporal oculta por el tutorial. Durante ese tramo la campaña sigue siendo la superficie efectiva (`meta_info` solo se ve con `IsDefaultGUIMode`), así que la lección se anuncia y se lee.
- `companion/speech.py`: Prism 0.18.4 (`mod/prism.dll`, MPL 2.0) sustituye a `Tolk.dll` y `nvdaControllerClient64.dll`. `prism_registry_create_best` elige el primer lector disponible por la prioridad de Prism (NVDA, …, ZDSR, JAWS…); un motor de voz (SAPI, OneCore) se descarta, como antes con `Tolk_TrySAPI(False)`. Voz y braille van por separado: ZDSR sin línea braille devuelve error interno en `prism_backend_braille` y `prism_backend_output` habría dado por fallido un anuncio ya hablado. Si el lector rechaza un anuncio (cerrado o cambiado con el juego en marcha) se suelta y se busca otro una vez; sin lector se vuelve a buscar en el anuncio siguiente. Todo el ciclo de Prism sigue en el hilo `AAC-Speech`. Los registros conservan `tolk_output`/`tolk_silence` (los leen `latency_report` y `check_character_probe`) con un campo nuevo `backend`; al cargar se escribe `speech_library_loaded` con la ruta y la versión.
- Instalador (`tools/dev-common.ps1`): `aac-runtime/mod/prism.dll` entra en el inventario y las dos DLL anteriores pasan a `RetiredFiles`; una instalación anterior se reconoce por `BeforePrismFiles` y pierde las DLL de Tolk al actualizar.
- `tools/build_release.py`: la comprobación del paquete carga `prism.dll` con las firmas de `speech.declare` e informa de su versión.
- Licencias: `LICENSES/prism/` con la licencia de Prism, su `NOTICE` de la etiqueta `v0.18.4` y las de los componentes que incluye; se retiran `LICENSES/LGPL-3.0.txt` y `LICENSES/LGPL-2.1.txt`. `THIRD-PARTY-NOTICES.md`/`COMPONENTES-DE-TERCEROS.md`, `STATUS.md`/`ESTADO.md` y `README.txt`/`LEEME.txt` del paquete hablan de lector de pantalla en lugar de solo NVDA.

## Pruebas

- `test_events.CampaignTransportTests.test_tutorial_hidden_timeline_still_gives_campaign_focus`: con `hide_ui_timeline` a 1 y sin latido, foco `campaign`; a 0, sin dueño. Falla sin el cambio.
- `test_speech` reescrito sobre un Prism falso: un solo hilo y orden de llamadas, UTF-8, fallo de braille de ZDSR sin rechazo, SAPI descartado, lector abierto más tarde, lector que deja de responder (ZDSR → NVDA), silencio con `prism_backend_stop`, biblioteca ausente, y las exportaciones reales de `mod/prism.dll`.
- `test_notifications`: el aviso encolado llega a `prism_backend_speak` sin interrumpir.
- Módulos afectados (`test_speech`, `test_notifications`, `test_campaign_clock`, `test_lesson_sheet`, `test_events.CampaignTransportTests`): 72 pruebas correctas. **Sin ejecutar**: la suite completa y `tests/test-dev-install.ps1`; el disco C del jugador se quedó sin espacio (la generación del payload de prueba falló con `No space left on device`).

**Comprobado en el juego (sesión `9791bcba`, CK3 en polaco, ZDSR abierto, NVDA cerrado)**: `dev-install.ps1` actualizó encima de la instalación con Tolk y dejó en `aac-runtime/mod` solo `prism.dll` (SHA-256 igual al del repositorio). Con `start.bat`: `speech_library_loaded` 0.18.4, `reader` ZDSR, «Kontynuuj» aceptado por ZDSR; al continuar el guardado del tutorial, «Lesson: Witaj w Crusader Kings III. Control Shift T to read it.» y «Campaign.»; Ctrl+Mayús+T leyó título, texto (con los caracteres polacos intactos), duración y «Rozpocznij w trybie zaawansowanym». Ningún `speech_rejected`, `reader_unavailable` ni error de protocolo; `error.log` vacío y sin `console.cpp:1245`. **Confirmado por el jugador con NVDA**: ver más abajo.

## Segundo pedido: el tutorial con las teclas del mod

Con la voz ya funcionando se propusieron cuatro decisiones y el jugador respondió «rób tak jak proponujesz, po polsku» (haz lo que propones, en polaco):

1. Indicaciones en polaco, además del inglés y el español del mod.
2. El texto del juego no se toca (fidelidad al juego): cada paso lleva debajo una fila «Z modem: …» («Con el mod: …») con las teclas del mod.
3. Los pasos de tooltips anidados avanzan con un botón propio. El mod ya cambia archivos que entran en la suma de comprobación del juego (`common`, `gui`, `localization` en `checksum_manifest.txt`), así que sustituir dos archivos de lecciones no añade efecto sobre los logros.
4. «Jugar el tutorial» con la elección de personaje en la bienvenida.

## Implementado (tutorial)

- **`tools/tutorial_hints.py`** (nuevo): 71 indicaciones en inglés, español y polaco. `STEPS` asigna una a 127 pasos guiados y `WIDGETS` a los consejos reactivos por la ventana, el modo de mapa o la vista que piden abrir (56). Escribe `localization/<idioma>/aac_tutorial_l_<idioma>.yml` con `AAC_TH_<paso>` para los 538 pasos de las lecciones del juego (266 con indicación, los demás vacíos) en los nueve idiomas del juego; los que no son inglés, español ni polaco reciben el inglés. Las indicaciones citan los botones del juego tal como se oyen en cada idioma («Dalej», «Siguiente») y las filas del mod en el idioma del mod (con el juego en polaco, inglés). Un paso de `STEPS` que desaparezca del juego detiene la generación; un paso nuevo de un parche no tiene clave y no muestra fila. Comprueba colisiones de hash con la localización del juego, como `gui_text`.
- **Hoja de la lección** (`lesson_sheet.py`): fila «Con el mod» tras la instrucción, visible solo si `Localize(Concatenate('AAC_TH_', Tutorial.GetStepKey))` no está vacío ni devuelve la propia clave. Siguiente deshabilitado la repite tras «Aún no puedes continuar» y la instrucción. La identidad de la lección incluye ahora `Tutorial.GetStepKey`: un paso y su `_complete` tienen el mismo nombre y número, y sin la clave el paso cambiaba en silencio.
- **«Continuar sin ratón»**: copias adaptadas de `00_tutorial_lessons_basics.txt` y `00_tutorial_lessons_china.txt` (hashes en `build_mod.HASHES`) añaden a `lesson_basics_quick_nested_tooltips`, `lesson_basics_tooltips_in_tooltips` y `lesson_china_nested_tooltips` una `gui_transition` `aac_continue` hacia el mismo paso que la transición nativa (`<paso>_complete`). La ventana nativa solo dibuja sus botones; la hoja la ofrece entre Atrás y Siguiente.
- **F1 durante el tutorial**: el F1 nativo está en `main_tabs`, que el tutorial oculta con `hide_ui_main_tabs` hasta la lección del reino. Un botón del HUD (`aac_lc_character_key`, atajo `character_window`) abre la ficha propia con `ToggleGameViewData('character', GetPlayer.GetID)` mientras `main_tabs` está oculto y el retrato no (`hide_ui_character_model` a 0), que es cuando la lección pide «haz clic en tu personaje».
- **Bienvenida** (`tutorial.py`): los personajes de `GetTutorialCharacters` son dos filas más, `play_first` y `play_second`, que se leen como «Rozpocznij samouczek: <nombre>, <título>». **Ctrl+Intro** sobre la enfocada llama a `GameSetup.OnPlayTutorial( BookmarkCharacter.Self )` desde su propio item; Intro sigue sin empezar nada. Sin All Under Heaven el segundo se lee como no disponible. `campaign_start.finish_surface` admite este receptor de Ctrl+Intro (`SHARED`) porque solo se habilita con `aac_window` en `tutorial`, excluyente con las ventanas de inicio de campaña. Los textos nuevos de la bienvenida (`AAC_TH_UI_*`) van en la misma localización; se retira del catálogo inglés de la GUI la descripción anterior.
- **Compañera** (`gui_diagnostics.LoadWatch`): Ctrl+Intro sobre un personaje del tutorial disponible dice «Starting the tutorial. It can take a few seconds.» (catálogo de voz, inglés y español). El juego genera la partida en el mismo fotograma (`Setting idler 'Bookmark'`) y la GUI no vuelve a emitir hasta la pantalla de carga, unos 19 s después: un aviso por el buzón del emisor del menú no llegaba a salir.
- **Instalador** (`tools/dev-common.ps1`): grupo `TutorialHintFiles` (nueve localizaciones y dos archivos de lecciones) con `BeforeTutorialHintFiles` para reconocer una instalación anterior; la desinstalación retira `common/tutorial_lessons`.

## Pruebas (tutorial)

- `test_lesson_sheet`: fila «Con el mod» y Siguiente que la repite; paso sin indicación o desconocido sin fila; «Continuar sin ratón» solo donde existe y pulsando su transición; F1 solo con `main_tabs` oculto y retrato visible; el paso `_complete` relee desde el título (falla sin el cambio de identidad). `TutorialHintsTests`: pasos existentes y tres idiomas, una clave por paso en cada idioma con su prefijo, transición añadida sin tocar el resto del archivo.
- `test_tutorial`: ocho controles de lectura; el único receptor que juega el tutorial es el Ctrl+Intro del item.
- `test_gui_diagnostics.LoadWatchTests`: aviso con Ctrl+Intro y sin plazo; ninguno con Intro, Ctrl+Mayús+Intro, personaje no disponible u otro foco.
- Ejecutados `test_tutorial`, `test_lesson_sheet`, `test_translation`, `test_expression_budget`, `test_shortcut_handoff`, `test_setup_foundations`, `test_campaign_start` y `test_gui_diagnostics`: correctos salvo `test_expression_budget.test_no_expression_exceeds_budget`, con dos expresiones de `window_county_view.gui` (447 619 y 478 066 caracteres, cursor `aac_co_`) sobre el límite de 128 KB. **Igual en HEAD**: una generación de una copia limpia de 6af2289 da las mismas cifras; no lo causa esta entrega.
- `check_engine_api` sobre la generación: 0 funciones ausentes y 0 aridades distintas.
- **Sin ejecutar**: la suite completa y `tests/test-dev-install.ps1` (disco C con 0,7-1,2 GB libres).

## Comprobado en el juego (CK3 en polaco, ZDSR)

- **Sesión `f0f05566`** (Continuar con el guardado del tutorial): la fila «Z modem: …» se lee en Witaj, Kamera, Przybliżanie i oddalanie, Zagnieżdżone podpowiedzi y su `_complete`, y Postacie. «Kontynuuj bez myszy» aparece entre Cofnij y Dalej; con Intro las instrucciones pasan a «Met» y aparece Pokaż ponownie. F1 en Postacie abrió la ficha y la lección pasó sola a «Oto ty»; Escape lleva a la ficha y la lee. Hallado: tras «Kontynuuj bez myszy» la hoja callaba → identidad con `GetStepKey`.
- **Sesión `d3895545`** (Nueva partida): la bienvenida lee la descripción nueva, «Rozpocznij samouczek: Pomniejszy król Murchad, Munster. Control Enter rozpoczyna ten samouczek.» y el segundo personaje como no disponible; Ctrl+Intro empezó el tutorial; tras «Kontynuuj bez myszy», «Lesson: Zagnieżdżone podpowiedzi.». Hallado: `play_0`/`play_1` no cumplían el formato de foco de AACD1 (`gui_diagnostic_error`) → `play_first`/`play_second`.
- **Sesión `cf2afd6b`**: sin errores de AACD1; Intro sobre el personaje no hace nada. El aviso de inicio por el buzón de la GUI no salió → aviso en la compañera.
- **Sesión `fb1b9136`**: «Starting the tutorial. It can take a few seconds.» al pulsar Ctrl+Intro, «Loading game» 19 s después y la lección.
- `error.log`: solo errores de datos del propio juego; sin `console.cpp:1245`.
- **Confirmado por el jugador** («działa», sesión `fb1b9136`, NVDA): Prism eligió NVDA y habló 162 anuncios sin ningún `speech_rejected` ni error de protocolo. Recorrió el tutorial rápido desde la bienvenida (Ctrl+Intro sobre Murchad, «Starting the tutorial», «Loading game») hasta la lección Cechy, con 15 filas «Z modem» y «Kontynuuj bez myszy». Sin `console.cpp:1245`. En `error.log`, 1088 «Data error in loc string 'SECONDARY_SPOUSES'»: la localización polaca del juego usa `Character.IsFemale` en esa clave y la ficha F1 (`character_sheet.py`, anterior a esta entrega) la pide con `Localize` sin contexto de personaje. Queda para la traducción al polaco.
- Método: el script de teclas de prueba pulsaba Ctrl, Mayús y T con 30 ms entre sí y a veces Ctrl+Mayús+T no llegaba (el `enabled` de la tecla evalúa `IsCtrlDown` una vez por fotograma). Con 250 ms entre modificadores funciona siempre, también justo después de Escape. No es un fallo del mod.

## Pendiente

- Solo se recorrió el tutorial rápido hasta Cechy. Las indicaciones del completo y de China están escritas sin recorrer paso a paso; en China, los pasos de la residencia retroceden si se cierra su ventana.
- El tutorial de China no se pudo empezar: este equipo no tiene All Under Heaven.
- Número de versión (lo decide el autor), suite completa y `test-dev-install.ps1` cuando haya espacio en disco.
