# El color de los artefactos no se lee: 0.21.2

Fallos vistos en el registro de la sesión `b917ea4a`, al revisar las pruebas del jugador.

- **Color leído en voz alta.** Se oía «Reichskrone,:{0.721,0.321,0.894,0.8} Illustrious Headgear». El juego escribe el color de la rareza con números (`\x15COLOR:{…}`) y `character_sheet_model.FORMAT` no conocía esa forma. Ahora se retira en todas las hojas. Comprobado con los mensajes reales de la sesión.
- **Dos errores en `error.log`** (`INVENTORY_SLOT_TT`), uno por cada Intro sobre una casilla vacía de otro personaje. El motivo pedía el tooltip de la casilla en el `onclick`, donde el juego no la conoce. Ahora dice «No disponible. Mayús+V lee el motivo».

**Sin cambiar.** Escape desde Personalizar título vuelve a la campaña, no a la vista de condado. Pasa igual al abrir el título desde el condado.
