# Tutorial con teclado en 1.13.8 experimental

21 de diciembre de 2026. Integración de la parte del tutorial del [PR 3 de mojsior](https://github.com/aefren/accessible-ck3-no-ocr/pull/3), commit `e7e0952`, sobre `1630c74`. Se conserva la implementación de Prism de 1.13.7. CK3 de referencia 1.21.2.

## Instalación y estado

**Actualización instalada el 21 de diciembre de 2026.** Tras añadir «Iniciar tutorial» a Nueva partida, se preparó e instaló la misma versión experimental con la sesión `c89ff93d-65c0-4f59-844e-c26eefbc07a0`. Se verificaron el recibo, la activación y la presencia de `bookmarks/show_tutorial` en el manifiesto instalado. Se evaluó el mensaje AAC2 generado con las etiquetas de CK3 en inglés y español. La instalación se hizo con el juego cerrado.

**Primera instalación del 21 de diciembre de 2026.** `dev_install.bat` reutilizó la generación preparada y registró el mod en `dlc_load.json`. Se verificaron el recibo y el manifiesto instalado de la sesión `64285bc9-99c2-463a-b098-f52dc6805fbb`, con versión `1.13.8-experimental` y 282 pasos con indicación. CK3 permaneció cerrado por petición del jugador. Este identificador corresponde a la instalación. La prueba posterior corresponde a la actualización indicada arriba.

Para el recorrido con lector, consultar [Iniciar el tutorial](../ATAJOS.md#iniciar-el-tutorial) y [Lecciones del tutorial y mensajes](../ATAJOS.md#lecciones-del-tutorial-y-mensajes).

## Flujo y límites

Si CK3 omite la bienvenida, Arriba desde el resumen de Nueva partida enfoca «Iniciar tutorial». Intro llama al botón nativo `play_tutorial` de `frontend_bookmarks.gui` y su acción `GameSetup.OnShowTutorialPrompt`. También se llega con Izquierda desde las demás secciones. Abajo desde el resumen sigue llevando a Atrás. El mod limpia el foco anterior del tutorial para volver al título, conserva el foco de Nueva partida y espera a que CK3 muestre el diálogo. El diagnóstico del botón es `bookmarks_tutorial`. Ctrl+Intro sobre esa fila no inicia una campaña con una selección anterior. No se modifica `pdx_settings.txt` ni se restablecen los consejos.

La bienvenida de Nueva partida recorre el título, la introducción, la recomendación, los dos personajes y Cerrar. El Ctrl+Intro de cada personaje llama a la acción nativa dentro de su fila de `GameSetup.GetTutorialCharacters`. Se comprueban la ventana, el foco, los modificadores, el índice y, en China, All Under Heaven. Sin la expansión, la segunda fila se anuncia deshabilitada. La compañera anuncia el intento de inicio al recibir la tecla, porque generar la partida puede bloquear la GUI. El aviso por sí solo no demuestra que la partida se haya cargado.

La campaña conserva el foco cuando el tutorial oculta la línea temporal. F1 abre la ficha propia mientras el retrato esté visible y las pestañas principales ocultas. La identidad de la lección incluye `Tutorial.GetStepKey` para releer un cambio de paso aunque se mantengan el título y el número.

La fila «Con el mod» complementa el texto de CK3. Intro en Siguiente deshabilitado repite la instrucción y la indicación. En los pasos de ayudas anidadas del tutorial rápido, completo y de China, «Continuar sin ratón» activa una transición al mismo destino que la condición original. El generador comprueba ese destino antes de modificar las copias de las dos lecciones. No se simulan clics ni se modifican los originales.

## Diferencias respecto al PR

- Los catálogos de `gui_text` proporcionan español e inglés. Los demás idiomas usan inglés para el mod y conservan el idioma del juego para la narración original. Las claves por paso se escriben en `aac_ui` y pasan la comprobación común de colisiones.
- En CK3 1.21.2, 282 de los 538 pasos tienen una indicación. Varios pasos comparten el mismo texto. Se añadieron 16 respecto del PR, entre ellas interacciones, situaciones, ayudas emergentes y el planificador de rutas. Los tres consejos de la cola de construcción explican la tecla coma. La cobertura incluye avisos de límites, por ejemplo la selección del destino de migración y el icono de inspiración. Una indicación no garantiza que la acción pueda completarse con teclado.
- El inventario añade solo dos archivos en `common/tutorial_lessons`. Las sondas copian las lecciones sin cambios y conservan los textos de bienvenida. El instalador reconoce el inventario anterior y elimina la carpeta de lecciones al desinstalar si queda vacía.

## Prueba del jugador

El jugador confirmó que el tutorial funciona bien. En la sesión `c89ff93d`, el registro muestra Arriba e Intro en «Start Tutorial», Ctrl+Intro sobre Qín Guān y la lectura de las indicaciones «With the mod» en China. Se llegó a la lección «Liege». Queda por confirmar el recorrido completo de las tres modalidades.

## Recorrido de comprobación con lector

1. Con el lector activo, abrir Nueva partida desde el menú principal y recorrer la bienvenida cuando aparezca. Probar Intro sobre un personaje y comprobar que se mantiene el diálogo. Cerrar el diálogo. Desde el resumen, pulsar Arriba e Intro. Verificar que se anuncia el título, cerrar y repetir con Intro. Comprobar que Abajo vuelve al resumen y otro Abajo enfoca Atrás.
2. Sin All Under Heaven, comprobar que Ctrl+Intro en China no inicia la partida ni anuncia una carga. En el personaje de Irlanda, comprobar el aviso de inicio y la llegada a la primera lección.
3. Pulsar Ctrl+Mayús+T y recorrer las filas. En Irlanda, tras la explicación, el primer botón inicia el tutorial completo y el segundo el rápido. Comprobar que Escape devuelve el foco a la partida y Ctrl+Mayús+T recupera la lección. Probar Siguiente deshabilitado, Atrás y Repetir cuando estén disponibles.
4. En las ayudas anidadas, activar Continuar sin ratón y comprobar que se relee el paso completado. En la lección del personaje, abrir F1 con las pestañas ocultas y recuperar el foco tras cerrar la ficha.
5. Repetir en el tutorial completo y, con la expansión activa, en China. Comprobar los consejos de la cola y del comercio. Revisar los anuncios de la compañera y los errores de CK3 tras cada sesión.

La prueba del autor del PR alcanzó Rasgos en el tutorial rápido.

## Comprobación técnica

- Pasaron 234 pruebas seleccionadas de Python en el conjunto principal. La prueba adicional de Ctrl+Intro se ejecutó por separado y pasó con ambos personajes, el DLC activado y desactivado, modificadores incorrectos y un cambio de ventana pendiente.
- `tests/test-dev-install.ps1` pasó los 47 casos en perfiles desechables, incluida la actualización desde el inventario de 1.13.7. La sesión normal fue `4da262cc`, la de colecciones `3511f28c` y la de personajes `8dd3b715`. En las tres se comprobó que las claves del tutorial del idioma polaco tenían los mismos textos que en inglés. Las dos sondas conservan los archivos de lecciones originales byte a byte.
- `tests/test-dev-start.ps1` pasó los 12 casos de arranque simulado. `python tools/check_engine_api.py` sobre la generación normal detectó cero funciones ausentes y cero discrepancias de argumentos. La comprobación de documentos de `build_release` pasó.
- `dev_prepare.bat` generó la variante normal y una segunda ejecución la reutilizó. Se verificaron los nueve archivos de interfaz y las dos lecciones preparadas. Después se instaló con `dev_install.bat` sin iniciar CK3.
- El control de literales de traducción vuelve a descontar los mensajes internos de error que ahora recibe `contract_hashes`. La lista de pendientes refleja la bajada previa de dos a un literal en `speech.py`, sin cambios en el código de voz de Prism.

No se ejecutó la suite completa de Python.

Para la reapertura de la bienvenida pasaron las 123 pruebas seleccionadas de test_campaign_start, test_shortcut_handoff, test_tutorial, test_gui_diagnostics, test_setup_foundations, test_collection_accessibility, test_translation y test_expression_budget. El evaluador comprobó dos reaperturas, el foco al regresar, el bloqueo de Ctrl+Intro y la cesión de Intro durante cambios de ventana.
