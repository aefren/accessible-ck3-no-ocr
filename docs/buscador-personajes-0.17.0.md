# Buscador de personajes, tecla C (0.17.0)

28 de diciembre de 2026. Pedido del jugador: «Haz accesible el buscador de personajes con C». Estado: **probado en una partida**, incluida la búsqueda por texto desde 0.17.1. Falta oír el texto escrito al enfocar la fila (0.17.2). Hoja `character_finder_sheet.py`, protocolo `AACFI1`.

## Recorrido

- **Buscador**: cuántos personajes hay, buscar por texto, coincidencias y personajes. Intro abre la ficha y Mayús+Intro las interacciones.
- **Ordenar y filtrar** (Av Pág): las cinco habilidades, invertir el orden, los 18 filtros de la ventana y restablecer (también X).
- **Buscar por texto**: Intro muestra el campo nativo; se escribe y se termina con Intro o Escape. El juego no filtra al escribir: propone coincidencias (nombre, casa, dinastía, rasgo, cultura, herencia, fe, rito, gobierno) y se elige una.

## Decisiones

- **Se leen los 100 primeros.** El juego recicla las filas que se ven; la hoja crea widgets para cada una, y con miles de personajes el coste de memoria no está medido. El primer elemento dice cuántos hay.
- **El campo nativo toma el foco al verse.** Con el buscador abierto solo se ve mientras se escribe. Desde 0.17.1 el buscador tiene su copia del panel y `window_character_filter.gui`, común a muchas ventanas, no cambia por esto.
- **Escape** cierra el buscador, no el panel de filtros que queda detrás.

## Sin leer

Los filtros guardados (elegir, guardar y borrar).

## Prueba del jugador y corrección (0.17.1)

29 de diciembre de 2026, sesión `aac222df`, `reader.jsonl` de 16:43 a 17:00 UTC. Sin `console.cpp:1245` ni `protocol_error`.

- **Funciona**: abrir, recorrer, Mayús+V, Intro a la ficha y Escape de vuelta, ordenar, filtrar y restablecer.
- **Fallo**: «domnall», «dom», «lust» y otras búsquedas acababan siempre en «No matches». El campo recibía las letras (aparecía «Clear the search text»).
- **Causa**: al salir del campo el juego llama a `CharacterSelectionList.FinishEdit`. En `ck3.exe` 1.21.2 esa función solo vacía el vector que devuelve `GetMatchedPatterns` (`0x141A844A0`, vector en `+138h`). Con ratón se elige antes de salir.
- **Corrección**: el buscador usa su copia del panel (`aac_finder_filter`), que al terminar no llama a `FinishEdit`. Las coincidencias se vacían al empezar otra búsqueda, al elegir, al cerrar y al volver a abrir. Se leen las 30 primeras.
- **Además**: cada búsqueda empieza sin el texto anterior (antes «lust» se añadía a «carl») y al abrir se oye «Buscando personajes» y luego el recuento, no «0 de 0».
- El juego exige un mínimo de letras antes de proponer nada; no se ha averiguado cuántas.

## El texto escrito (0.17.2)

Pedido del jugador: «no es posible leer el texto al enfocar el cuadro de edición? así sabrá que debe borrar, o recordar que se está buscando.»

- CK3 ofrece `HasTextInEdit` (si hay texto), pero ninguna función devuelve cuál. La fila dice «Hay texto escrito» y la compañera pone el texto: «Buscar por texto. Escrito: domnall. Intro: empezar otra búsqueda» (`keyboard_trace.TypedSearch`).
- La compañera lo reconstruye con las pulsaciones, también con tildes y Retroceso. Si se mueve el cursor o se usa un atajo de Ctrl (pegar), no puede saberlo y queda «Hay texto escrito».

## Segunda prueba del jugador (0.17.2)

29 de diciembre de 2026, sesión `aa76df20`, `reader.jsonl` de 17:30 a 17:49 UTC. Sin `console.cpp:1245`, `protocol_error` ni cierres. Los 1053 renglones de `error.log` son de guiones del juego; ninguno de la interfaz ni del mod.

