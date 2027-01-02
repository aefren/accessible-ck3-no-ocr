# Más enlaces de los mensajes (0.30.1)

Pedido del jugador (2 de enero de 2027), tras probar [0.30.0](enlaces-de-los-mensajes-0.30.0.md): «explícame porqué hay links que no se pueden abrir aún?» y «Revisa bien los que se pueden abrir.» Las teclas son las mismas: Derecha e Izquierda recorren los enlaces, Intro los abre y Escape vuelve.

## Qué abre cada enlace

CK3 tiene una función para el clic en cada tipo de enlace. Se leyeron las 20 en `ck3.exe` 1.21.2: qué ventana abren y qué dato admite esa ventana.

| Enlace | Qué se abre con Intro |
| --- | --- |
| Personaje, título, posesión, cultura, casa, dinastía, artefacto | su ventana, desde 0.30.0 |
| Mercado | la ventana del mercado |
| Fe | la vista de la fe, en su rito principal |
| Rito | la vista de la fe, en ese rito |
| Doctrina, dogma | **tus** Creencias personales, en la pestaña Doctrines o Tenets |
| Epidemia | la epidemia en Pestes; si ya terminó, la lista |
| Leyenda | la leyenda en Leyendas |
| Bien comercial, decisión, lugar sagrado, región, situación | nada: «This link cannot be opened yet» |

Una doctrina no abre esa doctrina concreta. Tampoco lo hace el juego: su clic abre tus creencias en la pestaña y no usa el nombre.

**Un rito se abre si es el del mensaje, el tuyo o el principal de tu fe.** El juego solo avisa de cambios en los dos últimos (`religion_on_actions.txt`, `msg_rite_updated`). Con otro rito, o si cambiaste de rito después del mensaje, dice que no se puede abrir.

**Los que siguen sin abrirse.** No se ha encontrado ningún mensaje de CK3 1.21.2 que los use:

- Un bien comercial y una decisión llevan en el enlace su nombre interno, no un número, y su ventana pide el objeto.
- La ventana del lugar sagrado sí se abriría, pero el mod no la lee: quedaría abierta en silencio.
- Una región solo mueve la cámara.
- La ventana de una situación depende de su tipo, que no está en el enlace.

Los iconos de fe, rito, dogma, doctrina y artefacto que acompañan a un mensaje solo tienen explicación en el juego. No se pueden pulsar y no se recorren.

## Por qué no se abrían en 0.30.0

El documento de 0.30.0 decía que no se había encontrado una función que los abriera. Era falso para mercados, fes, pestes y leyendas: `OpenGameViewData` admite su número. Cada ventana recibe el dato por una función propia, y las que aceptan un entero sin signo sirven.

## Ritos: el número engaña

La ventana de la fe ignora el objeto rito si llega como número y toma ese número como el de una **fe**: abriría otra. Por eso el rito se abre con su objeto, `OpenGameViewData('faith', Rite.Self)`, como el botón del juego.

Para saber qué objeto es el del enlace hace falta su número, y la GUI del juego no usa ningún `Rite.GetID`. Sí usa `Rite.GetName`. Según la plantilla del juego (`game_rite_struct`), su texto trae el mismo enlace que los mensajes: `\x15ONCLICK:RITE,1 …`. Se compara ese número con el pedido (`message_links.RITES`). Falta verlo en partida: si no lo trajera, el enlace diría «This link cannot be opened yet», sin abrir otra cosa.

## Doctrinas y dogmas: la pestaña

La ventana de Creencias personales recuerda la última pestaña y, al crearse, pone la de Tenets. El enlace deja la pestaña pedida en una variable (`campaign_sheets.LINK_TAB`). Un ciclo de esa ventana la pone hasta que la hoja registra su apertura, y después borra la petición. La hoja empieza en esa pestaña y la dice. Abierta con Ctrl+Alt+R, empieza como siempre. Si la ventana no llega a abrirse, la petición también se borra.

## El registro empieza vacío

CK3 no guarda el registro con la partida: al cargarla dice «No messages.» hasta que llega el primero. Visto en `71025441` (0.30.0) y `c6705380`.

## La ventana de mensajes no se cierra

El juego cierra unas ventanas al abrir otras, según su clase; la tabla está en `ck3.exe`. Ninguna clase cierra la de mensajes, así que Escape vuelve al mismo enlace también desde las ventanas nuevas.

## Pruebas

`tests/test_message_links.py`: cada tipo abre su ventana con su número; un rito nunca se abre por número; un rito sin objeto a mano no abre nada; las siete aperturas nuevas ceden el foco y lo recuperan en el mismo enlace; ningún rito nulo se lee. `tests/test_personal_beliefs_sheet.py`: la pestaña pedida, dicha una sola vez, también cuando la última usada era la otra.

## Prueba del jugador

Sesión `c6705380`, 2 de enero de 2027. El enlace a un mercado abre su ventana: en «An Longphort Raided», Derecha hasta «The Connachtian Market, market.» e Intro. Se leyeron el Resumen y dos grupos de Trade Goods. El registro acaba con la ventana abierta, así que falta ver la vuelta con Escape. También se abrieron dos casas por su escudo y Escape volvió al mismo escudo. Fe, rito, doctrina, dogma, peste y leyenda no salieron en ningún mensaje.
