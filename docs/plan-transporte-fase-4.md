# Fase 4. Transporte de campaña

Plan del 17 de diciembre de 2026 sobre 1.13.3 experimental. El punto de partida es la sesión `f9aa6196` y el [informe de la compañera](rendimiento-companera-1.13.3.md). El menú usa otro emisor y se mide por separado.

La [medición de la fase 4.1](transporte-1.13.4.md) se probó en la partida `d125db40`. La [versión 1.13.5](transporte-1.13.5.md) separa la sonda de ventanas de la traza. Falta comparar en partida con la sonda desactivada.

En campaña, las 317 respuestas asociadas a una tecla y un bloque tuvieron una mediana de 134,86 ms y un p90 de 484,58 ms. Desde la lectura hasta Tolk, el p90 fue 2,37 ms. En cuatro esperas superiores a un segundo no hubo otro bloque decodificado entre tecla y respuesta. Esto no permite distinguir por sí solo entre procesamiento de la GUI, espera del emisor y escritura en disco.

## Orden de trabajo

1. **Medir el recorrido del mensaje.** Cruzar primero las pulsaciones y los bloques de la compañera con fragmentos de `debug.log`. Identificar protocolo, generación, revisión, repeticiones y rechazos. Cuando haga falta, añadir en desarrollo marcas de preparación y envío, turno del reloj, buzón elegido y pendientes. Usar el mismo envío, sin comandos adicionales. Los pasos del reloj de la GUI no equivalen a milisegundos reales bajo carga. Distinguir mensajes nuevos, reenvíos y actualizaciones automáticas. Separar las teclas sin respuesta esperada de las posibles pérdidas.
2. **Localizar las esperas largas y revisar Escape.** Repetir Escape desde la ficha hacia Pistas, Arriba en Matrimonio y Arriba y Mayús+V en Incursión. Comprobar cuándo cambia el foco, cuándo está listo el contenido y si aparece un aviso transitorio de ventana sin lectura. Medir por separado el primer anuncio y la recuperación del foco correcto. Si la espera precede al buzón, investigar el productor concreto y reservar la auditoría general de la GUI para la fase 5.
3. **Evitar que mensajes secundarios retrasen la navegación.** Solo donde haya competencia observada, revisar el orden de `OUTBOXES` y el reenvío tras el periodo de silencio. Probar primero las prioridades y después el reenvío, por separado. Conservar cambios de contexto, eventos, confirmaciones y avisos pendientes. Evitar que una ráfaga deje sin salir un mensaje importante. La sonda de ventanas ya espera al silencio.
4. **Afinar el reloj del emisor.** Medir la separación real y el tiempo que queda esperando un mensaje listo. Probar una resolución más fina manteniendo al menos 200 ms entre comandos, incluso si el primer paso ocurre justo después de emitir. Verificar los cambios de partida en el mismo proceso. Cualquier ensayo por debajo del mínimo actual requiere evidencia de que el límite es el problema y una prueba aislada de rechazos.
5. **Evaluar el relleno al final.** Comparar 8192 y 4096 bytes sin cambiar el reloj. Probar un mensaje corto seguido de silencio, mensajes largos y ráfagas. Comprobar que el primero se lee completo sin depender del reenvío o la tecla siguiente. Conservar 8192 si la alternativa demora o pierde lecturas.

## Validación de cada cambio

Usar la misma partida, pausa y recorrido. Alternar referencia y variante, cambiar una sola variable y repetir las series. Incluir flechas aisladas y rápidas, Mayús+V, Escape, apertura y cierre repetidos, evento modal, avisos simultáneos, pérdida de foco y vuelta a la campaña. Registrar tamaño de muestra, mediana, p90, esperas superiores a un segundo, mensajes esperados ausentes, duplicados audibles y rechazos `console.cpp:1245`. Revisar también `protocol_error` y `audit_overflow`.

Mantener solo mejoras reproducibles en la etapa afectada sin empeorar la respuesta global ni perder información, desordenar el foco o introducir rechazos. Ante una regresión, retirar la variante y repetir la referencia. Comprobar las pruebas del emisor en `tests/test_events.py`, las de latencia y el recorrido real con lector antes de dar por confirmada la fase.