**La búsqueda por texto funciona.**

| Texto | Coincidencias | Resultado |
|---|---|---|
| lust | nombre, Lustful (rasgo), Lusatia (casa) | Lustful: 4 personajes |
| brave | nombre, Brave (rasgo) | Con Lustful aún puesto, 0; sola, 1 |
| chens | 11 Chén y otros parecidos | No se eligió |
| chense, chensel | Cheinnselaig, casa y dinastía | 6 personajes en los dos casos |

- Quitar una coincidencia elegida con Intro («Search removed») y borrar el texto: bien.
- Al abrir se oyó «Searching characters» y después el recuento.
- Filtros Relación (Court, All, Your Realm) y Alcance diplomático (Inside): el recuento cambia. Con todos, 41060 personajes y el aviso de los 100 primeros, sin cierre.

**Sin comprobar**: la fila con el texto escrito (0.17.2). Después de escribir siempre se bajó y se eligió o se borró, así que nunca se enfocó con texto.

**Por mejorar** (hecho en 0.17.3)

1. La coincidencia de nombre se lee «lust,. Enter: choose»: `PatternItem.GetType` viene vacío. El juego la rotula «Given name matches 'lust'» (`CHARACTER_LIST_TEXT_FILTER_MATCH_NAME`).
2. Las búsquedas elegidas se suman. Tras Lustful, elegir Brave dio 0 personajes, y para saberlo hubo que subir al recuento. Al elegir o quitar una coincidencia convendría decir el recuento.

## Mejoras de 0.17.3

Pedido del jugador: las dos mejoras anteriores y «que se pueda ir al inicio y fin de la lista con home y end».

- **Coincidencia de nombre**: «Nombre de pila que coincide con lust. Intro: elegir».
- **Recuento al elegir o quitar**: «Buscando: Brave. 0 personajes de 40984». `ApplyFiltersSort` filtra y ordena en el acto (`0x141A844D0`), así que el recuento del ciclo siguiente ya es el nuevo. «1 personaje», en singular.
- **Inicio y Fin** van al recuento y al último personaje leído (hasta 100). En la sesión `aa76df20` no hacían nada en esta parte. La tecla Inicio nativa (cámara a la capital) se cede con el buscador enfocado. Al escribir, las dos son del campo.

## Tercera prueba del jugador (0.17.3)

Sesión `03e0f19d`, `reader.jsonl` de 18:08 a 18:23 UTC. Sin `console.cpp:1245`, `protocol_error` ni cierres. `error.log`: guiones de comercio del juego y, a las 18:15:06, al abrir «Buscar vasallo», dos veces `GRANT_TO_LOCAL_CULTURE_NOBLE_BUTTON_HOLDING_VIEW_COUNTY_TOOLTIP`. Ese texto sale de `GetAutoGrantTitleToLocalRulerDesc`, que usan el botón del juego y `find_vassal_sheet.py`: puede ser del mod. Sin efecto en lo leído; sin investigar.

**Confirmado**: «Given name matches don», el recuento al elegir («Searching: Brave. 2 characters of 41600») y al quitar («Search removed: Lustful. 2 characters…»), dos búsquedas a la vez (0), Fin al último personaje, Inicio al recuento e Inicio a la capital fuera del buscador.

**Sin comprobar**: «Escrito: …» (0.17.2). Tras escribir siempre se bajó y se eligió.

## Lo que se veía y no se leía en 0.17.3

Comparación de la captura del jugador y de `window_character_finder.gui`, `lists.gui` y `portraits.gui` con la hoja.

