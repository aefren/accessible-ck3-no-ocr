# 0.15.0: quinta release pública

Pedido del jugador (2 de enero de 2027): «Prepara la nueva release. La 0.15. Debe contener todos los cambios desde la 0.14, como que la compañera es más rápida, la accesibilización de varias vistas, la lectura completa de la vista que se abre con la M, la posibilidad de enfocar links en esa vista, entre otras. El mensaje debe ser corto, sin tecnicismos, que para eso ya está la documentación. Primero revisa y actualiza si es necesario la documentación en los dos idiomas. Luego me muestras el mensaje que irá en la release para revisarlo.»

## Numeración

La release anterior es `v0.14.0` (commit f1979c7, 21 de diciembre de 2026). Después hubo entregas internas de la 0.15.0 a la 0.31.2 que no se publicaron. La pública es la **0.15.0** y las reúne todas. Hay, por tanto, dos 0.15.0: la interna del 24 de diciembre de 2026 (docs/elegir-y-sucesion-0.15.0.md) y esta. El código y los documentos de entrega conservan los números internos; las guías de jugador, no.

`VERSION` pasa de `0.31.2-experimental` a `0.15.0-experimental`, como en la 0.14.0, con las cuatro pruebas de versión. El mod no cambia respecto a la 0.31.2.

## Documentación de jugadores

Revisadas las dos parejas (STATUS y ESTADO, KEYS y ATAJOS) contra AGENTS.md, docs/pruebas-pendientes.md, el registro de hojas y el manifiesto. Cambios, iguales en los dos idiomas:

- **Versiones**: KEYS y ATAJOS seguían en 0.24.0. Lo «nuevo de 0.16.0» a «0.31.2» pasa a 0.15.0, lo de 1.13.1 a 1.13.8, a 0.14.0, y lo de 0.10.4, a 0.11.0: son las releases en las que llegó al jugador.
- **Sección nueva**, «Novedades desde la 0.14.0», con la lista completa. El mensaje de la release remite a ella.
- **Faltaba** el buscador de personajes (C) en STATUS y ESTADO. C y V faltaban en la lista de teclas que abren ventanas.
- **Recuento**: «más de 70 ventanas» pasa a «más de 100» (106 hojas registradas, 101 sin las cinco de pausa).
- **Estados que no seguían las pruebas**: conceder un título, probado; galardones, buscar vasallo, crear un título y «Cambiar ley», probados en parte.
- **Fallos conocidos**: se añaden los de docs/pruebas-pendientes.md que el jugador puede encontrarse, con su salida si se conoce.
- **Aviso sobre CK3 1.21**: reescrito con lo probado en 1.21.2. Falta revisar la residencia.
- **ATAJOS y ESTADO** citan las etiquetas como se ven con CK3 en español: «Cambiar ley», «Sufriendo asalto» y «Ningún casus belli elegido».

README.txt, LEEME.txt y los avisos de terceros no necesitaban cambios.

## Mensaje de la release

En inglés, en [release-notes-0.15.0.md](release-notes-0.15.0.md). Solo nombra correcciones de fallos que tenía la 0.14.0; los que aparecieron y se corrigieron entre entregas internas no salen. Tampoco nombra la sucesión ni la ventana de una actividad en curso, que no se han probado en una partida.

## Comprobaciones

- `build_release.check_docs`: correcto para 0.15.0-experimental y CK3 1.21.x.
- Pruebas de versión: `test_front_menus`, `test_station_probe`, `test_interaction_menu_outliner` y `test_neighbors_sheet` (73), correctas.

El 2 de enero de 2027 el jugador aprobó el mensaje y pidió todas las pruebas, que no se pasaban desde la 0.14.0:

- **Suite completa**: 1633 pruebas, 1 fallo. `test_war_sheets` no esperaba la ventana «Change law» (`law_change`, 0.31.0) entre las que mantienen visible `meta_info`. Corregida la lista, el módulo pasa entero (24). No se repitió la suite: solo cambió esa prueba.
- **`tests/test-dev-install.ps1`**: 55 casos, correctos tras corregir dos fallos de la propia prueba. No quitaba la ventana de la 0.31.0 al simular versiones antiguas, y quitaba dos veces las ventanas añadidas desde la 0.15.0 interna. Se añade el caso de actualizar desde 0.30.1. El instalador no cambia.
- **`test-dev-start.ps1`** (12), **`test-dev-logs.ps1`** (8) y **`test-dev-game-root.ps1`** (13), correctas.
- **Actualización real** en un perfil desechable: `install.bat` del zip publicado de la 0.14.0 (mismo SHA-256 que el de GitHub), `install.bat` de un paquete de ensayo de la 0.15.0 dos veces y `uninstall.bat`. Quedan instalados 265 archivos, idénticos a los del paquete y sin restos de la 0.14.0. Al desinstalar, `dlc_load.json` vuelve a su contenido original. El perfil del jugador no cambió.
- **`check_engine_api`** sobre el paquete de ensayo: 0/0/0 y 0 vistas desconocidas.

- **`test-domicile-install.ps1`**, sin ejecutar: compara dos paquetes antiguos (0.5.9 y 0.5.10) que ya no se conservan.
- **Instalada y lanzada** en el perfil del jugador, sesión `d1099ba9`: el menú principal se lee por NVDA y el jugador continuó su partida. `error.log` estaba vacío al cargar la interfaz; lo que aparece después es del propio juego y no nombra al mod. Ningún `console.cpp:1245`.

## Publicación

El jugador aprobó el mensaje («El mensaje está bien») y la publicación («Sí, publícala»): commit, paquete, etiqueta `v0.15.0` y release en GitHub con las notas y el zip. El paquete se arma después del commit, para que `app/aac-release.json` lo registre sin cambios pendientes (`dirty: false`). Solo se sube `main`.
