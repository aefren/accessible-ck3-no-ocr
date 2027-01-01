# Cambiar el aspecto de un mensaje: por qué fallaba y cómo queda en 0.27.3

En la configuración de mensajes (M), Izquierda y Derecha sobre un mensaje cambian su aspecto (Feed, Toast, Popup, Never). La 0.27.2 lo intentaba y no cambiaba ninguno. La autorización del clic, lo que se oye y las teclas que esperan siguen como en [docs/aspecto-de-los-mensajes-0.27.2.md](aspecto-de-los-mensajes-0.27.2.md).

## Qué pasó en el juego

Prueba del jugador, sesión `aca15dcf`: «Los he probado. Ninguno se pudo cambiar.» El registro tiene diez intentos, en cinco mensajes, con el mismo final: `late`, `over=yes` y ningún clic en el botón de debajo. Es decir:

- la tecla, la petición, la compañera y el puntero funcionaron, y los clics salieron;
- el juego encontró la lista bajo el puntero;
- ningún clic eligió la opción.

## Causa

Al abrir una lista desplegable, CK3 la coloca con esta cuenta (ck3.exe 1.21.2, `144133900`):

1. la mete dentro de la pantalla;
2. compara su rectángulo con el del control, recortado un píxel por arriba y otro por abajo;
3. **si se pisan, la sube hasta quedar encima del control**.

En el juego no se nota, porque la lista empieza justo donde acaba el control. La del mod estaba en el mismo sitio que su control, para no mover el puntero entre los dos clics. CK3 la apartaba hacia arriba, el segundo clic volvía a caer en el control y la cerraba.

Las pruebas de 0.27.2 daban por hecho que la lista quedaba bajo el puntero, y por eso pasaban.

## Cómo queda

Igual que con el ratón en la lista del juego: un clic en el control y otro, más abajo, en la opción.

- El control ocupa la mitad de arriba de la tapa (400 × 200) y la lista se abre en la de abajo. El borde entre los dos cae en el centro de la ventana a cualquier escala de interfaz: la ventana de mensajes va centrada, y la tapa, centrada en ella sin desplazamiento.
- La compañera hace el primer clic 60 píxeles por encima del centro y el segundo, 60 por debajo. Cada mitad mide 140 píxeles con la interfaz al 70 %.
- El juego confirma que el puntero está sobre el control antes del primer clic. El segundo no espera otra confirmación: cae dentro de la misma tapa, que lleva debajo un botón que absorbe lo que sobre.
- El hueco de la lista da para las cuatro opciones aunque solo se vea una, para que al abrirse no tenga nada que desplazar.

El tiempo no cambia: el resultado se oye uno o dos segundos después.

## Qué dirá el registro si vuelve a fallar

El último campo de `done` (`reader.jsonl`, evento `list_click`) dice dónde cayó el segundo clic:

| Campo | Significado |
| --- | --- |
| `option` | Sobre la opción: el juego la vio y no la aceptó |
| `shield` | La lista no estaba allí |
| vacío | Ni la opción ni ese botón: el clic cayó en el control, como en 0.27.2, o en la lista sin la opción debajo |

## Límite conocido

Si algo interrumpe el cambio entre los dos clics (otra ventana, Alt+Tab), la lista se queda abierta. El intento siguiente la cierra y dice que no se ha podido; el otro ya cambia.

## Comprobación

- La simulación de `test_notifications` coloca ahora la lista con la cuenta de CK3 y las medidas de la GUI generada. Con el código de 0.27.2 da lo mismo que el juego: `late`, `yes` y vacío. Esa disposición queda como prueba.
- Con la nueva, el cambio sale a escalas del 70, 100, 150 y 200 %.
- `check_engine_api` da 0/0/0. Instalada y lanzada, sesión `e4d625f1`: llega al menú principal sin errores del mod.
- **Confirmado por el jugador** en esa sesión («Ahora si!»). El registro tiene diez cambios de diez, en dos mensajes, en los dos sentidos y por las cuatro opciones, todos con `option`. El valor se oye alrededor de segundo y medio después de la tecla. Sin `console.cpp:1245`.
- **Sin probar**: cambiar el aspecto de un resultado de la búsqueda y guardar con Ctrl+Intro.
