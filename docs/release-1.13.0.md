# 1.13.0: tercera release pública, para CK3 1.21.2

Pedido del jugador (16 de diciembre de 2026): «Prepara una release de la nueva versión del mod, la 1.13. Dime que novedades traería y muéstrame un borrador del documento que aparecerá en la vista de la release». Tras el primer borrador: «Elimina lo de que el mod aún no a sido probado. Aun que no debería sacar un mod sin probar, en este caso es urgente, ya que sin este actualización nadie lo podría jugar y por lo tanto no reportarían nada. Si hay algún error tras probarlo, saco la 1.13.1».

## Qué entra desde 0.11.0

La release anterior es `v0.11.0` (commit 0dcb178, publicada el 8 de diciembre de 2026). Desde entonces hay una entrega:

| Versión | Commit | Qué cambia | Estado |
|---|---|---|---|
| 0.11.1 | 432ed6a | El mod pasa a CK3 1.21.2: cinco funciones retiradas por el parche (ejércitos automáticos, resumen de F3, nombrar a un hijo, distritos) y lo nuevo en ventanas que ya se leían (rutas automáticas de F5, Resultados de la ruta del planificador, selector de monopolio de una interacción, tipo de distrito, «cuando puedas pagarlo» e impedimentos de construcción, tropas contratadas de una república). [port-ck3-1.21.2-0.11.1.md](port-ck3-1.21.2-0.11.1.md) | Comprobado técnicamente; en el juego solo consta la carga de una partida (sesión 1ffed69b: «Campaign.», sin errores) |

El commit 0aa555c (borrar la generación tras instalar) solo afecta a `dev_install.bat`: el borrado está detrás de `-not $script:DevRelease` y no toca el `app/payload` del paquete. El instalador no cambia desde `v0.11.0` (`dev-common.ps1` igual, mismo inventario).

Por qué es urgente: con CK3 1.21.2 el paquete 0.11.0 no se puede usar. Su comprobación de versión, ejecutada contra la instalación del juego, dice «This version of the mod is for CK3 1.21.1.1 and your game is CK3 1.21.2. You need a version of the mod for your version of the game.»

## Cambios de esta entrega

- **Versión 1.13.0** (`VERSION = '1.13.0-experimental'`), por decisión del jugador: pidió «la 1.13» y, ante la pregunta del número, respondió que tras un fallo sacaría «la 1.13.1». Se mantiene el sufijo `experimental`. El paquete se llama `accessible-ck3-no-ocr-1.13.0` y la etiqueta será `v1.13.0`. Las cuatro pruebas de versión (`test_front_menus`, `test_interaction_menu_outliner`, `test_neighbors_sheet` y `test_station_probe`) esperan la nueva. Los comentarios «(0.11.1)» del código y las pruebas no cambian: son historia.
- `STATUS.md`, `ESTADO.md`, `KEYS.md` y `ATAJOS.md` dicen 1.13.0 (`build_release.check_docs` lo exige).
- **Lo nuevo de 1.21.2 en el estado**: 0.11.1 lo describió en `KEYS.md` y `ATAJOS.md` pero no en las filas de lo que ya se puede hacer. `STATUS.md` y `ESTADO.md` lo añaden como **sin confirmar** (la categoría del documento para lo hecho y comprobado con las pruebas pero no usado en una partida): el tipo de distrito, «cuando puedas pagarlo» y los impedimentos en la vista de condado; las rutas automáticas en F5; Resultados de la ruta en el planificador; el monopolio en las interacciones sobre un monopolio existente (`UsesTradeMonopolyTarget`, por ejemplo romperlo). El aviso sobre la versión 1.21 sigue diciendo que la adaptación a 1.21.2 solo se comprobó con las pruebas automáticas: el pedido del jugador se refería al texto de la release. La fila de la ventana del encargo sigue diciendo que su monopolio no se lee: es otra ventana (`interaction_trade_market.gui`, `monopoly_pending` en `trade_interaction_sheet.py`).
- **Notas de la release**, solo en inglés, en [release-notes-1.13.0.md](release-notes-1.13.0.md). Misma estructura que las de 0.11.0. A petición del jugador no dicen que lo nuevo no se ha probado en una partida; por eso entran como novedades las rutas automáticas, Resultados de la ruta, el monopolio y la construcción, que el primer borrador dejaba fuera por la regla de nombrar solo lo probado. La cita del aviso de 0.11.0 sale de ejecutar su `launch_manifest.py` (va a la salida de error, que `start.bat` muestra). «Updating from 0.11.0» no dice que los archivos viejos dejen de funcionar: con el mismo inventario, el `start.bat` y el `uninstall.bat` de 0.11.0 leen el mod instalado y seguirían sirviendo, pero se recomienda usar la carpeta nueva.
- `README.md` y `AGENTS.md` con su sección de 1.13.0.

## Comprobaciones

- **Pruebas de versión**: `test_front_menus`, `test_interaction_menu_outliner`, `test_neighbors_sheet` y `test_station_probe` (65) correctas. Sin ejecutar: la suite completa y `test-dev-install.ps1`.
- **Paquete de prueba**: `python -B tools/build_release.py` armó `accessible-ck3-no-ocr-1.13.0/` (183 MB) y su zip (18 MB): mod 1.13.0-experimental para CK3 1.21.2, sesión 0abd677d, Python 3.12.0, 16 módulos de la compañera; `check_docs` y la búsqueda de rutas del perfil, correctas. Se armó con el árbol sin commit (`dirty: true`): el que se publique se rehace tras el commit y tendrá otra sesión.
- **Actualizar desde el paquete publicado** (el zip local de 0.11.0 coincide con el de GitHub: 19.149.594 bytes y SHA-256 `1f7115c2…`), en un perfil desechable con espacios y «ñ» (`dlc_load.json` con otro mod y una partida): el `dev-install.ps1` de 0.11.0 se niega con CK3 1.21.2 («This version of the mod is for CK3 1.21.1.1 and your game is CK3 1.21.2…», «Nothing was installed») y no toca el perfil. Como el instalador de 0.11.0 ya no puede instalar, el estado de partida se preparó con la `Install-DevPayload` de su propio paquete (0.11.0 instalada, 231 archivos). El de 1.13.0 instala encima sin desinstalar («Installation finished: … 1.13.0-experimental for CK3 1.21.2»). La comprobación de arranque de 1.13.0 y la del `start.bat` de 0.11.0 aceptan la instalación: las dos leen el manifiesto instalado. El `dev-uninstall.ps1` de 0.11.0 la desinstala (mismo inventario) y deja `dlc_load.json` byte a byte; reinstalar 1.13.0 y desinstalar con el suyo deja `dlc_load.json` byte a byte, la partida y nada del mod. Ningún `dev-start.ps1` se ejecutó en el perfil desechable: abriría CK3.
- **Perfil real**: instalado con el `dev-install.ps1` del paquete 1.13.0 sobre la instalación de desarrollo 0.11.1, y arrancado con su `start.bat` fuera del árbol de procesos de Claude (`Invoke-CimMethod`): CK3 y la compañera en marcha con la sesión 0abd677d, el menú principal se lee («Continue»), `error.log` vacío y sin `console.cpp:1245`. Pendiente de la prueba del jugador.

## Para publicar

Pendiente de la autorización del jugador: commit, etiqueta `v1.13.0` y release en GitHub con las notas y el zip. El paquete se rehace después del commit para que `app/aac-release.json` registre ese commit sin cambios pendientes (`dirty: false`). Solo se sube `main`.
