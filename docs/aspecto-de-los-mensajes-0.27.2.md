# Cambiar el aspecto de un mensaje: 0.27.2

**No funcionó en el juego** (sesión `aca15dcf`): ningún aspecto cambió, porque CK3 apartaba la lista del puntero. La causa y la disposición corregida están en [docs/aspecto-de-los-mensajes-0.27.3.md](aspecto-de-los-mensajes-0.27.3.md). Lo que sigue describe lo que se entregó en 0.27.2; la autorización, lo que se oye y las teclas que esperan siguen valiendo.

En la configuración de mensajes (M), Izquierda y Derecha sobre un mensaje cambian su aspecto (Feed, Toast, Popup, Never). La 0.27.0 solo lo leía ([docs/configuracion-de-mensajes-0.27.0.md](configuracion-de-mensajes-0.27.0.md)).

## Autorización

El juego solo acepta ese cambio con un clic sobre una opción de la lista desplegable. El jugador preguntó si se podía simular un clic izquierdo o derecho. A la pregunta «¿Autorizas el clic izquierdo simulado para cambiar «Appearance» en la ventana de mensajes?» respondió «Si. Autorizo.» (2 de enero de 2027). **Solo cubre ese cambio**: «Ordenar por», en la Corte y el buscador de personajes, tiene el mismo límite y sigue sin autorización.

## Qué se oye

| Tecla | Resultado |
| --- | --- |
| Derecha sobre «New Heir, Toast, Pause: no» | «Appearance: Popup» |
| Izquierda o Derecha en un extremo | «No more options», sin clic |
| El juego no cambia el valor | «Appearance: Toast. It could not be changed» |
| Cambiar de fila antes de que termine | La fila entera: «New Heir, Popup, Pause: no» |

El resultado llega uno o dos segundos después (estimado: 0,9 s con un clic, 1,7 s con dos). Una segunda pulsación durante el cambio espera su turno. El cambio queda pendiente de aplicar, como la pausa: Ctrl+Intro lo guarda y Escape pregunta.

## Cómo funciona

1. La tecla calcula la opción siguiente o anterior y la fila. Siete mensajes no admiten «Never»: el límite sale de `GetValidOptions`.
2. La hoja pone en el centro de la ventana una lista desplegable sin dibujo, con los datos y los callbacks de la lista nativa de ese mensaje. Dentro solo se ve la opción pedida, así que no hay otra que elegir por error.
3. La compañera lleva el puntero al centro de la ventana de CK3 (`aim`), desde fuera de la lista: el juego solo avisa al entrar en ella (`onmousehierarchyenter`). Con ese aviso, y no antes, la hoja pide el clic (`press`).
4. La compañera hace como mucho dos clics: abrir y elegir. Antes de cada uno comprueba que CK3 está en primer plano y que la ventana de mensajes es la de encima.
5. La hoja lee `GetHoveredIndex`. Si es la opción pedida, dice el valor; si no lo es en 1,7 s, dice que no se ha podido. En los dos casos avisa a la compañera (`done`), que olvida el clic que quede y devuelve el puntero a su sitio.

Ninguna coordenada ni imagen interviene: el centro de la ventana siempre cae dentro de la lista, que mide 400 × 400.

Mientras dura el cambio, la lista tapa los controles nativos del centro, y debajo lleva un botón que absorbe cualquier clic que sobre. Escape, Ctrl+Intro, N, M y las teclas de la búsqueda y del pie esperan: con la ventana cerrada, el clic caería en el mapa.

Las piezas son las de acantonar: el protocolo AACSP1, su buzón y la clase `Mouse` (`station_model.py`; la parte nueva es `ListClick`).

## Visto en ck3.exe 1.21.2

- La lista se abre al pulsar el botón del ratón; la opción se elige al soltarlo sobre ella. Por eso pueden hacer falta dos clics.
- Abierta, es hija de la lista cerrada y se coloca encima de toda la ventana.
- Un doble clic sobre la lista abierta la cierra. Los dos clics van separados más de 0,6 s y 12 píxeles (en 0.27.3, 120).
- El juego no busca dentro de un control si el puntero cae fuera de su rectángulo, salvo con `allow_outside`. Los controles del mod miden 1 × 1; los que rodean a esta lista miden lo mismo que ella.

## Corregido de paso

La compañera descartaba las repeticiones del emisor guardando todos los testigos de la sesión. El testigo vuelve a empezar al pasar por el menú principal: en la segunda partida sin reiniciar, los avisos de acantonar se habrían tomado por repetidos. Ahora se compara con el último mensaje, el único que el emisor repite. Visto en el código, no en una partida.

## Riesgo conocido

Un evento que se abra justo en el instante entre la comprobación y el clic (décimas de segundo) podría recibirlo. Con la partida en pausa no debería ocurrir.

## Comprobación

- Once pruebas nuevas en `test_notifications`, que unen la hoja, la compañera y un ratón simulado, y cinco en `test_station_probe`.
- `check_engine_api` da 0/0/0. Instalada y lanzada, sesión `aca15dcf`: el juego carga la ventana y llega al menú principal con `error.log` vacío.
- **Probado en el juego y fallido**, sesión `aca15dcf`. Las pruebas daban por hecho que la lista quedaba bajo el puntero. `reader.jsonl` guarda cada paso (`list_click`, `list_click_step`, `list_click_end`); `done` lleva el resultado, el valor leído, el pedido, si el puntero estaba sobre la lista y si el clic lo absorbió el botón de debajo.
