# Vistas pendientes: qué se puede accesibilizar rápido

24 de diciembre de 2026, sobre 0.14.0 y CK3 1.21.2. Estado: **investigado, sin código**. Hubo dos pruebas de generación en memoria, sin cambiar el repositorio ni abrir el juego. Actualiza el [inventario de octubre](ventanas-sin-accesibilidad-2026-10-12.md).

## Conclusión

Lo más rápido no es adaptar ventanas de una en una, sino completar piezas que varias comparten:

1. **Selectores de decisiones.** Un cambio en la hoja de decisiones que ya existe abre 41 usos: elegir personaje, condado, rito, dogma, lugar sagrado y otros.
2. **Elegir título, artefacto, distrito u hombres de armas** en la ventana común de interacciones. Hoy dice «Elegir otro: lectura pendiente». Afecta a un máximo de 98 interacciones.
3. **Una sola hoja para cinco ventanas de interacción**: revocar título, conceder títulos, chantaje, puesto del consejo y puesto de la corte. Son 11 interacciones.

Los tres lotes suman una sola hoja nueva en el registro.

Aparte, por importancia y no por rapidez, falta la **ventana de sucesión**, la que sale al morir tu gobernante. No tiene lectura y ESTADO.md no la menciona.

## Estabilidad entre versiones

La primera versión de CK3 que admitió el mod fue la 1.20.0.3. Después vinieron 1.20.1.1, 1.20.1.2, 1.21.1 y 1.21.2.

### Cómo se ha medido

- **Hashes.** El historial de `tools/event_contract.json` guarda los de 126 a 133 archivos en cada versión.
- **Fecha del archivo en la instalación.** Los 61 archivos con hashes desde 1.20.0.3 y fecha del 17 de octubre no han cambiado desde 1.20.1.1. No hay ninguna excepción, así que la fecha sirve para los archivos sin hash.
- **Recuento de octubre.** Para los archivos sin hash se comparan líneas, acciones y listas con el inventario hecho en 1.20.0.3. Si coinciden, es probable que sean iguales, pero no está demostrado.

### Resultado

Quedan 109 archivos de ventana sin lectura propia, incluidos algunos de depuración. **68 no han cambiado desde 1.20.1.1**:

- 20 son idénticos desde 1.20.0.3, demostrado por hash.
- 37 son probablemente idénticos desde 1.20.0.3.
- Los otros 11 cambiaron en 1.20.1.1 o no tienen datos anteriores.

**Estables y útiles para el jugador:**

- Interacciones: chantaje, puesto del consejo, facción de pretendiente.
- Guerra: resultado de la guerra, elegir comandante, puntos de reunión, intención de incursión.
- Título: historia, añadir ley, elegir título, arrendar baronías.
- Cultura y fe: añadir tradición, sustituir pilar, hibridar cultura, convertirse a otra fe.
- Impuestos: las cinco ventanas de recaudadores.
- Actividades: invitados, intención, registro, opciones de viaje.
- Otras: nombrar heredero, buscador de personajes, crear y ver reconocimientos, presupuesto del tesoro, tipo de corte, idiomas, árbol dinástico.

**Tocadas por 1.21, pero casi iguales** (líneas añadidas o quitadas):

- Asedio: 7 de 3125.
- Gran guerra santa: 2.
- Lucha: 6.
- Planificador de viajes: 4.
- Sucesión: 12 añadidas.
- Leyendas: 12 añadidas.
- Detalle de artefacto: 11 añadidas.
- Buscar vasallo: 7 añadidas.

**Inestables o nuevas, mejor dejarlas para después:**

- Inventario: casi todas sus líneas cambiaron.
- Libro de cuentas: unas 550 líneas quitadas y 645 añadidas.
- Concubina: de 297 a 531 líneas.
- Confederación: de 1076 a 1954.
- Colegio cardenalicio: de 919 a 1229, en 1.20.1.2. Desde entonces no ha cambiado.
- Puestos de la corte: de 1142 a 1548.
- No estaban en octubre: república, asamblea, güelfos y gibelinos, bien comercial, cambiar ley.

Que una ventana sea estable no garantiza que lo sean sus plantillas. `shared/lists.gui` cambió en 1.21 e `interaction_templates.gui` en cada parche. Tras una actualización hay que seguir pasando `check_engine_api.py`.

## Patrones comunes

### A. Selector de decisiones

Once widgets usan el controlador `select_scope_object`. Comparten modelo (`GetEntries`), acción (`OnSelect`), `IsSelected`, `IsEnabled` y `GetTooltip`. Solo cambia de dónde sale el nombre.

Usos en las decisiones: personaje 8, dogma 8, condado 5, rito 5, lugar sagrado 4, ruta comercial 4, mercado 3, y uno cada uno artefacto, edificio, categoría de bienes y monopolio.

- **Precedente**: `DecisionOptions` en `decision_detail_sheet.py`, que ya lee las listas de opciones.
- **Prueba en memoria**: el código actual genera los 11 con las mismas variables que la hoja. La expresión más larga mide 1,7 KB.
- **Queda fuera**: crear orden sagrada y elegir título por rango, que usan otros controladores.

### B. Elegir objetivo en la interacción común

Usan la ventana común 76 interacciones que piden título, 17 artefacto y 5 distrito. Es un máximo: incluye alguna de depuración y otras que quizá no se ofrezcan al jugador. Los hombres de armas tienen también su selector, sin contar aquí.

