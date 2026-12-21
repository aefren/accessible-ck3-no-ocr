# Migración de Tolk a Prism

20 de diciembre de 2026. Implementado en 1.13.7 experimental para CK3 1.21.2 en Windows x64. La compañera solo usa Prism 0.18.4. La [PR 3 de mojsior](https://github.com/aefren/accessible-ck3-no-ocr/pull/3) documenta el caso de un jugador que usaba ZDSR y no recibía los anuncios con Tolk. El autor también señala que una línea braille ausente puede provocar un error aunque ZDSR ya haya hablado. Esta migración cubre la salida al lector. La parte del tutorial se integró después en [1.13.8](tutorial-1.13.8.md).

## Prueba local

Se descargó el [paquete oficial](https://github.com/ethindp/prism/releases/tag/v0.18.4) y se comprobó su SHA-256 antes de extraerlo. El [registro de procedencia](../third_party/prism/README.md) incluye el hash de `mod/prism.dll`. El ZIP completo queda en `out/prism-windows-x64-0.18.4.zip`, ignorado por Git.

Python 3.12.0 cargó la DLL por ruta absoluta con `ctypes.CDLL`. `prism_version_string()` devolvió 0.18.4. Con `dumpbin /dependents` solo aparecieron dependencias directas de Windows. Prism incorpora la interfaz RPC de NVDA según su [NOTICE](../LICENSES/prism/NOTICE). La prueba prescindió de Tolk y del cliente externo de NVDA.

En cada ciclo se llamó a `prism_init(NULL)`, se enumeró el registro y se creó exclusivamente `PRISM_BACKEND_NVDA` con `prism_registry_create`. Tras `prism_backend_initialize` y `prism_backend_get_features` se liberó la instancia con `prism_backend_free` y el contexto con `prism_shutdown`.

- En el entorno aislado, los tres intentos devolvieron 16, `PRISM_ERROR_BACKEND_NOT_AVAILABLE`, aunque existía el proceso de NVDA. Enumerar el lector no prueba que se pueda usar.
- En la sesión de Windows fuera del aislamiento, los tres devolvieron 0, `PRISM_OK`, y la máscara `0x1000000000000f5`. Incluye disponibilidad, voz, braille, salida combinada y parada.

Después se envió una frase en cola con la clase Speech en la sesión de Windows. NVDA devolvió 0 para voz y braille. Eso confirma la aceptación de la llamada. La audición y la presentación en línea braille requieren confirmación del jugador.

## Funcionamiento

[Speech](../companion/speech.py) conserva el hilo, la cola y el historial independiente. Usa la [API C](../third_party/prism/0.18.4/prism.h) mediante ctypes. Al iniciar, recorre el registro de Prism y elige el primer lector que indique disponibilidad, voz y parada, y que se inicialice correctamente. Se consideran NVDA, BoyPCReader, PCTalker, ZDSR, JAWS, SenseReader, SystemAccess, WindowEyes y ZoomText. No se activa SAPI, OneCore, UIA ni el portapapeles. Si falta el lector, la siguiente petición de voz vuelve a comprobarlo una vez transcurrido un segundo. Un anuncio rechazado no se reenvía.

ZDSR debe estar instalado y en ejecución. Su [adaptador de Prism](https://github.com/ethindp/prism/blob/v0.18.4/source/backends/zdsr.cpp) busca ZDSRMain.exe y ZDSRDaemon.exe y utiliza la biblioteca ZDSRAPI_x64.dll del lector. El mod no redistribuye esa biblioteca.

Cada mensaje se codifica en UTF-8. La navegación interrumpe y los avisos se encolan. El silencio llama a prism_backend_stop. La voz y el braille se envían por separado. En reader.jsonl, prism_output incluye el lector, code para la voz, braille_code para el braille (null si se omitió), accepted y los tiempos prism_start y prism_end. El éxito de la voz es code igual a cero. El informe de latencia y la sonda de personaje admiten también registros antiguos.

El [instalador](../tools/dev-common.ps1) reconoce los inventarios históricos. Comprueba los hashes y retira Tolk.dll y nvdaControllerClient64.dll en la misma transacción que instala prism.dll. El [paquete](../tools/build_release.py) comprueba las funciones de Prism con el Python distribuido e incluye [los avisos y licencias](../LICENSES/prism/NOTICE).

## Verificación de la entrega

- 117 pruebas correctas en test_speech, test_notifications, test_character_callback_probe, test_latency_report, test_front_menus, test_station_probe, test_neighbors_sheet y test_interaction_menu_outliner. ZDSR sin línea braille y el cambio a JAWS se simularon. No se ejecutó la suite completa de Python.
- Las 46 pruebas de tests/test-dev-install.ps1 pasaron en perfiles desechables. Incluyen la retirada de las DLL previas, la protección de una copia ajena de Prism y la desinstalación.
- Paquete local generado con `python -B tools/build_release.py --output out/prism-package --no-zip`. Su Python 3.12 cargó Prism. En app/mod solo está prism.dll.
- Instalación de desarrollo actualizada en el perfil del jugador, sesión 2374f856. Los hashes de speech.py y prism.dll coinciden con el repositorio. La copia instalada detectó NVDA y cerró su hilo.

## Lectura confirmada con NVDA

El jugador confirmó la lectura en partida en la ejecución c797745e del 20 de diciembre de 2026. NVDA aceptó los 126 anuncios, incluidos dos en cola, y las seis órdenes de silencio. La mediana de la llamada a Prism fue de 0,43 ms. La compañera no registró errores de voz ni de protocolo. El retorno de braille fue correcto, aunque falta comprobar el texto en una línea física.

## Pruebas adicionales pendientes

Con el lector abierto, ejecutar start.bat, recorrer el menú con flechas, abrir un diálogo, volver y repetir con historial. En partida, interrumpir una descripción larga con otra fila, recibir avisos en cola y comprobar nombres con tildes. Probar pérdida de foco, reinicio del lector y cierre de la compañera. Con ZDSR sin línea braille, cada aviso debe oírse una sola vez incluso si braille_code indica un error. Con línea braille, comprobar también el texto mostrado. Repetir con NVDA y JAWS.
