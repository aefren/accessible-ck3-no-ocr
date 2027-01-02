# Enlaces de los mensajes (0.30.0)

Pedido del jugador (2 de enero de 2027, con capturas del Message Log y de Comercio): «Me gustaría agregar la opción de abrir links de la vista de mensajes. […] si hay un link, como a un personaje o condado, no se puede abrir. Sería bueno usar el mecanismo que se usa en el menu F5 para ver la lista de bienes. left y right arrow para enfocar cada link disponible.»

## Teclas

En el registro de mensajes (M y Ctrl+2), sobre un mensaje:

| Tecla | Qué hace |
| --- | --- |
| Derecha | Enfoca el primer enlace; después, el siguiente. Al final, «No more links.» |
| Izquierda | El enlace anterior; desde el primero, vuelve al mensaje y lo lee |
| Intro | Abre el enlace |
| Arriba y Abajo | Dejan el enlace y cambian de mensaje |
| Escape, en la ventana abierta | La cierra y vuelve al mismo enlace |

Un personaje se dice con su nombre; lo demás, con lo que es: «Dubhlinn, title», «Mayo, holding on the map». Un mensaje sin enlaces dice «This message has no links.».

## Qué es un enlace

El juego marca en el texto cada trozo con ayuda (`TOOLTIP`) y cada trozo que se puede pulsar (`ONCLICK`). Solo se recorren los segundos: un concepto como «County» tiene explicación, pero en la pantalla tampoco se abre.

Detrás van los retratos y los escudos de la fila, que también se pueden pulsar: «Portrait: Earl Báetán», «Coat of arms: Ulster». Se omiten los que ya están en el texto. Hacen falta: «War Declared» no tiene ningún enlace en el suyo.

| Enlace | Se abre |
| --- | --- |
| Personaje | su ficha (F1) |
| Título | la vista del título |
| Posesión | la vista de condado |
| Cultura, casa, dinastía, artefacto | su ventana |
| Fe, rito, bien comercial, mercado y otros | no: «This link cannot be opened yet» |

Desde [0.30.1](enlaces-de-los-mensajes-0.30.1.md) también se abren mercados, fes, ritos, doctrinas, dogmas, pestes y leyendas. Aquí se decía que el juego no tenía una función para ello, y no era cierto.

## Cómo funciona

La GUI no ofrece la lista de enlaces ni su objeto. Sí ofrece el texto con sus códigos: `\x15ONCLICK:CHARACTER,62135 \x15TOOLTIP:CHARACTER,62135 \x15L Fiachnae\x15!…`. `message_links.py` lo analiza dentro del juego:

1. **Buscar.** `TrimFrontChars(texto, conjunto)` quita del principio los bytes que estén en el conjunto. Con un conjunto que tiene todos los bytes menos la marca, deja el texto en la marca siguiente. Se repite hasta el enlace pedido.
2. **Leer el número**, cifra a cifra, en una variable por cifra. Se comprueba que el número compuesto, pasado otra vez a texto, es el original. Si no coincide, no se abre nada.
3. **Abrir** con la función que usa el juego para ese tipo: `DefaultOnCharacterClick`, `DefaultOnCoatOfArmsClick`, `OpenGameViewData`…
4. **Decir** la etiqueta: la hoja manda el texto desde el enlace y la compañera lo corta donde se cierra su formato (`character_sheet_model.link_text`).

El análisis está una sola vez en la ventana, no en cada fila, y solo trabaja tras pulsar una tecla. En la simulación, el primer enlace de un mensaje tarda hasta 6 pulsos (unos 0,4 s) y los siguientes hasta 3.

Los conjuntos de caracteres son dos claves de localización del mod (`AAC_LINK_MARK`, `AAC_LINK_PLAIN`). Faltan `[ ] # $ @ \`, que la localización interpreta. Si un mensaje los tuviera, el análisis se para ahí y dice «The other links of this message cannot be read.».

## Volver al mensaje

La ventana de mensajes sigue abierta debajo. Mientras lo abierto desde un enlace siga abierto, la hoja cede el foco, aunque su capa sea superior, y la ventana cede Escape, Ctrl+1 y Ctrl+2 (`SheetSpec.lends`). Al cerrarse, la hoja recupera el foco en el mismo enlace. `message_links.viewer` lleva la cuenta y deja un margen para pasar de una ventana a otra, por ejemplo de un título a su dueño. Las ventanas que ya estaban abiertas debajo (M encima de F1) no cuentan, salvo que el enlace cambie su contenido.

Los retratos ausentes son objetos nulos. El ciclo que los lee arranca con `IsValid`, no al crearse: un ciclo corre una vez al crearse aunque esté oculto.

## `TrimFrontChars`

El juego no la usa en su GUI; usa su gemela, `TrimBackChars`. Se leyó su código en `ck3.exe` 1.21.2: recorre dos cadenas, sin tocar objetos de la partida. Por eso está en `VETTED` de `check_engine_api`. Del mismo modo se comprobó que los clics exigen un entero sin signo (`IntToUnsigned`) y que `holding_view` admite un número de provincia y comprueba sus límites.

## Pruebas

`tests/test_message_links.py`, con `TrimFrontChars` imitada byte a byte: recorrido en los dos sentidos, cifras repetidas y números hasta 4294967295, retratos sin repetir, otros alfabetos, un carácter no previsto, pulsaciones rápidas y devolución del foco.

**En partida**, sesión `71025441`: el jugador lo confirmó con personajes, títulos y un retrato. Cada enlace se oye entre 0,1 y 0,2 s después de la tecla, y Escape vuelve siempre al mismo enlace. Falta abrir una posesión, una cultura, una casa, una dinastía y un artefacto.
