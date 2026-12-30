# Inicio y Fin en todas las vistas: 0.22.0

Pedido del jugador (30 de diciembre de 2026): «Hay que implementar que todas las vistas usen la tecla Home y End para saltar al inicio y fin». Sustituye a su decisión de 0.21.1 de no extenderlo.

## Qué hace

Inicio y Fin van al primer y al último elemento **de la categoría o sección actual**. Fin salta lo oculto y entra en lo desplegado: en el dominio de F2 llega a la última posesión del último condado.

- **Hojas de campaña y de pausa** (las 101 de `campaign_sheets.SHEETS`): `Sheet.section_edges` está activado por defecto. Una hoja nueva los lleva sin pedirlos. Mientras se escribe en un campo de texto, las teclas son del campo.
- **Resumen de Alt+Z** (`campaign_summary.edge`) y **acantonar** (`station_probe.edge_index`).
- **Menú principal** (`main_menu.edge_expression`): extremos de la sección; en los DLC, primera y última fila.
- **Nueva partida**: fechas, escenarios y personajes (`bookmark_accessibility.navigation`), Opciones, preajuste de reglas y detalle de un DLC (`semantic_gui.keyboard`), bienvenida del tutorial (`tutorial.window_controller`) y las dos fichas de personaje (`character_details`, `character_related`, `lobby_character`).
- **Ya los tenían**: eventos, regiones, reglas, lista de DLC, Cargar y Configuración.

## El Inicio del juego

El juego usa Inicio para ir a la capital (`go_to_capital`). `campaign_sheets.home_key_gate` lo cede con el foco en el mapa, en un evento o en cualquier hoja, con el menú de pausa abierto y al acantonar. Solo queda activo con el foco en una ventana sin lectura del mod.

`EDGE_SHEETS`, la lista de hojas que lo cedían, ya no existe. `FILTER_VIEWS` sigue decidiendo la X.

**Cambio de comportamiento**: en la vista de condado, Inicio enfocaba la capital. Ahora va al primer elemento de la vista. Para ir a la capital: Escape y después Inicio.

## Notas técnicas

- El diario de las colecciones de Nueva partida solo admite pasos `U` y `D`. Inicio y Fin escriben tantos como la colección más larga, y no hizo falta cambiar el protocolo.
- `campaign_summary.adapt_hud` comprueba que el HUD no use las teclas del resumen. El Inicio del mapa (`aac_province_home`) es del mod y se calla con el resumen abierto.
- Los receptores añaden unos 1,7 MB de GUI a 46,7 MB (3,5 %). La sentencia más larga, en la vista de condado, tiene 26 480 caracteres.

## Sin cubrir

Las ventanas del juego sin lectura del mod. El árbol genealógico del juego usa Inicio para volver a tu personaje, y no se ha tocado.
