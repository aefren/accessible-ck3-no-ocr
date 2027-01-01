# Cifras con un decimal y cabecera de los mercados: 0.27.1

2 de enero de 2027. El jugador envió una captura de My Realm, pestaña Domain, hecha con la partida en pausa y la misma lectura en el registro (sesión `79f0457d`, 2 de diciembre de 1082). Al compararlas salieron dos diferencias. Pidió corregirlas: «Aplica las correcciones».

## Décimas

| Dato | Pantalla | Mod, antes |
|---|---|---|
| Oro de Loch Garman | 0.6 | 0.7 |
| Ingresos de vasallos | 3.3 | 3.4 |

El juego corta los decimales que no muestra; `gui_expr.decimal` los redondeaba. En 0.7.13 ya se había visto lo mismo con las cifras enteras de la batalla (`gui_expr.truncated`). El motor no documenta el formato: la conclusión sale de esas dos cifras (`|1V` y `ValueBreakdown.GetValue`) y de las de la batalla (`|0`). Los formatos con `%` no están comprobados: en 0.7.13, `|%0+=` coincidió con el redondeo. El de la incursión (`|%1V`) se cambió por analogía.

Nueva `gui_expr.truncated_decimal`, que pasa por milésimas y corta hacia cero. La usan las cifras que el juego muestra con un decimal (`|1`, `|=1`, `|%1`) o con `ValueBreakdown.GetValue`:

- My Realm: oro y trueque de cada posesión, ingresos con sus orígenes, pago al señor, cambio mensual de la opinión y pagos de cada súbdito.
- Ejército (F3): mantenimiento, máximo y coste de las levas. Tipo de hombres de armas: asedio.
- Asedio e incursión: progreso diario y del asalto. Cacería: probabilidad de éxito. Condado: fertilidad.

`gui_expr.balance` (signo y un decimal: resumen de Alt+Z, barra lateral y otras) corta igual y ya no depende de cómo redondee `FixedPointToInt`.

El total de ingresos es la suma real cortada una vez, no la suma de las partes cortadas: puede diferir una décima de sumar lo que se oye.

### Sin tocar

- **Comercio** (`|1^`): cantidades de bienes y necesidades. No se sabe qué hace `^`, así que siguen con `decimal`.
- **Cifras con otro número de decimales en pantalla**: beneficios de rutas e ingresos de peaje (dos), precio de compra (tres), mantenimiento de la ventana de levas (dos). El impuesto de la posesión en la vista de condado se lee con dos y la pantalla pone uno.
- **Enteros** (`whole`, `|0`): redondean, y el juego probablemente corta. Solo está comprobado en la batalla.

## Cabecera de cada mercado

`button_trade_market_group_header` (`shared/trade_needs.gui`) dibuja, junto al nombre, el icono de tus peajes, solo si el mercado es tuyo, y «Unmet Needs:» con un icono por bien o categoría. My Realm no leía ninguno de los dos. Ahora la fila del mercado los dice en ese orden:

> Market The Meathian Market. Toll: … Unmet needs: …, …. Market counties: 1, expanded. Enter: collapse.

- Se dicen los nombres, no solo cuántos son. La ventana dibuja cinco y un «+» cuyo tooltip los lista todos; el mod los dice todos.
- Sin necesidades no se dice nada, como en la ventana.
- Los nombres se acumulan con `list_text` para el mercado enfocado (prefijo `aac_mr_mn`), con un lector para los bienes y otro para las categorías: pedir el bien de una categoría da error. La fila espera a que termine.
- El patrón de marca y lector que ya usaba Comercio pasa a `list_text.focused_reader`, compartido.
- Lo que falta de cada bien sigue en Comercio (F5) y en la vista de condado.

## Comprobación

Pruebas nuevas en `test_realm_sheet`: el corte con positivos, negativos y valores exactos, y la cabecera con bienes y categorías mezclados, mercado ajeno, plegado y vuelta al mismo mercado. Se cambiaron dos cifras esperadas que fijaban el redondeo (1,25 y 4,25).

**En partida**, sesión `9f770fe2`, 2 de diciembre de 1082, con una captura del mismo momento: todas las cifras de la pestaña Domain coinciden con la pantalla, incluidas las dos que fallaban (0.6 y 3.3). Meath dice «Unmet needs: Alum, Dyes» (dos iconos) y Leinster, «Iron, Horses, Stone» (tres); los dos, «Toll: Medium». Los bienes se vuelven a oír al regresar a cada mercado, al plegarlo y al desplegarlo. Sin errores del mod.

Falta comparar con la pantalla las cifras de las demás ventanas: docs/pruebas-pendientes.md.
