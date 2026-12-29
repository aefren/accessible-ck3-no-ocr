# Caballeros y galardones: 0.19.0

Pedido del jugador (29/12/2026), con una captura de «Knights and Accolades»: «Debe ser fiel a lo que se ve en la imagen. En estos momentos no puedo asignar caballero».

## Qué fallaba

Cambiar el permiso de un caballero (Permitir, Obligar, Prohibir) ya funcionaba. Lo que no se podía hacer era conceder un galardón, que es lo que pide la lección «Accolades» («Select an unassigned Accolade»):

- La hoja no leía la fila de galardones, así que el «+» no existía para el teclado.
- La ventana que abre ese «+» (`create_accolade_view`) no tenía lectura.

Tampoco se leían la eficacia, el botón de invitar caballeros, los permisos ni quién sirve ya como caballero.

## Qué cambia

**Caballeros y galardones** (`knights_sheet`, AACKN1), en el orden de la pantalla:

- **Galardones**: título, número y límite, galardones concedidos y huecos, libres o bloqueados. Intro en uno libre abre Crear galardón. Si alguien puede recibirlo, el hueco dice «hay candidatos» (en pantalla se resalta).
- **Caballeros**: número y máximo, eficacia, decisiones de invitar, Permisos y la lista. Cada fila añade «sirve ahora» (el yelmo), la opinión y los iconos del retrato.
- **Permisos**: la ventana lateral que abre el botón o la tecla F. Solo existe mientras está abierta.

**Crear galardón** (`create_accolade_sheet`, AACAC1): Intro elige el caballero, el nombre y el atributo inicial; Ctrl+Intro crea. Si no se puede, dice el motivo del juego.

**Un galardón** (`accolade_sheet`, AACAV1): nombre, caballero, interacciones, atributos, rango, gloria, escuderos, historia y retirar. **Añadir un atributo** (`accolade_attribute_sheet`, AACAB1): Intro elige y Ctrl+Intro añade.

## Quién aparece como candidato

El juego solo lista a quien cumple todo esto: está en la lista de caballeros, tiene proeza 8 o más, tiene algún atributo de galardón posible y no posee un título superior a baronía. La hoja usa la misma condición y la explica con Mayús+V. Si nadie la cumple, lo dice.

En la partida de la captura, el conde Donnchad tiene proeza 12, pero su título lo excluye. Los demás cortesanos no llegan a 8. Queda el invitado Fiachnae, con 9, si el juego le reconoce algún atributo.

## Límites

- Los desplegables Casa y Vasallos de los permisos se leen, pero no se cambian: el juego solo los aplica desde el propio desplegable. Es el mismo límite que «Ordenar por» en 0.18.0.
- El caballero y el atributo sin elegir son objetos nulos, y leerlos puede cerrar CK3. Todo lo que los usa se crea solo después de elegirlos.
- Mientras se escribe un nombre, las flechas pasan al campo y Escape solo cancela el cambio.

## Comprobaciones

Pasan `test_knights_sheet`, `test_accolade_sheets` (nuevo), `test_engine_api`, `test_main_tab_sheets`, `test_sheet_engine`, `test_idle_cycles`, `test_expression_budget`, `test_translation`, `test_dev_payload`, `test_front_menus`, `test_interaction_menu_outliner`, `test_neighbors_sheet` y `test_station_probe`. `check_engine_api`: 0 ausentes, 0 de aridad y 0 sin uso nativo. No se pasaron la suite completa ni `tests/test-dev-install.ps1`, que tiene un caso nuevo para actualizar desde 0.18.6.

## Resultado en partida (sesión `d736b019`)

**Recorrido por el jugador**: las tres categorías, los permisos (proeza mínima y casillas cambian y se releen), el hueco sin asignar, un hueco bloqueado con su motivo y la lista de candidatos de Crear galardón. Sin `console.cpp:1245` ni errores de GUI de estas ventanas.

Fiachnae salió como único candidato y «no disponible». El motivo del juego, con Mayús+V, es que no sirve como caballero: es un invitado y habría que reclutarlo.

**En la sesión `9e8092ff` (0.19.1)** el jugador creó el primer galardón: eligió a Fiachnae, cambió el atributo inicial de «Thug» a «Marauder», leyó el coste (100 de prestigio) y confirmó. Se abrió la ventana del galardón, la recorrió entera y volvió a Caballeros, que ya decía «Accolades: 1 of 1».

**Sin probar**: cambiar el nombre, las interacciones con el caballero, la historia, retirar el galardón y añadirle un atributo (no hay ninguno sin gastar hasta subir de rango).

En 0.19.1 el motivo se dice en la fila y los títulos dejan de repetirse ([esperas-del-emisor-0.19.1.md](esperas-del-emisor-0.19.1.md)).
