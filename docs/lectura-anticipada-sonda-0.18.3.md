# 0.18.3: flechas de F1 enlazadas y sonda de la vista

## Resultado (29 de diciembre de 2026, sesión `c76aaca9`)

La sonda terminó sus 24 medidas en 44 segundos. El aviso final no se oyó porque CK3 perdió el primer plano 6 segundos antes; ahora espera a que vuelva.

**1. Enviar la vista es barato.** Llegó entero un comando de 32 KB, con CK3 ocupado 20 ms (un fotograma son 14,6). Calcular y enviar los 35 datos disponibles de F1 (2 KB) no se distingue del control: 520 ms ocupados por segundo frente a 529. **Solo vale fuera de los minutos lentos del punto 3**: las 24 medidas cayeron antes. En esa fase cada envío de fondo podría causar otro bloqueo, así que la copia debe enviar solo cuando algo cambie.

**2. CK3 se bloquea unos 100 ms cada 0,18 s en toda la partida**, sin tocar nada. En el menú principal no ocurre. Es más de la mitad del tiempo. **Causa muy probable, del mod**: los ciclos `<prefijo>release` del HUD (`Sheet.hud_widgets`).

- Hay 92, uno por hoja, y laten todos a la vez cada 0,15 s con cualquier partida abierta, aunque sus ventanas estén cerradas.
- Suman 10,5 MB de expresiones por pulso, de los 11 MB de todos los ciclos del HUD.
- Su periodo coincide con el medido. Falta confirmarlo aligerándolos.
- **En reposo no cambian nada.** En el simulador, los 92 dejan todas las variables igual con el foco en Campaña, F1, una ventana nativa y un evento. El simulador sí los ejecuta: en tres hojas (pretendientes, casa y guerras), abrir la ventana toma el foco y cerrarla lo devuelve en dos pulsos.

**3. Esperas de 0,3 a 3,1 s por tecla durante 64 segundos** (de 21:08:15 a 21:09:19), en F1 y en el menú de pausa. Cada bloqueo termina justo al llegar el mensaje a `debug.log`, así que el tiempo se va al ejecutar el comando, no al calcular la hoja. Entre teclas no había bloqueos así. **Causa probable, sin confirmar**: OneDrive trabajando sobre los archivos donde CK3 escribe cada comando. Son dos, `console_history.txt` (1,07 GB) y `debug.log`, y estos datos no dicen cuál. En ese mismo intervalo los archivos de registro de OneDrive bajaron de 7 a 1-4 cada 5 s, y se recuperaron al acabar.

Los puntos 2 y 3 se suman a cualquier hoja. Conviene resolverlos antes de construir la copia de la vista.

**Sin concluir**: si las flechas enlazadas de F1 responden antes. Las pulsaciones de la sesión son pocas y caen en parte en los minutos lentos.

### Arreglos propuestos

Hechos en [0.18.4](ciclos-en-reposo-0.18.4.md), pendientes de medir.

- **Ciclos `release`**: que cada uno trabaje solo si su ventana está abierta, tiene el foco o le queda estado por limpiar.
  - La condición debe ser mínima. `visible` se evalúa en cada fotograma y `And`/`Or` no cortocircuitan: meter ahí la apertura completa (`self.opened`, 25 KB en pretendientes) podría costar más que ahora. Usar `<prefijo>open` o la comprobación nativa simple de la ventana.
  - El estado por limpiar es `open_now`, `closing`, `blocked`, `missing`, `alive`, `claim`, `release` y `char`. Con `open_now` olvidado, las demás hojas creerían abierta esa ventana.
  - Probar el paso de F1 a F2 y vuelta, el cierre en dos pulsos, `stalled`/`blocked` y la reapertura.
- **`console_history.txt`**: apartarlo, sin borrarlo, con CK3 cerrado y repetir la medida. CK3 probablemente cree otro en la misma carpeta: prueba si influye el tamaño, no si influye OneDrive, y no es un arreglo duradero.

Pasos 1 y 2 de [la investigación de lectura anticipada](investigacion-lectura-anticipada-2026-12-29.md). El jugador autorizó empezar por aligerar F1 y preparar la prueba de coste. La copia de la vista en la compañera todavía no existe: se decide con estas medidas.