| En pantalla | Se lee |
|---|---|
| Nombre, edad, relación contigo, opinión | Sí, en la fila |
| Cinco habilidades | Con Mayús+V (el mod añade Destreza) |
| Rasgos | **No** |
| Salud (corazón junto a la edad) | **No** |
| Casa | **No** |
| Rito y cultura | **No** |
| Reclamaciones de títulos | **No** |
| Iconos del retrato: preso, rehén, de viaje, incapaz, con gancho, vasallo poderoso, con tierras… | **No** |
| Tooltips de lo anterior y desglose de la opinión | **No** |
| Recuento, 18 filtros, restablecer, orden por habilidad | Sí |
| Coincidencias de la búsqueda | Nombre y tipo. **Sin** escudo ni tooltip: con «don» salieron dos casas «Dong» distintas (filas 1 y 2 de 15) que suenan igual, sin nada en Mayús+V |
| Aviso rojo junto al recuento: hay filtros distintos de los de fábrica (`IsAllDefault`) | **No** |
| Sentido del orden, ascendente o descendente (`GetSortOrder`) | **No**: solo «Invertir orden» |
| «Ordenar por» (Rango y otros) | **No**: ninguna función encontrada lo lee ni lo cambia |
| Filtros guardados: elegir, guardar y borrar | **No** |
| Personajes a partir del 100 | No, a propósito; el recuento lo avisa |

El filtro Relación viene puesto de fábrica (`GetFilterWithDefault('relation_filter', 1)`) y la búsqueda solo mira dentro de él: 16 de 41348 al abrir. El recuento no dice por qué son tan pocos.

**Propuesta**: usar la tarjeta de tres líneas de los cortesanos (`courtier_item.courtiers`: fila, habilidades, casa con rasgos, reclamaciones, rito y cultura), que ya tiene los iconos del retrato y los tooltips; añadirle la salud, y decir en el recuento qué filtro Relación hay y si otros están cambiados. Vigilar el coste con 100 personajes. Otras hojas usan la fila corta (`character_list.candidates`): comandante, puestos de la corte y del consejo, heredero, buscar vasallo, agentes, miembros de la casa. Sin comparar aún con sus ventanas.

## Una lección se quedó abierta encima

A las 18:16:20 se abrió la lección «Rightful Liege» desde Pistas. Escape devolvió el foco, pero la ventana siguió abierta: en la captura tapa el buscador. Es lo diseñado (`lesson_sheet.py`: ventana no modal), pero nada se lo dice al jugador. El último botón, «I Understand», es el que la termina. Convendría decirlo al salir con Escape.

## Lo que faltaba (0.18.0)

Pedido del jugador: «Agrega todo lo que falta. […] ctrl+up o down salta de nombre a nombre, la primera línea de cada personaje, y solo up o down navegan por cada línea».

- **Tres líneas por personaje** (`courtier_item.courtiers` con `everyone=True`): nombre, edad, relación, salud, opinión e iconos del retrato; habilidades, con Destreza; casa, rasgos, reclamaciones, rito y cultura. Mayús+V: opinión desglosada, salud y tooltips. Sin los avisos de corte («quiere irse», «sin tutor»), que la fila nativa no muestra.
- **Iconos nuevos** (`MORE_STATUS`): inspiración, obediencia y otro jugador.
- **Recuento**: añade el filtro Relación (espejo `aac_fi_relation`) y `CHARACTER_FINDER_FILTER_SET` si `IsAllDefault` es falso. El aviso de elegir o quitar una búsqueda sigue siendo corto.
- **Coincidencias**: una casa dice su cabeza y sus miembros vivos; una dinastía, su dinasta y sus miembros. Mayús+V da el detalle de casas, dinastías, rasgos, culturas y ritos.
- **Orden**: «Orden ascendente» o «descendente». «Ordenado por: …» sale de una copia de `dropdown_sort_characterlist` (`aac_finder_sort`, mismo nombre interno `sort_options`): solo su elemento activo sabe el criterio.
- **Ctrl+Arriba y Ctrl+Abajo** (`NestedRows.leaps`): también en Cortesanos (F1 y F6), Súbditos (F2) y candidatos de matrimonio. Fin va al nombre del último personaje, no a su tercera línea.

**No es posible con el teclado**

