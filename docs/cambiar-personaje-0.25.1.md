# Cambiar personaje tras la primera prueba: 0.25.1

Revisión de la sesión `d7807172` (0.25.0, 31 de diciembre de 2026), en la que el jugador abrió la vista dos veces en su partida de Meath. Sin ningún `console.cpp:1245`. La vista en sí está en [cambiar-personaje-0.25.0.md](cambiar-personaje-0.25.0.md).

## Confirmado en el registro

- La vista se anuncia sola 1,5 s después de Intro, las dos veces: «Switch Character. 26 May, 1080. Selected: Petty King Murchad…». Las dos marcas `claimed` dicen partida empezada, menú de pausa cerrado y personaje elegido.
- G y las regiones, hasta un ducado. **Alt+V elige al titular y lee su ficha en la lista**; no abre F1.
- «Random Character» con Intro elige y lee al nuevo personaje, y Ctrl+Intro empieza con él.
- **Escape cierra la vista y sigue la campaña**, con el personaje de antes. CK3 no cambia de modo (`Setting idler` sigue en «In Game»).

## Corregido

1. **Escape.** La primera línea, «Back» y la documentación decían que salía al menú principal. Era una suposición a partir del botón (`ReturnToMenu`), y con la partida empezada no es así. Ahora: «Escape: return to the campaign», y solo si el juego deja volver y aún hay personaje propio (`LobbyView.CanGoBack`, `GetPlayer.IsValid`): al llegar desde una sucesión sin heredero no se sabe adónde lleva. La campaña retira además `aac_return_main`, que Volver deja puesta.
2. **Inicio** no decía nada, y ningún mensaje de la hoja salió tras la tecla. Causa deducida del código: la recibe `go_to_capital_button`, del HUD, que solo se cedía con foco de campaña. `campaign_sheets.home_key_gate` lo cede también con `aac_lobby_ingame`. Si Inicio sigue muda, la causa es otra.
3. **Doble lectura al volver de las regiones**: se oía la fecha y, 0,14 s después, el elegido. Los espejos y el salto del cursor siguen ahora con las regiones abiertas (`switch_character_sheet.away`), y al volver se lee solo el elegido.
4. **Mayús+V en «Open For Multiplayer»**: `Localize('LOBBY_MULTIPLAYER_TOOLTIP')` pide `LobbyView` y no recibe el contexto (dos errores en `error.log` al cargar). Se arma con sus partes.
5. **Ciclos al crearse el vestíbulo.** Ese error salió al cargar, con la hoja oculta: un ciclo corre una vez al crearse aunque no se vea. En una partida nueva el vestíbulo puede nacer sin personaje, y leer un objeto nulo ha cerrado CK3 otras veces. Los ciclos que leen datos del juego empiezan ahora con `trigger_when` (`switch_character_sheet.started`, como `domicile_guard`), con el `_show` de su propio `visible` como segundo arranque (`cycle`). Es prevención: no ha habido ningún cierre.

## Comprobado en la sesión `3c576bff` (0.25.1)

La partida carga sin el error de `LOBBY_MULTIPLAYER_TOOLTIP`, la vista se abre con el nuevo arranque 1,3 s después de Intro y su primera línea dice «Escape: return to the campaign». Escape vuelve a la campaña en 0,3 s. Sin `console.cpp:1245`.

Visto de paso, sin cambiar: en el menú de pausa, Intro sobre «Resume» no hace nada (dos veces en esa sesión). La fila solo anuncia Escape.

Lo que siguió en esa sesión, y el fallo de las reglas, está en [reglas-en-partida-0.25.2.md](reglas-en-partida-0.25.2.md).

## Sin probar

«Observe», Mayús+V en las filas, Ctrl+Intro con alguien elegido en las regiones y «Choose another character» en una partida nueva.
