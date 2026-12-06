# Todos los iconos de los textos del juego — 0.10.1

Pedido del jugador (7 de diciembre de 2026, captura del evento «Cradled by Death»: «Encontré una opción de evento que no se
puede leer, y bloquea la continuidad del juego. Evalúala»), y tras la evaluación, «(a)+(b)»: añadir el icono de la muerte y,
de una vez, todos los iconos que faltaban en los textos de eventos, con una prueba que los recorra. Después, con la captura
de «Far From Home» («Ahora encontré otro similar. Creo que es necesario cubrir los que faltan»; retiró la autorización del
commit que acababa de dar): todos los iconos que define el juego. Es la misma entrega 0.10.1, aún sin commit.

Estado: los 88 iconos de eventos, **confirmados por el jugador** (sesión a0c8da7f); los 770 restantes, **implementados,
comprobados técnicamente y confirmados por el jugador** (sesión a3827a35, «Ya funciona»: «Far From Home» se leyó con
«Converts to Catholicism. Catolicismo» e Intro pasó al juego; sin `protocol_error`). Solo cambia la compañera (los
catálogos `ICONS`); la GUI generada es la misma salvo la versión.

## Causa (sesión 1e6ad624, run 31528385, CK3 en inglés)

`birth.3012` («Cradled by Death»: la madre muere en el parto) tiene una sola opción, «Such tragic beginnings...». Sus
consecuencias llegaron así:

```
Will Happen • You gain [stress_gain_icon] 20 Stress
Has Happened • [death_icon] Countess Tailltiu died
```

`death_icon` (el icono de `CHARACTER_DEATH_EFFECT*`, en todo efecto de muerte) no estaba en `ICONS`.
`collection_model._describe_icon` rechaza la fila entera ante un icono desconocido: cinco `protocol_error` «AACE1: Icono de
descripción no reconocido: death_icon» y, cada vez, «This part of the event could not be read».

**Por qué se quedó sin salida**: tras un error AACE1, `main.py` pone `event_read_error` y el contexto del teclado da
`can_activate: False`; `event_model` no deja pasar Intro (por diseño: no elegir algo que no se ha leído). El registro muestra
el Intro de las 6936,156 con `blocked_event_background: true`, y también los dos Escape. Como el evento solo tiene esa opción,
no había forma de seguir; el jugador salió por el menú de pausa con `autosave_exit` («Quit from inside game», 05:24:37).

Con `death_icon` añadido, la trama real del registro se lee entera, sin más elementos desconocidos detrás:
«Will Happen • You gain 20 Stress. Has Happened • Character Death. Countess Tailltiu died».

## Alcance: 88 iconos

Es el mismo tipo de fallo que 0.7.8.1, que dejó anotado el riesgo de los iconos `@x!` sueltos. Contando los archivos de
localización de eventos, efectos, condiciones e interacciones (en la ruta: `event`, `effects_l`, `triggers_l`,
`interaction`), usaban 131 iconos y faltaban 88 (266 de 896 apariciones en inglés). Los dos idiomas usan los mismos.

Se añaden los 88 a `ICONS` de `voice_text_english.py` y `voice_text_spanish.py`, con el nombre que da el propio juego:

- Concepto `game_concept_*`: muerte de personaje, cautivo, anzuelo (`weak_hook_icon`, `hook_on_me_icon`), prisión, delito
  (`portrait_punishment_icon`), conjura, guerra, rival, amigo, deuda, concubina, caballero, matrimonio, edificio, privilegio,
  ruta comercial, mercado, prosperidad, tributario, cliente, contratos, nivel de devoción (los cinco `piety_level_*`), nivel de
  fama, directiva (los seis `directive_*`), fe, cultura, control, hombres de armas, Mandato del Cielo…
- Rasgo: eunuco, peregrino, hachi (`hajjaj_trait_icon`, rasgo `hajji`), carne de cadalso, juerguista.
- Terreno: los catorce terrenos (`desert`, `forest`, `hills`…).
- Clave de texto: antagonista y armoniosa (unidad de la casa), toma de control hostil, interrogar, robar pericia de artículos,
  trabar amistad, insignia (`badge`).
- A mano, de las palabras junto al icono: `cross_icon` → «No» (la cruz de «no aceptará») y `raze_icon` → «Raze» / «Arrasar».

Si el texto junto al icono ya dice su nombre («@forest! Forest»), la regla de 0.1.13 no lo repite.

## Segunda parte: los 770 iconos restantes (sesión a0c8da7f)

«Far From Home» (un extranjero pide quedarse en la corte) tiene tres opciones; la primera falló ocho veces con «AACE1: Icono de
descripción no reconocido: catholic_icon». Su consecuencia «Converts to [catholic_icon] Catolicismo» lleva el icono de la fe,
que el juego escribe al mostrar una fe: los iconos de fe no salen en la localización, así que la prueba de la primera parte no
los veía. El universo correcto son los iconos que define la GUI (`texticon = { icon = … }` en `gui/**/*.gui`): 984, de los que
faltaban 770.

