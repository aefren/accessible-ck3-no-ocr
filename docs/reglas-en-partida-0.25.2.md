# Reglas con la partida empezada: 0.25.2

Revisión de la sesión `3c576bff` (0.25.1, 31 de diciembre de 2026). El jugador arrancó con «Continue», abrió «Switch Character» y pulsó Alt+R. La primera regla decía: «Rule inventory not available. The rule empire_faith_gate changed: unknown setting empire_faith_gate_off». Ninguna de las 86 se podía leer.

## Causa

El inventario llegó completo. Lo que faltaba era la tabla de claves y ajustes admitidos (`aac_rules_key_…`, `aac_rules_setting_…`): solo la rellenaba el `_show` de Nueva partida (`frontend_bookmarks`). Al continuar o cargar una partida esa ventana no se abre, así que el primer ajuste comparado era «desconocido» y anulaba la lista. No tiene que ver con esa regla en particular. Las pruebas no lo veían porque rellenaban la tabla a mano.

## Corregido

1. **La tabla la rellena la propia ventana de Reglas** al preparar su lista (`rules_inventory.tables`), se abra desde donde se abra. Nueva partida ya no la escribe.
2. **Solo lectura, como en el juego.** Con la partida empezada CK3 quita las flechas, «Apply», «Reset» y los preajustes, y deja «Close». El resumen lo dice, «Apply» desaparece del recorrido y las reglas no dicen «Unavailable» una a una (`rules_inventory.EDITABLE`).
3. **Escape cierra desde cualquier regla** con la partida empezada. Antes solo respondía con el foco en «Close». En Nueva partida no cambia: allí Escape compite con «Apply».
4. **El resumen se leía dos veces** al abrir: terminar el inventario borraba su firma. Por el código, también en Nueva partida; en este registro solo se vio con la partida empezada.
5. Los cambios hechos en una Nueva partida anterior ya no se comparan con las reglas de la partida cargada, y cada apertura de «Switch Character» empieza por el resumen.

## Confirmado de 0.25.1 en la misma sesión

- Fin e Inicio dentro de la vista.
- Volver de las regiones tras elegir con Alt+V: una sola lectura, «Switch Character. Lord Kiyohara Takesada…».
- «Landless Rulers»: 344 gobernantes, se leen 300; Intro elige y Ctrl+Intro sigue la partida con él.
- Cargar otra partida desde el menú de pausa: «Loading game» y «Campaign», sin «Switch Character» de por medio.
- Sin `console.cpp:1245` ni cierres.

## Confirmado en la sesión `8e5c2f2e` (0.25.2)

Partida continuada, 1 de octubre de 1080. El jugador dio la versión por buena.

- Alt+R: un solo resumen, «The rules cannot be changed once the campaign has started», y 86 reglas leídas con su valor (`AACI1` con 86 filas y `end`; `identity_validation` con `valid: true`). Abajo, Re Pág, Av Pág y Fin funcionan; tras la última, «Close», sin «Apply».
- Fin e Inicio dentro de las regiones.
- Mayús+V en «Open For Multiplayer» dice «No text». El texto se arma con dos partes, el motivo por el que no se puede abrir y el aviso de que se perderán los logros. En esa partida las dos están vacías: el botón está disponible y no hay logros. Sin errores en `error.log`.
- Sin `console.cpp:1245`, errores de protocolo ni cierres.

## Sin probar

- **Nueva partida**: abrir las reglas allí, cambiar una y aplicarla. La tabla de ajustes que antes escribía esa pantalla la escribe ahora la ventana de Reglas. También «Choose another character».
- Escape sobre una regla con la partida empezada (se cerraron con Intro en «Close»), «Observe» y Ctrl+Intro con alguien elegido en las regiones.
