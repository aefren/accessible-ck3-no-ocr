# Rendimiento de la compañera en 1.13.3 experimental

17 de diciembre de 2026. Base `10436c6`, CK3 1.21.2. Implementado y comprobado técnicamente. Pendiente de confirmar en partida con NVDA.

## Medición

Ejecutar desde el repositorio con la ruta de la sesión como argumento.

```powershell
python tools/latency_report.py <reader.jsonl> --rows
```

La hora de lectura identifica el bloque que originó la petición de voz. La cola conserva ese dato aunque descarte anuncios intermedios. El informe distingue preparación, decodificación, procesamiento hasta encolar, espera en cola y llamada a Tolk. La primera etapa incluye el sondeo del archivo. El final es el retorno de la DLL. El inicio audible depende también del lector.

Se toma la primera salida aceptada entre una pulsación sin repetición y la siguiente, con un límite de tres segundos. Esta relación sigue siendo aproximada porque el juego puede enviar avisos simultáneos. Se excluyen las peticiones que ya estaban en cola o proceden de una lectura anterior a la tecla. Los anuncios locales carecen de bloque asociado. Para registros antiguos se estima el origen mediante el último bloque previo y la decodificación incluye preparación.

Referencia previa en la sesión `0ad8b051` con NVDA, 662 pulsaciones. En las 552 muestras con bloque estimado, de lectura a Tolk hubo una mediana de 1,80 ms, p90 de 2,32 ms y máximo de 5,07 ms. De pulsación a Tolk hubo 554 muestras, mediana de 156,87 ms y p90 de 494,05 ms.

## Lectura y diagnóstico

El teclado despierta la espera. Durante medio segundo tras cada bajada de tecla con el juego en primer plano se espera hasta 5 ms por ciclo. En reposo se esperan 25 ms. El temporizador de alta resolución de Windows es local. Si no se puede crear, se conserva una espera interrumpible ordinaria, que en este equipo tardó unos 15,6 ms al pedir 5 ms.

Se conserva abierto el registro con permiso de lectura, escritura y borrado compartidos. El lector detecta cambios de identidad y reducciones de tamaño y procesa bloques de hasta 1 MiB sin esperar entre bloques llenos. Un truncamiento seguido de reescritura hasta el tamaño anterior entre dos consultas puede pasar inadvertido si se conserva la identidad del archivo.

El diagnóstico se escribe en otro hilo en lotes de hasta 128 registros o 50 ms. Al salir se vacía la cola. Si se acumulan 4096 entradas, se descartan diagnósticos nuevos y se registra la cuenta en `audit_overflow` al cerrar. Un cierre forzado puede perder los últimos registros.

## Verificación

En una prueba aislada con archivo temporal y 60 escrituras de 8192 bytes por modo, la mediana desde el comienzo de escritura hasta la detección fue 21,82 ms con el bucle previo, 16,97 ms en reposo y 3,42 ms en modo activo. El p90 fue 28,98, 23,70 y 5,18 ms respectivamente. Estas cifras dependen del planificador de Windows y no predicen la ganancia total en una partida.

```powershell
python -m unittest tests.test_latency_report tests.test_keyboard_trace tests.test_speech tests.test_notifications
python -m unittest tests.test_front_menus tests.test_interaction_menu_outliner tests.test_neighbors_sheet tests.test_station_probe tests.test_notifications tests.test_translation
```

Para la prueba en vivo, empezar en el menú principal, navegar con Arriba y Abajo despacio y en ráfagas, cargar una partida y repetir en Pistas y F1. Comprobar Mayús+V, Escape, perder y recuperar el foco con Alt+Tab y cerrar el juego. El lector debe seguir el último control, respetar los avisos en cola y callar en segundo plano. Comparar el informe por recorrido y comprobar que no aparecen rechazos, desbordamientos ni errores de protocolo. El emisor del juego no cambia en esta versión.
