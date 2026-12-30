# Cambiar personaje en la partida: 0.25.0

Tras la primera prueba en partida se corrigieron cinco cosas: [cambiar-personaje-0.25.1.md](cambiar-personaje-0.25.1.md).

Pedido del jugador, con dos capturas (menú de pausa y la vista): «Hay que hacer accesible la vista de switch character, ya que si se pulsa allí, el jugador quedará atrapado. La implementación debe ser muy fiel a lo que se ve en la imagen, y reutilizar mecanismos de otras ventanas».

## Por qué se quedaba atrapado

La vista es el mismo vestíbulo de «Elegir otro personaje» (`multiplayer_lobby.gui`). CK3 lo crea al cargar la partida y después solo muestra y oculta su raíz. Los widgets del mod que cuelgan de ella no volvían a recibir `_show`, y las variables se quedaban como las dejó la campaña: vestíbulo activo, pero ventana «campaign». Con eso:

- el mod callaba y sus teclas estaban apagadas;
- **el propio mod apagaba el botón Volver**, y con él Escape: esperaba a que el vestíbulo se anunciara;
- Empezar y Alt+R exigían que la partida no hubiera empezado.

Sale del registro de la sesión `f24674d8` (03:17:12: se abre la vista y no hay ningún `AACW1`) y de leer el código. No se ha reproducido el fallo a propósito.

## Qué se oye ahora

Se abre con Intro o con 3 en el menú de pausa. Es una hoja con las mismas teclas que las demás:

1. **Switch Character**: fecha, personaje elegido y cómo salir; pestañas «Character» y «Landless Rulers» (Intro las cambia); y la ficha: nombre y edad, «Your Character», señor, heredero, rasgos, rito, cultura, casa, título, gobierno, campamento u otra sede y dificultades.
2. **Landless Rulers**, solo con su pestaña: recuento, filtro y gobernantes; Intro elige uno.
3. **Game Rules**: reglas (Intro o Alt+R), Ironman y logros, dificultad, diseñadores de gobernante y «Start».
4. **Other buttons**: «Random Character», «Observe», «Open For Multiplayer», «Back» y los DLC con su estado.

Se reutilizan del vestíbulo de una partida nueva: G (regiones), Alt+V y Mayús+V sobre un título, Alt+R y Ctrl+Intro para empezar.

## Cómo está hecho

- `switch_character_sheet.py` (AACSW1): una `FrontSheet` en la superficie `lobby`. La ruta de la compañera es `('lobby',)`, para que regiones, ficha y reglas se apilen como siempre.
- `lobby_accessibility.claim`: el HUD late cada 0,15 s (`aac_campaign_beat`). Cuando la partida ha estado en pantalla y calla unos 0,6 s con el vestíbulo visible, un ciclo de estados (que sí se reanuda al mostrarse la raíz) lo vacía y lo activa de nuevo. No se repite hasta que la campaña vuelva.
- Si el anuncio no llega (`aac_window` sigue vacío otros 0,6 s), el ciclo lo vuelve a intentar.
- `geography_gui.UNCLAIMED`: mientras el mod no lo ha tomado, Volver y Empezar quedan como en el juego. Después, Escape solo cede ante una ventana del mod abierta encima o que se está cerrando: no espera al anuncio de la vista.
- Un solo emisor: el del vestíbulo (`shortcut_diagnostics.transport`, parámetro `padded`).
- Sirve también al vestíbulo que se abre al morir sin heredero.
- Marca de diagnóstico: `AAC_LOBBY1|sesión|claimed|…`, una por apertura, con lo que responde CK3 (partida empezada, menú de pausa, personaje elegido, observador, Volver, ventana auxiliar: 1 sí, 0 no). Si falta tras abrir la vista, el mod no la tomó o el mensaje se perdió.

## Límites

- Crear gobernante y «Open For Multiplayer» llevan a ventanas que el mod no lee: se leen con su estado, sin acción.
- El filtro de «Landless Rulers» solo se cambia con el ratón. Se leen 300 gobernantes.
- La dificultad no se cambia con X y Z: con la partida empezada, el mod trata las reglas como solo lectura.
- Los modos de mapa no se leen.
- **Sin comprobar en el juego**: que el ciclo no se dispare durante una carga desde el menú de pausa.