- **Precedente**: `interaction_parts.monopoly()`, que ya lista, elige y cierra el selector.
- **Títulos**: `GetTitles` con `InteractionTitleItem` da nombre, elegido, disponible, tooltip y acción.
- **Cuidado**: el botón nativo de artefacto, distrito y hombres de armas alterna la lista. El mod la lee sin abrirla, así que debe cerrarla con `Clear`; con `Toggle` la abriría.

### C. Ventanas propias de interacción

Las cinco comparten con la común el encabezado y el envío. La respuesta está en cuatro (falta en conceder títulos), los efectos en tres (faltan en los dos puestos) y el coste y las opciones en dos cada uno. Cada variante debe ocultar lo que su ventana no tiene.

- **Precedente**: `war_choice_sheet.py`, una hoja con una variante por ventana.
- **Prueba en memoria**: las cinco se generan con las mismas claves y sin choques de teclas. Cada ventana crece unos 220 KB.
- **Diferencias por resolver**: el tipo de gobierno y el límite de dominio al conceder títulos, y los puestos vacantes del consejo, cuyo consejero puede ser nulo.
- **Aparte**: concubina se parece al matrimonio y ha cambiado mucho. Facción de pretendiente tiene dos listas. Migrar depende del mapa.

### D. Listas de personajes

Más de 20 ventanas pendientes usan `CharacterSelectionList`, que `character_list.py` ya lee en consejo, corte, matrimonio, casa y muertes. La fila nativa elige con `OnClick('character')` y da el motivo si no se puede. Los filtros están en `character_list_controls.py`.

- **Elegir**: comandante, agente de conjura, contribuyente de un gran proyecto, títere, buscar vasallo, heredero, recaudador, vasallos de un recaudador, invitado especial, objetivo de la intención.
- **Consultar**: buscador de personajes, miembros de una organización, participantes de una situación o de una lucha.

El buscador necesita además escribir texto. Hay precedente en guardar partida.

### E. Elegir y confirmar

Intro elige y Ctrl+Intro confirma, como en el enfoque de educación: añadir tradición, sustituir pilar, tipo de corte, intención de incursión, arrendar baronías, añadir ley al título, obligaciones del recaudador, heredero.

### F. Solo lectura con uno o dos botones

- **Resultado de la guerra**: sin listas y con cerrar como única acción.
- **Historia del título**: una lista. La hoja del título ya la abre con «sin lectura todavía», igual que buscar vasallo y las leyes de sucesión.
- **Asedio**: 3787 líneas, pero solo cinco acciones y una lista. Se parece a incursión y combate.

## Orden propuesto

1. **Lote 1, sin hojas nuevas**: selectores de decisiones (A) y objetivos de la interacción común (B).
2. **Lote 2, una hoja**: las cinco ventanas de interacción (C). Reutiliza la lista de títulos del lote 1.
3. **Lote 3, por importancia**: sucesión, resultado de la guerra y asedio. La sucesión es la más compleja: pestañas, títulos heredados y perdidos, y elegir otro personaje.
4. **Lote 4, lo que cuelga de la hoja del título**: historia, buscar vasallo y leyes de sucesión.
5. **Lote 5, familias completas**: selectores de personaje (D) y elegir y confirmar (E). Empezar por comandante, heredero y agente de conjura.

Conviene dejar para el final el libro de cuentas, el inventario, la administración, la república, el diseñador de gobernantes y lo que depende de pinchar en el mapa.

## Cómo ir más rápido

- **Agrupar por familia.** La hoja de incursión tiene 110 líneas, pero su entrega tocó 24 archivos. En 0.3.9 se entregaron cuatro hojas tocando 26, y en 0.4.4 cinco tocando 33.
- **Quitar listas repetidas.** Cada hoja obliga a editar `build_mod.py`, `dev-common.ps1` y las listas de `test_sheet_engine.py`. Cada versión obliga a cambiar cuatro pruebas. Casi todo puede salir de `campaign_sheets.SHEETS` y `build_mod.VERSION`.
- **Pasar al motor la apertura solo con latido.** Unas 25 ventanas pendientes no declaran su `_show` y `_hide` como espera `main_tab_sheet.lifecycle`, que las rechaza. `claimants_sheet.py` ya lo resuelve a mano; basta con convertirlo en una función común.
- **Corregir `survey_window.py`.** Busca CK3 en `C:`, donde ya no está. Mientras tanto necesita `--game`.

## Límite: el tamaño del HUD

- `hud.gui` pasó de 7,7 MB con 73 hojas (0.10.0) a 8,9 MB con 79 (0.14.0): unos 0,2 MB por hoja.
- La mitad es una sola condición, `NATIVE_BLOCKER`: 20 KB repetidos 221 veces. Crece con cada hoja.
- La expresión más larga mide 24 KB y el límite de la prueba es 64 KB. Hay margen para los lotes 1 a 4.
- Antes del lote 5 conviene calcular esa condición una vez por pulso, como propone [el análisis de 0.7.14](pico-memoria-arranque-0.7.14.md).

## Sin comprobar

- Nada de esto se ha probado en el juego. Las pruebas en memoria acreditan que se genera, no que se lea bien.
- Qué se oye hoy al morir el gobernante. Sus botones heredan Intro del juego, así que podría pulsarse sin aviso.
- La clase de ventana de cada una, que decide si la hoja toma el foco. La sonda `AACZ1` lo dirá al abrirlas.
- Cuántas de las 98 interacciones con objetivo llegan a ofrecerse al jugador.