## Flechas de F1

`character_sheet.SHEET` usa ahora `linked=True`, como la vista de condado desde [1.13.1](vista-condado-1.13.1.md). En el archivo generado, el botón de Abajo pasa de 81 593 a 36 860 caracteres y el de Arriba de 67 337 a 37 304.

**Comprobado**: con 12 combinaciones al azar de datos presentes y listas de 0, 1 y 3 filas, las 754 posiciones comparadas llevan al mismo elemento que antes. El simulador de F1 pasa sin cambiar ninguna prueba. Con la misma sesión, la generación normal solo se diferencia de la de 0.18.2 en `window_character.gui` y en el número de versión.

**Falta medir en partida** si la espera baja. Referencia de 0.18.2: mediana de 0,30 s en F1 y 0,14 s en el condado.

## Sonda de la vista (AACVP1)

Opcional y solo de desarrollo. La generación normal no la contiene y la release la rechaza.

```powershell
.\dev_install.bat -ViewProbe
```

Para quitarla, `dev_install.bat` sin opciones y con CK3 cerrado.

### Qué hace

1. **En el menú principal**, dos segundos después de abrirse y una vez por arranque: seis comandos de 1 a 32 KB. Dice cuál es el mayor que llega entero. Al terminar, la compañera dice «Medición del menú terminada. Ya puedes cargar la partida». Se hace ahí porque no hay partida que perder si uno cerrara CK3.
2. **En F1**, 24 medidas por arranque (unos 45 segundos sin tocar teclas ni salir de CK3), que se alternan: control, Identidad, Personas clave y los 59 datos fijos. No empieza si el paso 1 no terminó. Al acabar, la compañera dice «Prueba de medición terminada».
3. **Todo el tiempo**: la compañera pregunta a la ventana de CK3 si atiende mensajes (`SendMessageTimeout` con `WM_NULL`, que no es una tecla ni hace nada) y anota los congelamientos de 0,1 s o más.

### Cómo está hecha

- `tools/view_probe.py`: cada dato se calcula en su propio widget, con su contexto, su `available` y su contenedor `lazy` (`Sheet.scalar_scope`, extraído de `scalar_widgets`). Unirlos en una expresión leería objetos nulos.
- No cambia foco, cursor, `aac_generation` ni `aac_revision`. Lleva contador propio.
- El buzón `aac_vp_outbox` va el último: espera 0,5 s de silencio y cede el turno al reenvío de seguridad de los mensajes normales.
- La GUI no puede cronometrar un cálculo que cabe en un fotograma. El coste es el tiempo que CK3 estuvo ocupado por encima de un fotograma, frente al control. La consulta más larga no servía: la tapaba el bloqueo periódico.
- `StallWatch` va en un hilo propio: ni el gancho del teclado ni la voz esperan a un juego congelado.
- `reader.jsonl` guarda longitudes y recuentos, no los textos.

**Comprobado con una ventana real de Windows** congelada a propósito: 0,6 s se midieron como 598,9 ms y 6 s como 5998 ms, también pasados los 5 s en que Windows da una ventana por colgada.

### Leer el resultado

```powershell
python tools/latency_report.py <reader.jsonl>
```

Responde a tres preguntas:

- El mayor comando que llega entero.
- Cuánto ocupa a CK3 calcular y enviar cada parte de la vista, frente al control.
- Por qué tardaron las flechas y Av/Re Pág de más de 0,5 s. Los registros anteriores no lo distinguían:
  - **CK3 ya estaba congelado al pulsar**: la copia ayudaría y aligerar la hoja no.
  - **Se congeló después de pulsar**: al calcular la hoja o al escribir el mensaje.
  - **Sin un congelamiento que lo explique**: turnos de envío o pocos fotogramas.

La medida no vale si alguna parte de la vista sale con cero datos, o si ni siquiera la carga de la partida aparece como congelamiento. El informe lo dice. Mirar también errores nuevos en `error.log` y `console.cpp:1245`.

### Límites

- No mide listas, solo datos fijos.
- La consulta sí ve el trabajo de CK3: cargar la partida apareció como un congelamiento de 5 s.
- Las medidas con una tecla en medio se descartan.
