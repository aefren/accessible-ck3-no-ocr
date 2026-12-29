# Cargar una partida desde el menú de pausa: 0.18.5

## Fallo observado

Sesión `8ea458bb-7664-49a4-a1c6-8560fa79155b` (29/12/2026, 0.18.4 con `-ViewProbe`, sin `-debug_mode`):

- 21:54:17 y 22:02:03: «Continuar» desde el menú principal. Las dos partidas hablaron con normalidad.
- 22:04:01: menú de pausa, «Cargar partida», `autosave_exit` y Ctrl+Intro. La partida cargó (`AAC_LOBBY1 … created` a las 22:04:08 e `initialized` a las 22:04:10).
- Desde ahí hasta las 22:06:05, cuando el jugador salió al menú principal, **ningún** mensaje `AAC…` en `debug.log`. F1 abrió la ficha nativa a las 22:04:19. La compañera siguió viva y registrando teclas. En el menú principal volvió a hablar.

No es un fallo de 0.18.4. El historial de la consola guardado en `out/historial-consola/` tiene otras tres cargas hechas desde la pausa: dos callaron (sesiones `ceaa5020` y `b46f2571`) y una habló (`b46f2571`). Las dos sesiones que callaron siguen con un CK3 recién abierto. Es intermitente, y por eso constaba como probado.

## Causa

El emisor único de la partida dispara en su `_show`, es decir, solo cuando pasa de oculto a visible. Es visible con `aac_console_ready` en «yes» y algún buzón lleno. Al pulsar Ctrl+Intro, el aviso «Cargando partida» entra en su buzón y la carga empieza casi en el mismo fotograma. Si la carga corta ese `_show`, el emisor llega a la partida nueva listo, con el buzón lleno y visible desde el principio: no hay transición y no vuelve a disparar. El reloj no lo saca de ahí, porque solo sabe escribir «listo».

En las tres cargas mudas el aviso «Cargando partida» no llegó a salir. En la única que habló, salió ya dentro de la partida nueva.

Es el mismo atasco de [0.6.22.1](segunda-partida-0.6.22.1.md). Aquella corrección dependía de dos cosas que en esta vía no ocurren: la limpieza del menú principal, por el que no se pasa, y el `_show` del transporte. Que el `_show` no corrió se deduce del silencio; el registro no lo muestra.

## Corrección

- **Limpieza en cada carga.** `event_accessibility.load_reset()` vacía el estado del emisor (`EMITTER_STATE`), todos los buzones y el aviso `aac_pl_said`. Va en el `oncreate` de `aac_lobby_bridge`, que CK3 crea en cada carga, también desde la pausa. Así tampoco se oye «Cargando partida» con la partida ya cargada.
- **Vigilancia del emisor.** `aac_campaign_emitter_watch` comprueba cada 0,5 s si el emisor está listo y con algo que enviar. Si lo ve así dos veces seguidas sin que haya emitido entre medias, reinicia su enfriamiento: el emisor se oculta y su `_show` vuelve a correr. Tarda como mucho 1,25 s y sirve para cualquier otro corte. Va en un ciclo propio porque la condición son unos 8 KB, y en el reloj de 0,05 s se evaluaría diez veces más.
- Un mensaje que sale tras un rescate lleva ` AACRESCUE=` detrás de `|AAC_END|`. Solo se ve en `debug.log` y dice si la limpieza bastó o hizo falta la vigilancia.

## Comprobaciones

- `test_events.CampaignTransportTests`: el emisor nace visible con el buzón lleno, 10 s de reloj no lo mueven y la vigilancia lo rescata en cualquiera de sus diez fases, sin ningún `_show` del transporte. La prueba de 0.6.22.1 lo llamaba a mano y por eso no veía este caso. Otra prueba comprueba que un mensaje normal sale igual de pronto, con al menos cinco pasos entre comandos y sin marca de rescate.
- `test_events` y `test_geography`: la limpieza cubre todas las variables del emisor y todos los buzones, y el vestíbulo la ejecuta al crearse.
- Pasan los módulos afectados: `test_events`, `test_geography`, `test_campaign_start`, `test_lobby_options`, `test_campaign_summary`, `test_campaign_clock`, `test_character_sheet`, `test_province_navigation`, `test_realm_sheet`, `test_suggestions_panel`, `test_notifications`, `test_pause_menu_sheet`, `test_pause_save_load`, `test_pause_exit`, `test_view_probe`, `test_latency_report`, `test_idle_cycles`, `test_battle_summary_sheet`, `test_sheet_engine`, `test_succession_sheet`, `test_settings_sheet`, `test_tutorial`, `test_new_game_enter`, `test_dev_payload`, `test_core`, `test_gui_diagnostics`, `test_translation`, `test_expression_budget` y los cuatro de versión. `check_engine_api`: 0 ausentes, 0 de aridad y 0 sin uso nativo. No se pasaron la suite completa ni `tests/test-dev-install.ps1`.

## Resultado en partida

Sesión `693f63e3-bf6d-497e-805e-ca45007d9bf5`: dos cargas desde el menú de pausa (22:47:00 y 22:56:04). En las dos salió `AACE1` alrededor de un segundo después de `AAC_LOBBY1 … initialized`, y el jugador confirma que habló. Ningún `AACRESCUE`: bastó la limpieza del vestíbulo, y la vigilancia no llegó a hacer falta. Sin `console.cpp:1245` ni errores de GUI.

Si alguna carga vuelve a callar con las dos correcciones, lo que está parado es el reloj del emisor, y habría que reanudarlo desde el vestíbulo.

## Esperas largas en la misma sesión

De los 25 bloqueos de 0,1 s o más, los cuatro que pasaron de un segundo son del arranque del juego y de las tres cargas. En los 450 s de la primera partida solo hubo dos, de 0,1 s cada uno.
