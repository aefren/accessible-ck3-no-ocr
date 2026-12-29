# Avisos de las partidas guardadas e Inicio y Fin: 0.18.6

Pedido del jugador (29/12/2026), tras comparar una captura de «Load Game» con lo que lee el mod.

## Qué cambia

Vale para Cargar partida desde el menú de pausa (`pause_load_sheet`) y desde el menú principal (`front_load_sheet`). La lectura de la fila y del detalle es la de `save_games`, así que Guardar partida también la recibe.

- **Sin logros en la fila.** El trofeo tachado de cada partida se dice al final: «sin logros». El juego lo dibuja con dos iconos que nunca salen a la vez, por las reglas de la partida o por otro motivo.
- **Motivo, con Mayús+V.** Si son las reglas, se lee el texto del juego (`GetAchievementBlockingGameRulesInfo`). Sin reglas que los bloqueen, el juego tampoco dice cuál es el motivo.
- **Con logros.** El detalle dice «Con logros», y si cargar la partida los desactivaría (`CanGetAchievements` y no `IsGameChecksumOk`) lee el aviso del juego.
- **Partida no válida.** La fila dice «no válida, puede cerrar el juego» y el detalle lee la frase del juego.
- **Multijugador.** El detalle dice cuántos jugadores tiene.
- **Inicio y Fin** van a la primera partida y al último botón, también desde una fila (`Category.edges`). La tecla Inicio del juego movía la cámara a la capital detrás del menú; se cede con `FILTER_VIEWS`, igual que la X, que sube la velocidad.

Siguen sin leerse el escudo y el retrato, y los botones de borrar siguen sin tecla.

## Comprobaciones

Pasan `test_pause_save_load`, `test_front_menus`, `test_pause_menu_sheet`, `test_pause_exit`, `test_main_menu`, `test_sheet_engine`, `test_campaign_clock`, `test_province_navigation`, `test_events.CampaignTransportTests`, `test_translation`, `test_expression_budget`, `test_dev_payload`, `test_interaction_menu_outliner`, `test_neighbors_sheet` y `test_station_probe`. `check_engine_api`: 0 ausentes, 0 de aridad y 0 sin uso nativo. No se pasaron la suite completa ni `tests/test-dev-install.ps1`.

## Resultado en partida

**Confirmado por el jugador** (sesión `c5db9c89`): las filas con «no achievements», el detalle y Fin en Cargar partida del menú de pausa. En el registro no consta ninguna pulsación de Inicio. Sin `console.cpp:1245` ni errores de GUI. Tampoco se han visto una partida no válida, una multijugador ni una con reglas que bloqueen los logros.
