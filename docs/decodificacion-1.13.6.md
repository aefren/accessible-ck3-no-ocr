# 1.13.6 experimental. Lectura de bloques de la compañera

El jugador aclaró que entró en Cambiar personaje desde el menú de pausa y cerró CK3 con el Administrador de tareas. La vista queda para otra sesión. Las 476 pulsaciones posteriores al último bloque de la ejecución `ba72c89c` se excluyen de las mediciones de respuesta.

## Cambio

`companion/protocol.py` prepara una búsqueda conjunta de las cabeceras admitidas por el manifiesto. Cada mensaje se delimita antes de la cabecera siguiente. La lectura avanza por índices, sin copiar el resto del bloque en cada iteración. Si falta el final, se conserva el mensaje parcial dentro de los límites del protocolo. Si solo queda relleno, se guarda como máximo lo necesario para reconocer una cabecera partida.

El emisor, el intervalo de lectura, el orden de entrega, las comprobaciones de sesión, los límites y la voz siguen iguales.

## Medición local del 17 de diciembre de 2026

Comparación con `companion/protocol.py` de `10436c6`, Python 3.12 y 92 cabeceras del manifiesto instalado. Cinco repeticiones por variante con `perf_counter_ns` alrededor de `Decoder.feed`. Serie de 120 mensajes alternando dos eventos de las muestras binarias del ciclo dinástico y una fila sintética de incursión, con 8192 bytes de relleno. Medianas por llamada en milisegundos.

| Entrada | Anterior | Nueva |
|---|---:|---:|
| Un mensaje completo | 0,527 | 0,314 |
| Doce mensajes juntos | 17,047 | 4,692 |

Las salidas y los errores coincidieron también con mensajes fragmentados y 40 secuencias mixtas con entradas inválidas. Las pruebas de `tests/test_core.py` cubren cabeceras dinámicas partidas y recuperación tras varios mensajes incompletos. Estas medidas excluyen la espera del juego y la salida de voz.

Pendiente de prueba con NVDA. Comparar la decodificación y el tiempo total de las mismas filas en campaña, con el mismo estado de las sondas. Revisar que los eventos, las flechas rápidas y Mayús+V mantengan el orden y que no aparezcan errores de protocolo.