- Cambiar «Ordenar por»: el juego no da ninguna función para elegir un criterio.
- Los filtros guardados: `SelectPresetIndex` solo funciona como evento del desplegable. Sin poder aplicarlos, guardarlos o borrarlos no sirve.

**Sin leer**: los iconos de bando del ciclo dinástico, de güelfos y de gibelinos.

## Cierre en la segunda línea (0.18.1)

Sesión `5ea67a4b`, 0.18.0. A las 18:54:21 UTC se abre el buscador: «41559 characters of 41559. Relation: All». Ctrl+Abajo lee la primera línea de Zhào Xū. Abajo, hacia las habilidades, cierra CK3 con una violación de acceso.

En la pila del volcado `ck3_20261229_035431` están `GetProwessSkill` y `GetValue`. La función existe en `ck3.exe` y en el volcado de tipos, pero ningún `.gui` ni texto del juego la usa. Las otras cinco (`GetDiplomacySkill`…) funcionan: la Corte las lee desde 0.6.5. No depende del personaje ni de la larga lista.

- Destreza sale de `Character.GetSkill('prowess')`, como en las listas de candidatos.
- `check_engine_api.py` no avisó: solo miraba si la función existe, y además ignoraba los nombres que el mod compone por piezas. Ahora señala toda función sin uso nativo que no esté en `VETTED`. Sobre la 0.18.0 señala solo esta.
- Aviso falso «The game has not started loading»: un segundo Intro durante la carga abría otro plazo (`LoadWatch`).

## Prueba de 0.18.1

29 de diciembre de 2026, sesión `2713e58b`, `reader.jsonl` de 19:17 a 19:25 UTC. Sin cierre ni `console.cpp:1245`. `error.log`: guiones del juego y un texto suyo sin localizar («Bangla Company»); nada de la interfaz ni del mod.

**Confirmado**

- La segunda línea, que cerraba CK3: «Diplomacy 16, Martial 6, […] Prowess 8».
- Las tres líneas de varios personajes, con Mayús+V en cada una en «Relation: Your Realm».
- Recuento: 41559 con «All» y el aviso de los 100 primeros; 15 con «Your Realm» y el aviso de filtros cambiados.
- «Sorted by: Rank» y «Order descending».
- Inicio y Fin con 15 y con 100 personajes. Fin va al nombre del último.
- Buscar el rasgo Lustful: 3237 personajes.
- Ctrl+Abajo y Ctrl+Arriba en el buscador; Ctrl+Abajo en Cortesanos (F1).
- Cuatro Intro sobre Continuar y ningún aviso falso de que la partida no carga.
- Con 100 personajes, casi todas las respuestas llegan en menos de 0,7 s. Al pasar de «All» a «Your Realm» y volver a la lista, 3,4 s.

**Fallo: Ctrl+flecha no siempre responde**

De las pulsaciones con más de 0,6 s hasta la siguiente, Ctrl+Arriba y Ctrl+Abajo respondieron 17 de 26 veces; las teclas sin Ctrl, 48 de 50. El cursor no se mueve, así que la tecla se pierde en CK3, no en la voz. Pasa con las pulsaciones que reenvía NVDA y con las físicas.

Causa probable, sin demostrar: los botones exigen `IsCtrlDown` en `enabled` (`CTRL_ONLY`), que CK3 calcula al actualizar la interfaz. Si Ctrl y la flecha llegan casi a la vez, el botón sigue deshabilitado. El atajo `_ctrl_down` ya incluye Ctrl, así que la condición sobra. La misma está en Ctrl+Intro, Ctrl+Inicio y Ctrl+Fin.

**Detalles**

- «Disobedient» en el kan Saru, que gobierna solo: el retrato del juego muestra ese icono con las mismas condiciones.
- Salud: la fila dice «normal» y el juego, en Mayús+V, «Fine».

**Segunda parte, de 19:29 a 19:31 UTC**

