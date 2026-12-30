# Inicio y Fin en la ficha y otras hojas: 0.21.1

Fallo comunicado por el jugador: «No funciona Home y End en F1». Sesión `6e57f9a0`.

**Causa.** Las hojas con extremos de categoría solo atendían Ctrl+Inicio y Ctrl+Fin. En el registro hay cuatro pulsaciones de Inicio y cuatro de Fin, sin Ctrl y sin voz, en F1 y en el inventario. Además, Inicio llegaba al juego (`go_to_capital`), que movía la cámara a la capital sin aviso.

**Arreglo.** Inicio y Fin van al primer y al último elemento de la categoría, con Ctrl o sin él. Vale en la ficha (F1), fe, cultura, divergir la cultura, crear rito, creencias personales, convertirse, inventario, detalle de artefacto y linaje.

- `sheet_engine.section_edge_buttons` añade los dos botones sin Ctrl. Las categorías con `edges` conservan los suyos.
- `campaign_sheets.EDGE_SHEETS` y `home_key_gate` ceden el Inicio del juego en esas hojas. La X nativa no se cede. Una prueba compara la lista con las hojas.

**Sin cambiar.** En las hojas sin extremos (Mi señorío, Consejo, vista de condado…), Inicio sigue siendo del juego y Fin no hace nada. El jugador decidió no extenderlo a ellas (30 de diciembre de 2026). Ese mismo día cambió de decisión: ver [0.22.0](inicio-y-fin-en-todas-las-vistas-0.22.0.md).

**Confirmado en partida** (sesión `b917ea4a`): F1 propia y ajena, inventario, linaje y detalle de artefacto.
