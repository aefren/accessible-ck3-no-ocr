# 0.11.0: segunda release pública

Pedido del jugador (8 de diciembre de 2026): «Prepara una nueva release. La 0.11. Revisa que se hizo desde la última release y muéstrame el mensaje que se colocará en la release. También asegúrate de quitar en status y estado la parte de que la vista de comercio (F5) no está disponible».

## Qué entra desde 0.10.0

La release anterior es `v0.10.0` (commit 065ce96, publicada el 6 de diciembre de 2026 como pre-release). Desde entonces hay cuatro entregas:

| Versión | Commit | Qué cambia | Estado |
|---|---|---|---|
| 0.10.1 | c8c5c8e | Los 984 iconos que define la GUI del juego, con su nombre del juego; «Cradled by Death» y «Far From Home» dejaban el evento sin salida. [iconos-eventos-0.10.1.md](iconos-eventos-0.10.1.md) | Confirmado por el jugador |
| 0.10.2 | ffdf663 | Hoja de Comercio (F5) desde el lado del gobernante y ventana del encargo de una ruta comercial. [comercio-0.10.2.md](comercio-0.10.2.md) | Confirmado por el jugador |
| 0.10.3 | 09b9c10 | Ventana del mercado y planificador de rutas, con «Mercados del mapa» para añadir mercados sin ratón. [comercio-0.10.3.md](comercio-0.10.3.md) | Mercado probado una vez; añadir mercados y crear la ruta, confirmado |
| 0.10.4 | f55035c | Eventos de las situaciones con su bloque, limpieza de los textos del juego por la gramática del motor en todas las superficies y cambios de Nueva partida. [situaciones-eventos-0.10.4.md](situaciones-eventos-0.10.4.md) | Ciclo dinástico de China probado; Nueva partida, sin confirmar |

El instalador solo cambia en `dev-common.ps1`: los grupos de inventario de Comercio, el encargo, el mercado y las situaciones, que permiten actualizar sobre las instalaciones anteriores.

## Cambios de esta entrega

- **Versión 0.11.0** (`VERSION = '0.11.0-experimental'`), para que coincida con la etiqueta `v0.10.0`; el paquete se llama `accessible-ck3-no-ocr-0.11.0`. Las cuatro pruebas de versión (`test_front_menus`, `test_interaction_menu_outliner`, `test_neighbors_sheet` y `test_station_probe`) esperan la nueva.
- `STATUS.md`, `ESTADO.md`, `KEYS.md` y `ATAJOS.md` dicen 0.11.0; `KEYS.md` y `ATAJOS.md` seguían en 0.10.3 y `build_release.check_docs` no los habría aceptado.
- **Comercio ya no figura como no disponible**: el punto 2 de «What cannot be done yet» / «Lo que todavía no se puede hacer» deja solo la cola de construcción y los caminos. Lo retirado decía que no se podían añadir a una ruta mercados distintos del de la capital, que ya se puede desde 0.10.3 (confirmado por el jugador), y nombraba la pestaña de experiencia comercial y el lado del mercader, que siguen sin leerse: `KEYS.md` y `ATAJOS.md` lo dicen en la sección de Comercio, y la fila de F5 de «Lo que ya se puede hacer» dice «desde el lado del gobernante».
- **F5 confirmado**: el jugador lo da por probado («El F5 ya está probado. Solo no se puede usar cuando un personaje no tiene tierras. Dalo por confirmado»). La fila de Comercio de `STATUS.md` y `ESTADO.md` pasa de «Sin confirmar» a «Probado» y dice que, como en el juego, F5 no se abre con un personaje sin tierras salvo que sea mercader (`tab_trade` de `hud.gui`: `HasRule('profit_trade_routes')` o `IsLandedRuler`). Las filas de la ventana del mercado y del planificador no cambian.
- **Notas de la release**, solo en inglés, en [release-notes-0.11.0.md](release-notes-0.11.0.md). Primera versión con la estructura de las de 0.10.0; el jugador la pidió corta («Es una release note, no un readme»): solo lo probado, sin la presentación del mod ni la lista de lo no disponible (está en `STATUS.md`), y Nueva partida como «mejorada» sin detalles. De las situaciones solo se nombra el ciclo dinástico de China, el único probado; la limpieza general de textos fuera de los eventos y lo corregido sin probar del mercado y el planificador no se nombran. Queda la sección «Updating from 0.10.0», comprobada en un perfil desechable.

## Comprobaciones

- **Pruebas de versión**: `test_front_menus`, `test_interaction_menu_outliner`, `test_neighbors_sheet` y `test_station_probe` (65) correctas. Sin ejecutar: la suite completa y `test-dev-install.ps1`.
- **Paquete de prueba**: `python -B tools/build_release.py` armó `accessible-ck3-no-ocr-0.11.0/` (182 MB) y su zip (18 MB): mod 0.11.0-experimental para CK3 1.21.1.1, sesión fb25aef6, Python 3.12.0, 16 módulos de la compañera; `check_docs` y la búsqueda de rutas del perfil, correctas. Se armó con el árbol sin commit (`dirty: true`): el que se publique se rehace tras el commit y tendrá otra sesión.
- **Actualizar desde el paquete publicado** (el zip local de 0.10.0 coincide con el de GitHub: mismo tamaño y SHA-256 `47a6701b…`; la carpeta es la que se armó con él), en un perfil desechable con espacios y «ñ» (`dlc_load.json` con otro mod y una partida): `app/tools/dev-install.ps1` de `accessible-ck3-no-ocr-0.10.0` instala 0.10.0; el de 0.11.0 instala encima sin desinstalar («Installation finished: … 0.11.0-experimental»); el `dev-uninstall.ps1` de 0.10.0 se niega con «Incompatible installation inventory» y deja los 231 archivos del perfil igual; reinstalar 0.11.0 funciona y su desinstalación deja `dlc_load.json` byte a byte como estaba, la partida y nada del mod. El `dev-start.ps1` de 0.10.0 no se ejecutó: llama a la misma `Read-DevReceipt` antes de abrir CK3, así que se niega igual. Es lo que dicen las notas en «Updating from 0.10.0».
- **Perfil real**: instalado con el `dev-install.ps1` del paquete 0.11.0 sobre la instalación de desarrollo 0.10.4, y arrancado con `start.bat` fuera del árbol de procesos de Claude: CK3 y la compañera en marcha con la sesión fb25aef6. Pendiente de la prueba del jugador.

## Para publicar

Pendiente de la autorización del jugador: commit, etiqueta `v0.11.0` y pre-release en GitHub con las notas y el zip. El paquete se rehace después del commit para que `app/aac-release.json` registre ese commit sin cambios pendientes (`dirty: false`). Solo se sube `main`.
