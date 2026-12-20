# 1.13.4 experimental. Medición del transporte de campaña

17 de diciembre de 2026. Fase 4.1 del [plan de transporte](plan-transporte-fase-4.md). CK3 1.21.2, base de Git `10436c6` con los cambios locales de 1.13.3. La traza es optativa en desarrollo y queda fuera de la generación normal y de las releases.

## Activación y prueba

Con CK3 cerrado, desde la raíz del proyecto y en el perfil habitual del jugador, usar PowerShell.

```powershell
$perfil = Join-Path $HOME 'OneDrive\Documentos\Paradox Interactive\Crusader Kings III'
.\dev_install.bat -TransportTrace -UserDir $perfil
.\start.bat -UserDir $perfil
```

Tras Continuar, con la partida en pausa, alternar flechas aisladas y rápidas en Pistas. Abrir una ficha y volver con Escape. Probar Arriba en Matrimonio y Arriba y Mayús+V en Incursión cuando estén disponibles. Dejar silencios entre series para observar reenvíos. Comprobar el foco después de un modal y de Alt+Tab. Se espera la misma lectura que antes, sin pronunciar la traza ni repetir anuncios.

Consultar los datos antes del siguiente arranque. Para desactivar la traza, reinstalar sin `-TransportTrace` con el juego cerrado.

```powershell
python tools/latency_report.py "$perfil\aac-dev-logs\current\reader.jsonl" --transport --rows --debug-log "$perfil\logs\debug.log"
```

## Interpretación

- Cada productor marca la construcción del mensaje después de `|AAC_END|`. El emisor añade la marca de salida, el buzón elegido y la lista de ocupados antes de vaciar el seleccionado. La lista incluye al ganador y puede incluir una sonda que aún no tenga permiso para salir. Solo hay una llamada a consola. Se conserva `AACLANG`, el relleno, las prioridades y el enfriamiento.
- `transport` en `reader.jsonl` contiene protocolo, generación y revisión cuando las hay, pasos de preparación y envío, edad del emisor en ambos momentos y buzones. `retry` conserva la fecha de preparación original. El resumen separa los reenvíos. La edad se satura en 10 pasos y el emisor queda listo a los 5. La diferencia de pasos se calcula módulo 128 y puede dar una vuelta completa. El reloj se reinicia al reaparecer el transporte.
- La tecla anterior solo da contexto. Un aviso, un cambio automático de foco y una respuesta pueden coincidir. Los bloques con varios mensajes comparten el recuento de voz. Una tecla sin voz, una sonda o un reenvío descartado no prueban una pérdida. Los rechazos de consola se cuentan aparte porque el motor no identifica el mensaje rechazado.
- El bloque se identifica por la lectura que completó `AAC_END`, aunque el resto de la marca llegue después. `log_chunk` registra el intervalo anterior a la consulta, el tiempo de consulta y lectura y el desplazamiento final en bytes. El informe opcional de `debug.log` contrasta las cantidades por protocolo para la misma sesión.
- Los pasos del reloj de GUI no son milisegundos. Esta traza mide el tramo entre construcción y envío en pasos y el coste de lectura en tiempo real. No permite separar con exactitud el tiempo de preparación anterior al buzón, el volcado del motor y la espera hasta el sondeo. Tampoco ve mensajes sobrescritos antes de emitirse. Comparar con una serie sin traza para evaluar el coste de observar los buzones.

## Comprobación técnica

Generación de prueba `4ea09173` con `python tools/build_mod.py --transport-trace --output out/trace-1.13.4-test`. Comprobados los 88 buzones, 103 archivos con marcas y un solo emisor en el HUD. `check_engine_api.py` sin funciones ausentes ni diferencias de aridad. Manifiesto validado e instalación y desinstalación verificadas en un perfil temporal. No se ha instalado en el perfil del jugador ni se ha iniciado una partida con esta versión.

Pruebas de la traza, fragmentación, reenvío, conservación del idioma y la voz, generación y versiones.

```powershell
$env:PYTHONPATH = 'tests;tools;companion'
python -m unittest test_latency_report test_events.CampaignTransportTests test_gui_diagnostics test_speech test_keyboard_trace
python -m unittest tests.test_front_menus tests.test_interaction_menu_outliner tests.test_neighbors_sheet tests.test_station_probe tests.test_translation tests.test_expression_budget
```
