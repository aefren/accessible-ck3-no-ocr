# Cierre de CK3 al recorrer un desglose: 0.26.1

Aviso del jugador (31 de diciembre de 2026): «Acaba de haber un error que hizo que CK3 crasheara. Revísalo». Era la sesión `4cd28763` (0.26.0).

## Qué pasó

En la vista del condado de Dubhlinn, con el juego en pausa, el jugador desplegó el desglose de «Control» y oyó «Monthly Change +0.23», «Base Monthly Trend +0.1» y «Dubhlinn (County): +0.83». La siguiente Flecha abajo, a las 10:13:04, cerró el juego. **Lo cerró el mod.**

El volcado `crashes/ck3_20261231_101304` da un acceso inválido (C0000005) en `ck3.exe+0xcf4a92`, dentro de `ValueBreakdown.GetValue`. En la pila están las variables `aac_co_publish`, `aac_co_notice`, `aac_co_detail` y `aac_co_cat`: lo ejecutaba el productor de una fila de esa hoja. El objeto que leía es el primer elemento de una lista interior, es decir, el primer valor que hay dentro de «Dubhlinn (County): +0.83».

## Causa

Un desglose tiene dos niveles, y el mod recorría los dos con listas anidadas (`GetSubValues` y, dentro de cada fila, `ValueBreakdown.GetSubValues`). Una fila guarda la dirección de su valor, no una copia.

`CountyGroup.AccessControl` y sus semejantes no devuelven un desglose guardado: en cada llamada lo vacían, lo calculan otra vez y lo rehacen (visto en el código desensamblado de CK3 1.21.2). La lista exterior reutiliza su memoria, pero las interiores se liberan y se crean de nuevo. Basta con que la ventana del juego o el propio mod vuelvan a pedir ese valor para que una fila del segundo nivel apunte a memoria liberada. Leerla devuelve a veces un texto correcto y a veces cierra el juego.

No se sabe qué llamada liberó la lista esta vez. No hace falta para el arreglo: la ventana del juego también las hace, así que llamar menos solo lo volvería menos frecuente.

El juego muestra ese segundo nivel en un tooltip que se crea y se lee al momento; por eso, se deduce, no le ocurre.

## Qué cambia

- El mod recorre solo el primer nivel de un desglose. Afecta a la vista de condado, la construcción, Mi reino (Dominio, ingresos e impuestos), el domicilio, la diarquía, el contrato de vasallaje, las incursiones, los asedios y la cacería.
- `NestedRows` rechaza al generar una lista cuyos hijos salgan de otro `ValueBreakdown`.

## Qué se pierde

Las filas que estaban dentro de otra. En el ejemplo, se oye «Dubhlinn (County): +0.83», pero no de qué se compone. El total y todas las filas del primer nivel siguen igual.

El juego pone el mismo nombre a filas distintas. En «Control» hay dos «Dubhlinn (County)»: +0.83 es lo que se suma cada mes y -75% lo que se descuenta del total: (0.1 + 0.83) × 0.25 = 0.23. En pantalla también se ven iguales (`value_breakdown.gui` escribe el mismo `GetName`): el desglose es el tooltip de «Control» y lo que lleva dentro cada fila, otro tooltip que sale al pasar el ratón por su valor, subrayado. La ventana solo muestra el número, así que leer el primer nivel ya da más que lo que se ve sin ratón.

Además, salvo en Dominio, el segundo nivel estaba mal leído: solo salía la primera fila de cada grupo, porque se contaban los hijos del hijo y no sus hermanos. Quien lo oyera podía creer que estaba completo.

Recuperarlo es un trabajo aparte. Habría que copiar los textos al crearse cada fila, sin volver a leer el objeto, y probarlo antes con una sonda en el juego.

## Riesgo que queda

El primer nivel es estable mientras no cambie el número de filas del desglose con él desplegado: si crece, la lista exterior puede cambiar de sitio; si mengua, la última fila puede apuntar a un valor ya vaciado. No se ha visto ocurrir. Podría pasar con el tiempo en marcha.

Al cambiar de condado, el desglose sigue desplegado, pero el cursor vuelve al primer dato de la hoja (`Sheet.window_widgets`, cambio de identidad), así que en ese momento no se lee ninguna de sus filas. Es una deducción del código, sin probar.

Se revisaron las demás listas del mismo tipo (bienes de una posesión, tramos de impuestos, interés de los herederos, aptitud del médico) y se quedan: son listas guardadas por el juego o primer nivel. De `GetTaxSlotItems` no se desensambló la función; se dedujo por su uso.

## Comprobación

- Los simuladores de las pruebas no reproducen memoria liberada: que pasen no demuestra el arreglo. Lo que se comprueba es que la lectura peligrosa ya no existe: `test_expression_budget.test_no_list_hangs_from_a_value_breakdown_row` recorre toda la interfaz generada y exige que `ValueBreakdown.GetSubValues` aparezca solo donde lo pone el juego.
- **En partida**, sesión `09bd106b`, a las 10:42 del mismo día: en el mismo condado, el jugador desplegó «Control», pasó varias veces por «Dubhlinn (County): +0.83» y llegó a «Prosperity». Se oyó además la fila siguiente, «Dubhlinn (County): -75%». A las 10:47 lo repitió con el tiempo en marcha, del 1 de junio al 1 de julio. Sin cierre ni errores del mod.
- **My Realm**, sesión `79f0457d` (0.26.2, 2 de enero de 2027): «Control», «Prosperity» y «Popular Opinion» desplegados y recorridos en Dubhlinn y en Leinster, en pausa, sin cierre ni errores. Las filas de la opinión suman el valor al que tiende, no el actual.
- Falta lo demás: docs/pruebas-pendientes.md.
