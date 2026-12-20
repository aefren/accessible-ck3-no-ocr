# 1.13.5 experimental. Diagnóstico opcional de ventanas

17 de diciembre de 2026. CK3 1.21.2. Referencia de la prueba con NVDA en la 1.13.4, sesión `d125db40`, ejecución `c620545c`.

## Qué se observó

La traza de campaña registró 1027 envíos, sin rechazos de consola ni marcas inválidas. De ellos, 332 eran diagnósticos de ventanas y 108 eran repeticiones de esos diagnósticos. En 110 de las 435 respuestas de campaña con un único envío asociado, el mensaje se preparó durante el enfriamiento posterior a una sonda. La mediana de las 435 respuestas fue 144,22 ms y el p90 fue 579,10 ms. Hubo 18 esperas de más de un segundo, varias en el rescate masivo. La asociación con la tecla es temporal.

La sonda ocupaba el 42,8 % de los envíos. Ese porcentaje no mide la reducción de latencia que se obtendrá al desactivarla. Al quedar el emisor libre pueden salir reenvíos de seguridad que antes no encontraban un turno.

## Cambios

- En la generación normal y con `-TransportTrace` se omiten el widget de ventanas, su buzón en el emisor y los ciclos de diagnóstico de los eventos. Se conservan la detección de presencia, la toma de foco de la Corte real y la verificación del acantonamiento. La traza de rendimiento observa los 87 buzones restantes.
- `-WindowProbe` habilita AACZ1 en desarrollo y se puede combinar con `-TransportTrace`. Sigue esperando al silencio detrás de los mensajes nuevos y se envía una sola vez. Los mensajes funcionales conservan su reenvío de seguridad. Se mantienen los cinco pasos del emisor y los 8192 bytes de relleno para comparar la sonda por separado.
- El informe distingue la configuración de la sonda, sus envíos y sus repeticiones. Separa la espera de los originales sin AACZ1 y contabiliza respuestas preparadas tras una emisión real de la sonda. Un buzón ocupado por sí solo no acredita que haya retrasado la lectura.
- La fila de Corte vacía usa el nombre de la pestaña y distingue seguidores de cortesanos sin resolver `GetNoGuestsOrNot` fuera de contexto. La hoja de títulos espera a que se muestre la fila de creación o de nivel de piedad para leer esos datos. Los widgets originales del juego siguen usando sus textos nativos.
- Los lectores de listas de rasgos, alianzas, bienes y efectos tienen un reloj independiente por lector. Solo se muestra durante la carga de la lista activa y se reanuda al recuperar el foco, evitando que una lista incompleta quede sin tiempo límite.

## Comprobado técnicamente

Generación con `--transport-trace` en la sesión de prueba `297ac14c`. El HUD tiene una sola llamada a consola. En las GUI generadas no hay productor AACZ1, consultas a su buzón, observadores de diagnóstico de eventos ni llamadas a `GetNoGuestsOrNot`. Se mantiene el control de foco de los eventos de Corte real. `check_engine_api.py` sin ausencias ni discrepancias de aridad y manifiesto validado para CK3 1.21.2. También se instaló y desinstaló en un perfil temporal la combinación `-TransportTrace -WindowProbe` para verificar que admite ambos diagnósticos.

En la tanda de 317 pruebas, 30 fallaron porque la prueba de latencia que simulaba un registro en inglés dejaba ese idioma activo. Se aisló el cambio de idioma y pasaron las 13 pruebas de latencia seguidas de las 30 afectadas. También se probaron la recuperación del temporizador, Matrimonio y Epidemias. No se ejecutó la suite completa.

## Comparación pendiente

En el mismo perfil y con el juego cerrado, instalar con `dev_install.bat -TransportTrace` y arrancar con `start.bat`, en ambos casos con el mismo `-UserDir` de la [prueba anterior](transporte-1.13.4.md). Partir de la misma partida en pausa. Recorrer Pistas, ficha y Escape, y revisar la confirmación de rescate masivo con flechas y Escape sin confirmar la acción. Probar un evento modal, volver a enfocar una lista y regresar al menú para cargar de nuevo.

Se espera `window_probe=false` en el inicio, cero envíos AACZ1 y registros AACTX1 en campaña. Comparar la mediana, p90 y esperas de más de un segundo con el informe anterior, además de teclas sin respuesta, duplicados y rechazos. Revisar `error.log` tras abrir Corte, un título con titular y otro que se pueda crear. En este último, verificar la fila de ganancia y Mayús+V. Si persisten errores, contrastarlos con una apertura sin el mod antes de atribuirlos a los controles nativos.