- Mayús+V sobre un rasgo (Lustful: efectos y descripción), una casa (Lusatia: dinastía, esplendor y lema) y una dinastía (esplendor).
- Con «chen» salen cuatro dinastías Chén. Se distinguen por el dinasta y los miembros vivos: Chén Jīzhōng, 4; Chén Guī, 1; Chén Hóng, 3; Chén Fèngxiān, 1.
- «Text search. Written: lust. Enter: start a new search» al volver al cuadro. Empezar otra búsqueda borra el texto.
- Quitar una búsqueda: «Search removed: Lustful. 41559 characters of 41559».
- La búsqueda por nombre no tiene detalle: «No additional information».

**Visto una vez, sin explicar**

- 19:29:23: dos Escape en un segundo, justo al abrir el buscador, lo cierran y abren el menú de pausa. CK3 no emitió ningún mensaje hasta las 19:29:34, así que Arriba y Abajo no se oyeron. Entre medias se cambió de ventana.
- 19:29:45: Intro sobre «Buscar por texto», un segundo después de quitar una búsqueda, no hizo nada. A las 19:29:47 funcionó.

**Sin probar**: el salto en Súbditos (F2).

## Pulsaciones perdidas con Ctrl (0.18.2)

El botón miraba `IsCtrlDown` dos veces: en `enabled` y otra vez en su `onclick`. Basta con que CK3 no haya registrado Ctrl en una de ellas, o que ya se haya soltado, para perder la pulsación. NVDA reenvía Ctrl+flecha con duración casi nula, lo que lo agrava.

`gui_expr.CTRL_SHORTCUT` sustituye a `CTRL_ONLY` y solo excluye Alt y Mayús, porque el atajo `_ctrl_down` ya incluye Ctrl. En las pulsaciones perdidas el cursor no se movió: CK3 tampoco las tomó por una flecha sin Ctrl.

Para comprobarlo en el registro: contar las pulsaciones de Ctrl+flecha con respuesta. En 0.18.1 fueron 17 de 26.

### Prueba de 0.18.2

29 de diciembre de 2026, sesión `c6b42f47`, de 19:56 a 20:02 UTC. Sin cierre, `console.cpp:1245` ni errores de la interfaz. Salida normal al escritorio con Ctrl+Intro.

| Pulsaciones de Ctrl+flecha | Total | Avanzan |
| --- | --- | --- |
| Buscador, 19 abajo y 19 arriba | 38 | 37 |
| Cortesanos (F1, Ctrl+3) | 2 | 2 |
| Súbditos (F2, Ctrl+2, Av Pág) | 3 | 3 |

Cuenta el movimiento del cursor, no la voz: al pulsar deprisa solo se oye el último nombre. No cuenta seis pulsaciones donde no había lista: una mientras el buscador aún buscaba, tres en el resumen de Súbditos y dos en Relaciones de F1.

Con el criterio de 0.18.1 (más de 0,6 s hasta la tecla siguiente) responden 23 de 24, frente a 17 de 26. Refuerza que la causa era `IsCtrlDown`.

- La perdida, Ctrl+Arriba a las 19:59:15, coincide con respuestas lentas, de 0,7 s. Cuatro segundos después, una sola pulsación avanzó dos nombres. Sin explicar.
- En el resumen de Súbditos, Ctrl+Abajo no hace ni dice nada: los nombres están en la categoría siguiente (Av Pág). El jugador lo pulsó tres veces.
- Ctrl+2 en F2, 19:59:57: la pestaña habló 7 s después, recién vuelto de otra ventana. A las 20:00:48 no respondió. Es un atajo del propio juego (`sub_tab_2`), que 0.18.2 no toca.

## Qué probar

C, Intro en «Buscar por texto», «domnall», Intro, Abajo una vez y Arriba: debe decir «Escrito: domnall».
Después, elegir una coincidencia y oír el recuento; Fin e Inicio.
En 0.18.0: Ctrl+Abajo y Ctrl+Arriba, las tres líneas de un personaje con su Mayús+V y Av Pág para oír el orden.
