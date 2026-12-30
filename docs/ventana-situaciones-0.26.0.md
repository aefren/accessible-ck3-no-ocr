# Situaciones, Leyendas y Pestes: 0.26.0

Pedido del jugador (31 de diciembre de 2026), con tres capturas de la misma ventana, una por pestaña: «Hay que trabajar en implementar la accesibilidad de la vista de plagas, que se abre con la tecla P. Mejorar lo que ya se lee para que sea fiel a lo que se ve». Se comparó cada captura con lo que se oyó en la sesión `8e5c2f2e` (0.25.2).

## Qué faltaba y qué se oye ahora

Las tres pestañas dicen su nombre al abrirse. Antes, con Ctrl+1, 2 y 3 no se sabía en cuál se estaba.

### Pestes (P, o Ctrl+3)

- **Médico personal**: está al pie de la ventana y no se leía. Al final de la lista, y también del detalle de una peste: «Personal Physician: Áed ua Canannáin, opinion +65», salario, aptitud, efectos y una fila por tarea, activa o no. Intro abre su ficha; en una tarea, la activa o la desactiva. Sin médico, «vacant», e Intro abre el nombramiento. Mayús+V lee los tooltips, con el desglose de la aptitud.
- **Lugar del brote**: en pantalla es un enlace. Intro abre la vista de la baronía y mueve la cámara; Mayús+V dice condado, terreno y resistencia. Antes, «Sin información adicional».
- **Tooltip de la enfermedad**: decía «Murchad suffers from camp fever», y no la tenía. Se pide ahora sin personaje, como lo hace la ventana.
- **Detalle de una peste**: el encabezado dice la peste, «Nearby Plagues: Spotted Fever». Antes sonaba igual que la sección de la lista.
- **Textos en inglés** con las palabras y el orden del juego: «Outbreak began in An Longphort», «Infected Baronies: 3», «Over 10%».

### Situaciones (0, o Ctrl+1)

- La ventana separa «Your Situations» y «Other Situations». La hoja las juntaba: con la captura del jugador leía «Major (2)» donde la pantalla dice «You are not involved in a Situation, Struggle, or Story». Ahora son sus dos pestañas, con el texto y el recuento del juego. Alt+1 y Alt+2 son nativas; la última fila de cada una también cambia a la otra.
- La descripción de la cabecera de la ventana.
- **Botón del ojo**: cada situación dice si su atajo se ve en la interfaz, y Ctrl+Intro lo muestra u oculta.

### Leyendas (L, o Ctrl+2): hoja nueva, AACLN1

Se abría en silencio. La tecla L del juego ya la abría.

- Primero, lo que está siempre arriba: la leyenda que impulsas o la que has elegido, con una fila por dato, o «You are not promoting a Legend» con las instrucciones del juego.
- Con Derecha, la pestaña interna visible: **Realm Legends** (semillas, en formación, completadas y el **cronista de la corte** al pie), **Distant Legends** y **Legend Library**. Cada sección dice su recuento y, vacía, el texto del juego. Alt+1, 2 y 3 cambian de pestaña, y también sus filas.
- Sobre una leyenda, Intro es el clic (elegirla y abrir su crónica) y Ctrl+Intro el clic secundario (elegirla y llevar la cámara). Sobre una semilla, Intro es el botón «más», o dice qué falta.

## Cómo está hecho

- `court_position_footer.py`: el pie nativo `court_position_footer_vbox` es el mismo para médico y cronista. `Footer(clave, puesto, prefijo, shown)` da sus filas, sus lectores y sus variables. La ocupación se pregunta con `GetPlayer.GetCharacterEmployedAs('…').IsValid`, como `window_inventory.gui`; lo demás cuelga de los `datacontext` del puesto y solo existe con él ocupado.
- `sheet_engine`: `RowAction.context` (una línea fija con su propio objeto: el lugar del brote es un `Province`), `Variant.ctrl` y `Variant.context` (cada tipo de hijo con su Ctrl+Intro) y `Sheet(named=True)` (dice su nombre al abrirse).
- `legends_sheet.py`: una sola definición de las líneas de una leyenda (`card_lines`) para las listas y para la tarjeta de arriba. La visibilidad de cada línea de la tarjeta se copia a una variable desde dentro de la leyenda: `And` no cortocircuita, y sin leyenda elegida preguntaría a un objeto nulo.
- La apertura de Leyendas es por latido y por `_show`/`_hide`: el juego no consulta `IsGameViewOpen('legends')`. En `SHEETS` va detrás de Pestes, cuya ventana no tiene `_hide` y tarda dos pulsos en darse por cerrada.
- `window_legends.gui` ya era una salida de la capa de eventos (`event_contract.json`): la hoja se añade sobre ella y el inventario del instalador no cambia. Repetir el archivo en `dev-common.ps1` haría que el arranque rechazara el recibo.

## Límites

- **Crónica y creación de una leyenda**: dos ventanas más, sin lectura. Impulsar, dejar de impulsar, mejorar y completar una leyenda están en la crónica, así que todavía no se pueden hacer con el teclado. Al abrirlas se dice «not readable yet».
- La ventana propia de una lucha sigue sin lectura.
- El plegado de las secciones de Leyendas es de la hoja: el del juego vive dentro de su botón y no se puede leer.
- El tooltip del modo de mapa de pestes, que en la captura sale por el ratón quieto, sigue aplazado por decisión del jugador (0.7.4).
- **Pestes se reabre sola tras Escape** (0.7.4): en los dos cierres con Escape de la sesión `8e5c2f2e` no volvió a abrirse. No se ha cambiado nada; sigue como fallo conocido hasta tener más registros.

## Comprobado

- Pasan `test_legends_sheet` (nuevo, 10 pruebas), `test_epidemics_sheet`, `test_interaction_sheets`, `test_sheet_engine`, `test_war_sheets`, `test_main_tab_sheets`, `test_translation`, `test_expression_budget`, `test_idle_cycles` y las cuatro de versión.
- `check_engine_api` sobre una generación completa: 0 ausentes, 0 de aridad y 0 sin uso nativo.
- No se pasaron la suite completa ni `tests/test-dev-install.ps1`.
- `PdxGuiTabs` no es global: solo lo ven los descendientes del bloque con `BindTabsContext`. La hoja de Situaciones cuelga de él, y una prueba lo fija.
- La partida del jugador, sesión `1475c421`, confirma las tres pestañas, el médico y sus tareas, el lugar del brote y la separación de Situaciones, sin errores de consola del mod. Corregido después: la ayuda de una tarea empezaba por un punto, porque la descripción de la orden llega vacía; ahora empieza por su nombre. El cronista no sale sin el DLC Legends of the Dead, como en la ventana.
- Lo que falta por probar está en [pruebas-pendientes.md](pruebas-pendientes.md).

