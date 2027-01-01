# Configuración de mensajes (tecla M): 0.27.0

Pedido del jugador (2 de enero de 2027), con una captura de la ventana: que lo que se lee y la forma de recorrerla sean «muy fiel a lo que se ve», con las formas que ya usan otras vistas. Hasta ahora la pestaña «Settings» decía «Lectura pendiente» y solo se leía el registro (0.3.10).

## Qué se oye

Las citas van en inglés, como lo oye el jugador. El orden es el de la pantalla, de arriba abajo, salvo «Custom Message»: en la ventana es un botón de la cabecera, y aquí va antes del pie para que la ventana no se abra con una fila que aún no sirve.

| Fila | Ejemplo | Teclas |
| --- | --- | --- |
| Búsqueda | «Message Settings: Settings. Search by name. Enter: type» | Intro escribe; Intro o Escape terminan |
| Columnas | «Filter Group, Appearance, Pause» | Mayús+V explica cada una |
| Grupo | «Character (10)» | Intro pliega o despliega; Ctrl+Arriba y Ctrl+Abajo van de grupo en grupo |
| Mensaje | «New Heir, Toast, Pause: no» | Intro marca o quita la pausa; Mayús+V, su tooltip |
| Mensaje personalizado | «Custom Message. Its window cannot be read yet» | N lo repite |
| Pie | «Reset to Default. Enter», «Apply Changes. Ctrl+Enter» | |

- **Búsqueda**: con texto, la ventana cambia los grupos por una lista seguida, y la hoja también. Al terminar de escribir dice cuántos mensajes hay. El juego deja leer el texto escrito, así que se dice el de verdad, sin reconstruirlo con las pulsaciones como en Buscar título.
- **Aplicar cambios** es el botón primario: el juego lo pulsa con Intro. Aquí Intro es de la fila y aplicar va con Ctrl+Intro desde cualquier fila, como en las confirmaciones (decisión del jugador del 11 de octubre de 2026). La ventana se cierra.
- **Cerrar con cambios sin aplicar**: Escape abre una confirmación del juego («Discard Changes»). Es el diálogo común `basic_confirmation_popup`, que ya lee `game_dialog_sheet`: Ctrl+Intro descarta y Escape vuelve. Sin cambios, cierra sin preguntar.
- **Restablecer** pone el aspecto y la pausa de fábrica en todos los mensajes y los deja pendientes de aplicar, como si se hubieran cambiado a mano (visto en `ck3.exe`): el mod lo avisa.
- **Nombre de la ventana**: se dice solo al abrirla. Con Ctrl+1 y Ctrl+2 se dice la pestaña.
- **Iconos**: el juego pone uno delante de cada nombre y de cada aspecto («[alerta] Toast», «[visto] Feed»). Solo adornan, y dichos sonaban «Alert. Toast». En esta categoría la compañera los calla (`LABELLED_ICONS`).

## Patrones reutilizados

- Grupos plegables con variable propia: Decisiones (`decisions_sheet`). Aquí se borran cuando el juego crea la ventana, porque los nativos salen desplegados.
- Salto entre grupos: `NestedRows(leaps=True)`, de las listas de personajes.
- Campo de texto que solo se ve mientras se escribe: Buscar título (`find_title_sheet`).
- Restablecer y aplicar: `Act` y `Sheet.confirm`.

## El aspecto no se puede cambiar con el teclado

**Abordado en 0.27.2** con un clic de la compañera, autorizado por el jugador, y corregido en 0.27.3: [docs/aspecto-de-los-mensajes-0.27.3.md](aspecto-de-los-mensajes-0.27.3.md). Lo que sigue es lo que se encontró en 0.27.0.

«Appearance» (Feed, Toast, Popup, Never) es una lista desplegable. Visto en `ck3.exe` 1.21.2:

- `MessageFilterItem.OnSelectOption` no recibe la opción como argumento. La toma del evento de la lista, y sin un entero en él no hace nada.
- De los 22 sitios de la interfaz que lanzan eventos, solo el de la lista desplegable envía un entero, y solo lo llama el manejador del clic sobre una opción.
- Enlazar `selectedindex` a otra variable mueve la marca, pero no lanza el evento.

Es el mismo límite de «Ordenar por» en la Corte y el buscador de personajes. Izquierda y Derecha, que cambian las listas en la Configuración del juego, dicen aquí «Appearance: Toast. It can only be changed with the mouse». «Reset to Default» sí devuelve todos los aspectos a su valor de fábrica.

**Salida posible entonces**: un clic de la compañera comprobado después con `GetHoveredIndex`, como el de acantonar. La excepción del ratón de `AGENTS.md` solo cubre el mapa: hacía falta que el jugador la ampliara.

## Mensaje personalizado (N)

El botón de la cabecera abre otra ventana, con dos campos de texto y una fecha. El primero pide el teclado al abrirse, y nada se anunciaba. Mientras la hoja tiene el foco, N lo dice en vez de abrirla. Pendiente: su lectura.

## Comprobación

- Pasan los módulos afectados, con 13 pruebas nuevas en `test_notifications`: el orden de la pantalla, el plegado, la pausa, los cuatro aspectos, la búsqueda con y sin resultados, el cambio de pestaña mientras se escribe, aplicar y restablecer, y lo que cede la ventana nativa.
- `check_engine_api` da 0/0/0. Los tipos de cada función están en `data_types`.
- **Sin probar en el juego**: todo (docs/pruebas-pendientes.md). En especial, que el campo tome el teclado, que la fila repita la pausa ya cambiada y que la confirmación se lea al cerrar.
