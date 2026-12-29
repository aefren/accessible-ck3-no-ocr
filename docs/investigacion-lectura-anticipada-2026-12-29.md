# Leer sin esperar a CK3: copia de la vista en la compañera

29 de diciembre de 2026, sobre 0.18.2 y CK3 1.21.2. Estado: **investigado, sin código**. Nada de lo propuesto se ha probado en el juego.

Pedido del jugador: que la navegación siga respondiendo aunque CK3 se congele uno o dos segundos. La compañera recibe de una vez lo que hay en la vista, lee de esa copia al pulsar una tecla y la actualiza en silencio.

## Conclusión

Parece viable sin DLL y sin enviar teclas al juego; lo decide la prueba de coste en la GUI. La compañera no se bloquea: tarda unos 2 ms. Se calla porque hoy CK3 redacta cada elemento después de la pulsación, y sin mensaje no tiene nada que decir.

Diseño recomendado: **lectura anticipada con confirmación**.

1. CK3 envía la vista por bloques, no solo el elemento enfocado.
2. La tecla sigue llegando a CK3. A la vez, la compañera mueve su propio cursor sobre la copia y habla al instante.
3. Cuando llega el mensaje del juego, confirma la posición en silencio. Solo habla si el juego acabó en otro elemento.
4. Si cambia un valor, se actualiza la copia sin decirlo. La siguiente consulta da el dato nuevo.

También acortaría la espera normal de cada flecha, no solo los congelamientos.

## Qué dicen los registros

Cuatro sesiones del 28 y 29 de diciembre. Flechas y Av/Re Pág dentro de una hoja que tuvieron respuesta de esa hoja en menos de 8 s: 1930 pulsaciones. Se excluyen las teclas sin respuesta.

- Mediana 0,22 s, p90 0,65 s, máximo 6,9 s.
- Más de 0,5 s: 395 (20,5 %). Más de 1 s: 32 (1,7 %). Más de 2 s: 11.
- En pausa, 23 de 1732 pasan de 1 s (1,3 %). Con el tiempo corriendo, 4 de 78 (5,1 %; muestra pequeña). En las otras 120 pulsaciones, con 5 de esas esperas, no consta si había pausa.
- F1: mediana 0,30 s. Vista de condado: 0,14 s.

La mayoría de las esperas largas ocurrieron **en pausa**: el autoguardado y el avance del tiempo no bastan para explicarlas. Los registros no distinguen un motor parado de una hoja que tarda en calcular su texto.

**Las flechas acumuladas no parecen perderse.** En las listas simples, 225 de 237 respuestas coinciden con la posición calculada contando pulsaciones. Ocho de las otras doce se compensan por parejas (dos teclas, el juego confirma la primera y luego la segunda). Cuatro quedan sin aclarar; una es el paso entre las dos listas de Rasgos.

**Alt+Z solo actúa desde Campaña.** Varias pulsaciones sin respuesta en estos registros se hicieron con F2 o F3 abiertas. No eran congelamientos. Con la copia, la compañera podría responder a Alt+Z también desde una hoja, si el jugador lo quiere.

## Qué hay que construir

### En el juego

- **Mensaje de vista propio**, con su contador. Si usara `aac_revision`, los mensajes normales se rechazarían por obsoletos.
- **Clave del elemento en cada mensaje.** `Sheet.wire()` envía categoría, tipo e índice, pero no `<prefijo>cursor`. Todos los datos fijos de una categoría llegan como `scalar|-1|0`, y sin la clave no se puede confirmar la posición. `parse_sheet` exige nueve campos: cambiar los dos lados o añadirla tras `|AAC_END|`, como `AACLANG`.
- **Llenado por categorías**, la actual primero y las demás en los silencios. Las filas de una lista solo existen con su categoría activa; `list_text.py` ya sabe acumular una lista en una variable.
- **Envío solo si algo cambió**, con prioridad inferior a la navegación (`QUIET_OUTBOXES`).

El tamaño acompaña. Un dato de F1 ocupa 93 bytes de media y cada mensaje lleva 8192 de relleno que podrían ser datos útiles. Lo demostrado hoy es un comando de unos 10 KB; más grande hay que probarlo.