Nombres, por orden de preferencia (programa de una vez; los catálogos llevan el resultado, no el programa):

| Grupo | Fuente del nombre | Ejemplo |
| --- | --- | --- |
| Fes (`gui/shared/texticons_religion.gui`) | la fe o el rito que declara esa textura en `common/religion/faith_types` y `rite_types`, o la clave de la fe | `catholic_icon` → Catholicism / Catolicismo |
| Fes personalizadas o reformadas | concepto de fe | `tengri_reformed_icon` → Faith / Fe |
| Piedad, devoción, fama, renombre, salud | su concepto | `piety_level_3_icon_islam` → Level of Devotion |
| Mercancías (`resource_*`) | `trade_good_*` | `resource_wood` → Wood / Madera |
| Hombres de armas | el tipo base o el único tipo que usa la textura (`common/men_at_arms_types`) | `heavy_cavalry_icon` → Heavy Cavalry |
| DLC (`icons/dlc/dlc_0NN.dds`) | la clave `DLC0NN_*` | `wrath_icon` → The Northern Lords |
| Otros | `game_concept_*_i`, clave del juego con el mismo nombre, clave `…_icon` que lo contiene, concepto enlazado junto al icono | `merit_level_3_icon` → 7th Rank / 7.º grado |
| A mano (123) | conceptos o las palabras junto al icono | `check_icon` → Yes / Sí; `small_dot` → No; indicadores de cambio → Rising, Falling, Unchanged |

Las imágenes de depuración se dicen «Debug» / «Depuración» y las capturas del tutorial y de los consejos del reino, «Image» /
«Imagen»: no son conceptos, pero tampoco deben bloquear nada. Con el juego en español, el nombre de una fe junto a su icono no
se repite («Se convierte al Catolicismo»); en inglés se oye «Converts to Catholicism. Catolicismo» (la partida llama así a
esa fe).

## La ficha de personaje no cambia

`character_sheet_model` callaba los iconos que preceden a su nombre (`SILENT_ICONS`: niveles de fama, devoción, renombre y
calidad del ejército, puestos de la corte, cautivo, hijo, condado, caballero, categorías de mercancías) solo cuando no tenían
significado. Ahora todos lo tienen, así que `SILENT_ICONS` se mira antes que el catálogo: la ficha se oye igual que antes
(«Progreso a: Distinguido», no «Nivel de fama. Distinguido»). `test_character_sheet` daba por desconocido
`danish_huskarls_icon`; ahora comprueba lo contrario, y «Huscarles: 300» se sigue oyendo igual.

`test_translation.SpanishLiteralGuardTests` tomaba por español seis nombres ingleses del juego con tildes (Achamánism,
Bondí, Mandé, Táltosism, Khyarwé Bön, Sadr al-Islam); `GAME_ENGLISH_NAMES` los exceptúa.

## Pruebas nuevas

`test_all_game_text_icons_are_supported` exige que todos los iconos que define la GUI del juego instalado estén en
`DESCRIPTION_ICONS`; `test_all_icons_keep_semantic_text_in_source_and_engine_forms` ya comprobaba que cada nombre se dice, y
ahora recorre los 993. `test_far_from_home_option_reads_the_faith` decodifica la consecuencia real de la fe en los dos
idiomas. `test_description_icons` importa `tests/translation.py`: solo, fallaba ya antes (11 fallos) porque el español de las
expectativas lo fija ese módulo, que solo importaban otras pruebas. `test_event_localization_icons_are_supported` recorre esos archivos de la localización inglesa y
española del juego instalado y exige que todos sus iconos estén en `DESCRIPTION_ICONS`: un parche que traiga un icono nuevo
falla en las pruebas, no en la partida. `test_cradled_by_death_option_reads_the_death_effect` decodifica la trama real de la
sesión.

## Lo que no cambia

- Un icono desconocido sigue rechazando la fila y bloqueando Intro en un evento (opción (c) de la evaluación, no elegida).
  Ya no queda ninguno de los que define el juego 1.21.1.1; un parche que añada iconos falla en las pruebas. Otros errores de
  lectura de un evento (un formato o un enlace desconocidos) siguen bloqueando Intro.
- `death_icon` se dice con el nombre del concepto («Character Death», «Muerte de personaje»), siguiendo el criterio del catálogo.

## Comprobación

- Técnica: ver la sección de 0.10.1 en `AGENTS.md`.
- En el juego (sesión a0c8da7f, run 2f54529b, «Ahora si funcionó»): `autosave_exit` trajo de nuevo el evento. Se oyó
  «Option 1 of 1. Such tragic beginnings...» y, al desplegarla, «Consequences of option 1. Will Happen • You gain 20 Stress.
  Has Happened • Character Death. Countess Tailltiu died»; Intro pasó al juego (`can_activate: true`,
  `blocked_event_background: false`). Sin `protocol_error` ni `console.cpp:1245`; `error.log` solo con errores del juego.
