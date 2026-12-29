# 0.18.4: las ventanas cerradas dejan de trabajar y el historial de consola se vacía

29 de diciembre de 2026. Arregla los dos frenos que destapó [la sonda de 0.18.3](lectura-anticipada-sonda-0.18.3.md). Autorizado por el jugador.

**Primer resultado en partida** (sesión `8ea458bb`, run `aab836a4`): en los primeros 68 segundos de campaña, CK3 no tuvo ningún bloqueo de 0,1 s o más. En los mismos 68 segundos de la sesión `c76aaca9` hubo 205. Los ciclos eran la causa.

**Sin concluir**: las esperas de 0,3 a 3,1 s. En la sesión anterior empezaron más tarde de ese tramo.

## Ciclos de foco

`Sheet.hud_widgets` pone en el HUD un ciclo por hoja que toma y devuelve el foco. Los 87 de las hojas de campaña latían a la vez cada 0,16 s con las ventanas cerradas: 10,5 MB de expresiones por pulso.

Ahora el `visible` de cada uno es `Sheet.awake()`. Solo late si se cumple algo de esto:

- Su ventana está abierta (`raw`).
- Tiene el foco.
- Le queda estado por limpiar: `open_now`, `closing` o `char`.

Detalles:

- `_show` reanuda el ciclo al abrir la ventana, como en los productores y en el emisor. El primer pulso llega antes que hasta ahora: no espera su turno.
- `visible` se evalúa en cada fotograma y `And`/`Or` no cortocircuitan. Por eso no lleva la apertura completa ni `NATIVE_BLOCKER`.
- Las cinco hojas del menú de pausa no cambian: pesan poco y recuerdan el pulso anterior.
- `claim`, `release` y `missing` pueden quedar con el último valor. Se recalculan antes de leerse o los fija la toma del foco.

**Comprobado en el simulador** (`tests/test_idle_cycles.py`):

- Con todo cerrado no late ninguno de los 87.
- Cada hoja toma el foco al abrirse, lo devuelve al cerrarse y vuelve a quedar en reposo.
- Doce secuencias al azar de 70 pasos con ocho hojas (F1, F2, Intriga, guerras, dos diálogos, Pistas y la barra lateral): el ciclo nuevo y el antiguo dejan el mismo estado en cada pulso. Incluyen ventanas nativas, pausa, eventos y observadores parados.
- Seis traspasos entre hojas, con 42 desfases cada uno: el foco nunca pasa por Campaña.

Los simuladores de F1 y de las demás hojas respetan ahora esa condición.

## Historial de la consola

CK3 añade cada comando a `console_history.txt` y nunca lo recorta. El mod envía así cada mensaje, con 8 KB de relleno. El archivo del jugador medía 1.120 MB: 122.188 mensajes de 419 sesiones, el 89 % relleno.

`Reset-DevLogs` (`tools/dev-logs.ps1`) lo vacía en cada arranque, con CK3 cerrado. También en la release. Si está bloqueado, avisa y el juego arranca igual. Si no existe, no lo crea.

La copia del archivo del jugador está en `out/historial-consola/console_history-2026-12-29.txt`, fuera de OneDrive y con el mismo hash.

**Sin confirmar**: que su tamaño causara las esperas de 0,3 a 3,1 s. `debug.log` también está en OneDrive y recibe los mismos mensajes.

## Cómo medirlo

En la sesión `8ea458bb` la partida se cargó antes de acabar la medición del menú, así que la de F1 no empezó. Los congelamientos se registran igual.

Instalada con `-ViewProbe`.

1. En el menú principal, esperar a «Medición del menú terminada». Sin ese paso, la medida de F1 no empieza.
2. Cargar la partida, abrir F1 y esperar unos 45 segundos sin tocar nada ni salir de CK3, hasta «Prueba de medición terminada».
3. Recorrer F1 y otras ventanas con normalidad.

Comparar con la sesión `c76aaca9` mediante `python tools/latency_report.py <reader.jsonl>`:

- **CK3 ocupado de más por segundo**, en el control: eran 529 ms. Es el dato principal.
- **Bloqueo periódico**: era de 98 ms cada 0,177 s. Si los ciclos eran la causa, la línea no aparece. Solo vale si hay medidas de control.
- **Congelamientos de más de un segundo**: eran 17, contando el arranque y la carga.
- **Flechas de F1**: 11 de 25 tardaron más de 0,5 s.
- **Foco**: que ninguna ventana lo tome y vuelva a Campaña en menos de medio segundo, sobre todo la primera vez que se abre. Ahora el primer pulso llega antes, y el simulador no reproduce la creación tardía de una ventana.