### En la compañera

- Modelo de la vista: categorías, elementos en orden y cursor. Reproduce Arriba, Abajo, Av/Re Pág, Inicio, Fin y Alt+V.
- Conciliación con el juego: una posición intermedia del camino previsto es una confirmación, no una corrección.
- Aviso cuando se pida algo que no está en la copia y el juego no conteste.

## Intro mientras el juego no ha confirmado

Es el riesgo principal. El 28 de diciembre, en Matrimonio, hubo dos Ctrl+Intro antes de oír «Sending: Arrange Marriage», que llegó 1,8 s después del primero. Con lectura instantánea será más fácil adelantarse al juego, y esas teclas se ejecutan después, quizá sobre otra ventana.

Propuesta: mientras el juego no confirme el elemento leído, **descartar** Intro, Ctrl+Intro y Mayús+Intro con un aviso corto. No se envían después: el jugador vuelve a pulsar. El bloqueo caduca, para que una confirmación perdida no deje Intro sin función. La compañera ya absorbe teclas en los eventos (`EventKeyGuard`).

## Límites

- **Abrir una ventana, desplegar, filtrar, ordenar o confirmar** sigue dependiendo de CK3. La copia tampoco sirve en el primer instante tras abrir la vista.
- **Mayús+V** queda fuera al principio. Son textos largos y evaluarlos en segundo plano puede llenar `error.log`: una sesión acumuló 36 272 errores de un solo texto de ayuda de actividades.
- **Listas muy largas** (buscador, Cortesanos): solo un tramo alrededor del cursor.
- Un cuelgue de varios segundos puede hacer que Windows sustituya la ventana por otra que «no responde». El gancho deja entonces de reconocer CK3; habría que tratar ese caso.

## Riesgos que decide la prueba

1. **Coste en la GUI.** Calcular la vista entera puede causar más congelamientos. Con unos 49 KB de expresiones en cada pulso, F1 llegó a responder con 1 o 2 s de retraso. Solo «Personas clave» tiene 33 KB. Hay que medirlo antes de extenderlo.
2. **Objetos nulos.** Leer un dato no disponible puede cerrar CK3. Mantener las condiciones `available` y `lazy`.
3. **NVDA puede cortar una voz demasiado inmediata**, porque silencia al recibir la tecla. No está comprobado. Ya se habla 1 ms después de la tecla en «Continuing game» y NVDA aceptó el texto, pero el registro no demuestra que se oyera. Si ocurre, probar un retardo de unos milisegundos.
4. **Más escritura.** `console_history.txt` mide 1,1 GB, está en OneDrive y crece con cada comando. Conviene probar si influye en las esperas, apartándolo con el juego cerrado.

## Mejora independiente

F1 no usa `Sheet(linked=True)`, que la vista de condado sí tiene. Su Abajo evalúa 66 615 caracteres por pulsación; el equivalente enlazado serían unos 21 900. Es un cambio pequeño que puede acortar la espera de F1, aunque la diferencia entre las dos hojas puede tener otras causas.

## Orden propuesto

Los pasos 1 y 2 están hechos en [0.18.3](lectura-anticipada-sonda-0.18.3.md), a falta de medir en partida.

1. **F1 enlazada** (`linked=True`), antes del piloto para no atribuirle a la copia esa ganancia.
2. **Sonda.** Tamaño máximo del comando, coste de calcular una categoría y detección del bloqueo desde la compañera (`SendMessageTimeout` con `WM_NULL`, sin enviar teclas).
3. **Piloto: Alt+Z y datos fijos de F1**, con la protección de Intro. Alt+Z son 14 valores fijos, el caso más sencillo.
4. **Listas simples de F1** (rasgos, títulos, familia).
5. **Resto de hojas** desde `sheet_engine.py`. El registro tiene 92, con 1279 datos fijos, 203 listas simples y 254 anidadas. Las anidadas, al final.

Seguir solo si el piloto reduce la espera sin aumentar los congelamientos ni los errores.
