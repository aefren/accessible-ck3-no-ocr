# Atajos de teclado de Accessible CK3 (No OCR)

Versión del mod: **0.15.0 experimental**. Versión del juego: **Crusader Kings III 1.21.x**. Revisado el 2 de enero de 2027.

Esta guía explica cómo se maneja CK3 con el mod, ventana por ventana. Lo que ya funciona y lo que falta está en [ESTADO.md](ESTADO.md). Versión en inglés: `KEYS.md`.

Las teclas marcadas como **(juego)** son las originales de CK3: el mod no las cambia, pero lee la ventana que abren o anuncia lo que hacen. Las demás las añade el mod.

Los avisos propios del mod se oyen en español si CK3 está en español y en inglés en los demás casos.

## Cómo funciona

El mod lleva un cursor propio por la ventana que tiene el foco y el lector de pantalla lee cada elemento. No hace falta ratón ni foco de Windows: las teclas actúan sobre la ventana que el mod acaba de anunciar.

Hay dos reglas que valen en casi todas partes:

- **Intro** abre, elige o despliega. **También puede ejecutar una acción inmediata**, como resolver una opción de evento, entrar en una facción, abandonarla o asignar una tarea. Escucha la fila antes de pulsar Intro.
- **Ctrl+Intro** suele realizar la acción definitiva, como enviar una interacción, declarar una guerra, construir, guardar o cargar. Consulta las instrucciones de cada ventana.

Si oyes «Ventana del juego sin lectura todavía», el juego puede recibir el siguiente Intro. Prueba Escape para volver. Algunas ventanas sin adaptar pueden abrirse sin aviso.

## Teclas comunes de las ventanas

- **Arriba y Abajo**: elemento anterior y siguiente.
- **Re Pág y Av Pág**: categoría o sección anterior y siguiente. Al cambiar se dice su nombre.
- **Inicio y Fin**: primer y último elemento de la categoría, en todas las ventanas que lee el mod. En la mayoría de las de la partida, también con Ctrl. Mientras escribes en un campo de texto, mueven el cursor de ese campo.
- **Ctrl+Arriba y Ctrl+Abajo**: en las listas con varias líneas por personaje (cortesanos, prisioneros, súbditos, candidatos de matrimonio y buscador), saltan de nombre a nombre. Desde otra línea, Ctrl+Arriba vuelve primero al nombre de ese personaje.
- **Intro**: elegir, abrir o desplegar. Sobre una persona, abre su ficha.
- **Ctrl+Intro**: acción definitiva.
- **Mayús+V**: lee el tooltip del juego del elemento: desgloses, requisitos y el motivo de un «no disponible».
- **Alt+V**: repite el elemento actual. Excepción: en Nueva partida, en Elegir otro personaje y entre los candidatos de matrimonio, Alt+V abre la ficha del personaje enfocado.
- **Mayús+Intro**: abre el menú de interacciones de la persona enfocada.
- **Ctrl+1, Ctrl+2, Ctrl+3 (juego)**: cambian de pestaña en la ventana abierta; el mod anuncia la pestaña.
- **Escape (juego)**: cierra la ventana y vuelve a la anterior o a la campaña.
- **X**: en las listas de personajes con filtros (matrimonio, cortesanos, elección de heredero, elecciones), restablece los filtros.

## Menú principal

- **Arriba y Abajo**: recorren la sección. **Inicio y Fin**: su primer y último elemento.
- **Re Pág y Av Pág**: cambian de sección: Menú, Personaje de la semana, Redes sociales, DLC y Versión.
- **Intro**: activa Continuar, Nueva partida, Cargar y Configuración. Las demás opciones solo se leen.
- **Mayús+V**: tooltip del elemento. En Continuar dice la partida guardada y sus avisos (Ironman, DLC que faltan, logros).

Desde CK3 1.21 las teclas 1, 2, 3, 4 y 0 del menú principal ya no hacen nada: usa las flechas e Intro.

**Cargar**: Arriba y Abajo recorren las partidas y los botones, Intro elige una partida, Inicio y Fin van a la primera partida y al último botón, Mayús+V lee sus datos y avisos, Ctrl+Intro la carga y Escape vuelve al menú.

**Configuración**: las mismas teclas que desde el menú de pausa (ver «Configuración» más abajo).

## Nueva partida

### Iniciar el tutorial

1. Abre **Nueva partida** desde el menú principal. Si oyes el resumen del escenario y la fecha, pulsa **Arriba** una vez. Al oír «Iniciar tutorial», pulsa **Intro** para abrir la bienvenida. Si ya estás en otra sección, pulsa Izquierda hasta «Iniciar tutorial».
2. En la bienvenida, usa Arriba y Abajo para elegir Irlanda o China. China requiere All Under Heaven. Para seguir sin tutorial, pulsa Intro en Cerrar.
3. Pulsa **Ctrl+Intro** sobre un personaje para empezar. Intro por sí solo deja el diálogo abierto. Espera a que cargue la partida tras oír «Empezando el tutorial. Puede tardar unos segundos».
4. En Irlanda, pulsa **Ctrl+Mayús+T** para leer la primera lección. Baja hasta los dos botones que siguen a la descripción de las opciones. Pulsa Intro en el primero para el tutorial completo o en el segundo para el rápido.

Si cierras la bienvenida que abriste con Intro, vuelves a «Iniciar tutorial». Pulsa Intro para abrirla otra vez o Abajo para volver al resumen. Puedes repetir el tutorial sin restablecer los consejos ni cambiar los ajustes.

[Leer las lecciones y continuar sin ratón](#lecciones-del-tutorial-y-mensajes)

### Pantalla de elección

- **Izquierda y Derecha**: pasan entre Iniciar tutorial, el resumen, las fechas, los escenarios, los personajes, Opciones y Atrás.
- **Arriba y Abajo**: recorren los elementos de cada sección. **Inicio y Fin**: el primero y el último.
- **Intro**: elige la fecha, el escenario o el personaje. Sobre Atrás, vuelve al menú principal.
- **Mayús+V** selecciona al personaje destacado y lee su información sin abrir la ficha. Si consultas a varios, vuelve a seleccionar al que quieras antes de empezar.
- **Alt+V**: selecciona el personaje enfocado y abre su ficha completa. Dentro, Arriba y Abajo recorren los datos, Inicio y Fin van a los extremos de la categoría, Re Pág y Av Pág cambian de categoría (también «Personajes relacionados») y Escape vuelve.
- **Ctrl+Intro**: empieza la partida con el personaje elegido. Intro nunca empieza la partida, para que no ocurra sin querer.

**Opciones** (sección de la pantalla de elección):

- **Intro sobre Reglas**: abre las reglas. Arriba y Abajo las recorren, Izquierda y Derecha cambian la regla, Inicio y Fin van al principio y al final, Re Pág y Av Pág saltan de 20 en 20. Tras la última regla están Aplicar y Cerrar (Intro).
- **Intro sobre Ironman**: lo activa o lo desactiva.
- **Intro sobre DLC**: abre la lista. Arriba y Abajo la recorren, Inicio y Fin, Re Pág y Av Pág de 20 en 20; Intro o Escape sobre Cerrar la cierra.

**Elegir otro personaje** (Derecha desde Personajes hasta el botón e Intro):

- **G** abre la lista de regiones o vuelve a su raíz. Inicio y Fin saltan a los extremos. Re Pág y Av Pág avanzan o retroceden hasta 20 filas.
- **Arriba y Abajo**: recorren. **Intro**: entra en una región, reino, ducado o condado. **Retroceso**: vuelve al nivel anterior.
- **Alt+V**: **selecciona al gobernante del título enfocado** (el personaje que lo posee) y abre su ficha. Así se elige con quién jugar: Intro solo entra en el título y no selecciona a nadie. Escape cierra la ficha y el gobernante sigue seleccionado.
- **Mayús+V** también selecciona al titular y lee su información sin abrir la ficha.
- **X y Z**: suben y bajan la dificultad.
- **Alt+R**: abre las Reglas.
- **Ctrl+Intro** empieza con la selección actual, incluso desde la ficha, si CK3 lo permite. Si falta la selección, el mod te avisa.
- **Escape** cierra la ficha. En la lista retrocede un nivel y en la raíz cierra la lista. Desde el vestíbulo vuelve al menú principal.

Para comprobar con quién vas a jugar, pulsa Alt+V sobre su título y escucha el nombre antes de pulsar Ctrl+Intro.

## En la partida: teclas generales

Funcionan en la campaña, cuando ninguna ventana del mod tiene el foco; las del mapa, salvo Inicio, funcionan también con la vista de un condado abierta. Al volver a la campaña se oye «Campaña».

**Tiempo**

- **Mayús+Z**: dice la fecha, la velocidad y si está en pausa.
- **Espacio (juego)**: pausa o reanuda; el mod dice el resultado.
- **Z y X (juego)**: bajan y suben la velocidad; el mod dice la nueva velocidad.

**Recursos**

- **Alt+Z**: dice el oro y su balance y abre el resumen: prestigio, piedad, renombre, soldados, límite de dominio, fecha, velocidad y otros recursos según tu gobierno. Arriba y Abajo lo recorren, Inicio y Fin van al primer y al último dato, Mayús+V da el desglose (en el oro, los ingresos y los gastos de cada mes) y Alt+Z o Escape lo cierran.

**Mapa**

- **Alt+X** lee el condado enfocado, su cultura, rito y gobernante. Empiezas en la capital. Al cerrar la vista con Escape conservas el foco. Con la vista cerrada, pulsa X dos veces sin soltar Alt para abrirla.
- **Ctrl+Mayús+1 a Ctrl+Mayús+0** recorren hasta diez posiciones vecinas en sentido horario desde el norte. Repite el número sin soltar Ctrl+Mayús para abrir el condado y centrar la cámara. Puedes cruzar estrechos. Las zonas de mar solo se anuncian y puede haber posiciones vacías.
- **Inicio** devuelve la cámara y el foco a la capital. Con la vista de un condado abierta, Inicio va a su primer elemento: pulsa antes Escape para cerrarla. Comprueba el destino con Alt+X antes de asignar una tarea del consejo.

**Paneles y listas**

- **Tab (juego)**: Pistas y alertas.
- **M (juego)** abre Mensajes: **Ctrl+1**, su configuración; **Ctrl+2**, el registro. [Ver las teclas](#lecciones-del-tutorial-y-mensajes).
- **Ctrl+Mayús+Q**: barra lateral (la muestra si estaba oculta).
- **Ctrl+Mayús+W**: lista de tus guerras.
- **Alt+W (juego)**: Ver guerra.
- **Ctrl+Mayús+T**: lee la lección del tutorial que esté abierta.
- **Escape (juego)**: menú de pausa.
- **Alt+F4**: abre la confirmación de salir, que se lee.

## Teclas que abren ventanas

Todas son del juego salvo Mayús+F9. El mod lee la ventana al abrirse.

- **F1**: ficha de tu personaje.
- **F2**: Mi señorío.
- **F3**: ejército.
- **F4**: consejo.
- **F5**: comercio. El juego solo lo abre a un gobernante con tierras o con gobierno de mercader; si no, F5 no hace nada.
- **F6**: corte.
- **F7**: intriga.
- **F8**: facciones.
- **F9**: decisiones.
- **C**: buscador de personajes. **V**: Buscar título.
- **Mayús+F9 (mod)**: actividades. Pulsarla otra vez cierra la ventana.
- **Alt+A**: tu actividad en curso, si la hay.
- **Mayús+F2**: corte real.
- **Ctrl+Alt+R**: creencias personales.
- **P**: pestes.
- **0**: situaciones.
- **L**: leyendas.
- **Coma**: cola de construcción (el botón Construcciones del panel superior). El juego la oculta mientras hay abierta una ventana a la derecha (F2 a F8); el mod la lee cuando se ve.
- **Alt+R**: fe. **Alt+T**: cultura. **Alt+S**: vista de tu capital. **Alt+D**: residencia. Estas cuatro ventanas se han probado abriéndolas desde dentro del mod (la fe y la cultura desde F1, la vista de condado desde Mi señorío o los vecinos, la residencia desde Casa). Con la tecla del juego, Alt+S está probado; las otras tres deberían leerse igual, pero está **sin confirmar**. La residencia, además, cambió en 1.21 y no se ha revisado. Ojo: dentro de la ficha F1, Alt+D hace otra cosa (ver F1).

Teclas del juego cuyas ventanas **todavía no se leen**: F10 (enciclopedia), Mayús+F1 (libro de cuentas), Alt+F1 (administración) y Alt+G (colegio cardenalicio).

## Eventos

Al aparecer un evento toma el foco y dice su título. Mientras está abierto, las teclas de la campaña quedan bloqueadas para que no actúen por detrás.

- **Arriba y Abajo**: recorren el título, la descripción, los protagonistas, las opciones y sus consecuencias.
- **Inicio y Fin**: título y último elemento.
- **Intro sobre una opción** (también el Intro del teclado numérico): la elige. Sobre el texto no hace nada.
- **Intro sobre un protagonista**: abre su ficha; Escape vuelve al evento en el mismo sitio.
- **Alt+E (juego)**: despliega o pliega las consecuencias de todas las opciones. **Escape**, con ellas desplegadas, las pliega.
- **Alt+V**: repite.
- **Nombrar a un hijo**: Intro sobre el nombre empieza a editarlo (se anuncia cada letra), Intro de nuevo lo aplica y Escape lo cancela. También se leen las sugerencias de nombre del juego.

## Propuestas y confirmaciones

**Propuestas que te hace otro personaje** (alianza, matrimonio, llamada a la guerra…):

- **Ctrl+Intro sobre Aceptar, Rechazar, Enterado o Bloquear**: responde.
- **Ctrl+1, Ctrl+2, Ctrl+3 (juego)**: cambian los efectos mostrados.
- **Mayús+V sobre la carta**: la relación del remitente contigo.
- **Propuesta de matrimonio**: Abajo recorre todo lo que muestra la ventana, una fila por dato. **Mayús+V** sobre una persona da el desglose de su opinión y sus iconos; sobre el prestigio, su desglose.
- **Escape no cierra una propuesta sin responder**, porque cerrarla la rechazaría. Las que solo piden «Enterado» sí se cierran con Escape.

**Confirmaciones del juego** («¿Seguro que…?»): **Ctrl+Intro** acepta y **Escape** cancela.

## Pistas y alertas (Tab)

- **Arriba y Abajo**: recorren las pistas.
- **Re Pág y Av Pág**: pasan entre Pistas, Alertas y Diplomacia (ofertas, compromisos y resultados de batallas).
- **Intro**: ejecuta la pista o alerta, o despliega un grupo. Sobre una oferta o una batalla, la abre.
- **Supr**: descarta la pista. **Mayús+Supr**: restablece las descartadas. **En Diplomacia, Supr no hace nada**, porque en el juego eso rechaza la oferta.
- **Alt+R (juego)**: marca todo como leído.
- **Mayús+V**: tooltip, con las teclas en lugar del clic.

## Buscador de personajes (C)

- **Arriba y Abajo**: cuántos personajes hay, buscar por texto, coincidencias y los 100 primeros personajes. El recuento dice también el filtro Relación y si hay filtros cambiados.
- **Cada personaje son tres líneas**: nombre, edad, relación, salud, opinión y estado; habilidades; casa, rasgos, reclamaciones, fe y cultura. **Mayús+V** da el detalle de cada una.
- **Ctrl+Abajo y Ctrl+Arriba**: de nombre a nombre. Desde el recuento o una coincidencia, Ctrl+Abajo va al primer personaje.
- **Inicio y Fin**: el recuento y el último personaje leído.
- **Intro sobre «Buscar por texto»**: empieza a escribir. **Intro o Escape** terminan. Después baja y pulsa Intro sobre una coincidencia para buscarla; Intro otra vez la quita. Las búsquedas elegidas se suman; cada vez oyes cuántos personajes quedan. Si quedó texto escrito, «Buscar por texto» lo dice al enfocarlo; empezar otra búsqueda lo borra.
- **Intro** abre la ficha de un personaje. **Mayús+Intro**: interacciones.
- **Av Pág**: ordenar y filtrar. **X** restablece los filtros.
- **Escape o C**: cierra el buscador.

## Buscar título (V)

- **Intro sobre «Buscar por nombre»**: empieza a escribir. **Intro o Escape** terminan y oyes cuántos títulos hay. El texto anterior se conserva: para buscar otro, mantén Retroceso y escribe.
- **Arriba y Abajo**: los 50 primeros títulos, cada uno con su titular. **Mayús+V**: tooltip.
- **Inicio y Fin**: la búsqueda y el último título leído.
- **Intro** abre el título; Escape vuelve a la lista.
- **Ctrl+Intro**: lleva la cámara al condado del título, o a su capital de iure si es ducado o superior, y cierra el buscador. Alt+X parte de allí.
- **Escape o V**: cierra el buscador. Si tienes abierta una ficha o un título, ciérralos antes de pulsar V.

## Barra lateral (Ctrl+Mayús+Q)

- **Arriba y Abajo**: personajes fijados, ejércitos, posesiones, residencia y títulos fijados.
- Cada personaje fijado empieza por «En guerra» si lo está; siguen nombre, fuerza militar, opinión y edad.
- **Ctrl+Intro** quita al personaje fijado, también si ha muerto. Para fijarlo o quitarlo desde su menú de interacciones, pulsa Intro en la acción correspondiente.
- **Intro**: despliega o pliega un grupo, o abre la fila como el clic (la ficha de un personaje, la ventana de un ejército, la vista de una posesión).
- **Mayús+Intro**: interacciones con el personaje.
- **Escape**: vuelve a la campaña.

## Menú de interacciones (Mayús+Intro)

- **Arriba y Abajo**: categorías e interacciones, con su dificultad o «no aceptará».
- **Intro**: abre la interacción o dice por qué no se puede. Sobre «N más…» despliega el resto.
- **Mayús+V**: requisitos y aceptación.

**Ventana de una interacción** (pedir alianza, invitar, acusar…):

- **Intro**: elige el personaje necesario o alterna una opción.
- **Ctrl+1, Ctrl+2, Ctrl+3 (juego)**: efectos si acepta o si rechaza.
- **Mayús+V sobre la respuesta**: por qué aceptará o no.
- **Monopolio comercial** (desde CK3 1.21.2, por ejemplo al romper un monopolio): se oye el monopolio elegido, o que no hay ninguno, y después los monopolios que puedes elegir, cada uno con lo que cubre, su mercado y su dueño. Intro elige uno.
- **Otro título, artefacto, distrito o unidad de hombres de armas**: se oye el elegido, o que falta elegirlo, y después la lista. Intro elige.
- **Ctrl+Intro**: envía.

**Revocar título, conceder títulos, chantaje o exponer un secreto, y puestos del consejo y de la corte** tienen su propia ventana, con las mismas teclas:

- **Intro** sobre un título lo añade o lo quita: puedes elegir varios. Sobre un secreto o un puesto, lo elige. En «Conceder títulos», también activa el filtro de títulos recientes y elige el gobierno.
- Después de la lista se oye tu nuevo tamaño de dominio y, donde el juego los muestra, los efectos.
- **Ctrl+Intro**: envía. Si falta algo, dice qué.

## Sucesión (al morir tu gobernante)

La ventana aparece sola. Para seguir jugando hay que elegir una salida.

- **Arriba y Abajo**: qué ha pasado, el personaje y los años jugados, el heredero y los botones.
- **Ctrl+Intro**: continuar como el heredero, desde cualquier fila.
- **Intro**: activa el botón enfocado: elegir otro destino o, sin heredero, elegir otro personaje, observar o salir al menú.
- **Re Pág y Av Pág**: Sucesión, Títulos y Linaje.
- **Mayús+V** sobre un personaje del linaje: fechas, fama, devoción, guerras y actividades.

**Elegir otro destino**: Intro sobre un candidato lo elige y otra vez Intro lo quita. **Ctrl+Intro** continúa con el elegido. Mayús+V explica el tipo de destino. En los destinos al azar, el juego no dice qué personaje te tocará. «Atrás» (Intro) vuelve a la ventana anterior.

## Ficha de personaje (F1)

- **Arriba y Abajo**, **Re Pág y Av Pág**, **Inicio y Fin**: datos y categorías.
- **Ctrl+1 a Ctrl+4 (juego)**: pestañas de la ficha.
- **Intro sobre una persona**: abre su ficha. **Retroceso (juego)**: vuelve a la ficha anterior.
- **Intro sobre Casa o Dinastía**: casa y dinastía. **Sobre Fe o Cultura**: sus vistas. **Sobre Memorias**: los recuerdos. **Sobre el estilo de vida**: su ventana. **Sobre una casilla libre** («Encontrar cónyuge»…): la interacción.
- **Ubicación**: **Intro** centra la cámara y abre la vista de ese lugar; **Ctrl+Intro** centra la cámara, cierra la ficha y dice «Cámara en».
- **Una guerra (categoría Diplomacia)**: **Intro** abre la ficha del otro bando; **Ctrl+Intro** abre Ver guerra.
- **Ctrl+Mayús+G**: vecinos del señorío.
- **Ctrl+Mayús+L**: estilo de vida (o enfoque de educación, si es un niño).
- **Alt+D**: abre y cierra la vista detallada de Diplomacia.
- **Mayús+Intro**: interacciones con el personaje de la ficha o con la persona enfocada.
- **Escape**: cierra la ficha.

**Cortesanos** (Ctrl+3 en la ficha): cada cortesano son tres líneas (identidad, habilidades, casa y rasgos). Av Pág desde la lista lleva a «Ordenar y filtrar»; X restablece los filtros.

**Vecinos del señorío** (Ctrl+Mayús+G): Arriba y Abajo recorren; Derecha despliega los vasallos de un gobernante e Izquierda los pliega; Re Pág y Av Pág pasan entre vecinos por tierra y por mar; Intro abre la ficha.

**Estilo de vida** (Ctrl+Mayús+L): Intro abre un estilo; Mayús+V dice la experiencia y los requisitos; Ctrl+Intro elige un enfoque, desbloquea un don o reinicia los dones. En la educación de un niño, Intro selecciona un enfoque y Ctrl+Intro lo elige. Ctrl+L sigue siendo el modo de mapa de leyendas del juego.

**Inventario y artefactos** (Intro sobre su línea, en Identidad): Re Pág y Av Pág pasan por casillas, artefactos, artefactos de la corte, derechos, y orden y encargos.

- **Casillas**: Intro muestra los artefactos que caben y pasa a la lista. Ctrl+Intro quita el equipado.
- **Artefactos**: Intro abre el detalle. **Ctrl+Intro lo equipa o lo quita**. Inicio y Fin, al filtro y al último. Intro sobre el filtro vuelve a mostrar todos.
- **Detalle de un artefacto**: Intro sobre el dueño abre su ficha. En Acciones, Intro abre la ventana para destruirlo o, si tienes derecho sobre él, para robarlo, declarar la guerra o retar a su dueño.
- **Escape**: vuelve del detalle al inventario y del inventario a la ficha.

**Linaje** (Intro sobre su línea, en Identidad): los personajes que has jugado. Mayús+V, su fama, devoción, guerras y actividades.

**Memorias**: cada recuerdo con su fecha (Mayús+V, su tipo). Intro sobre las acciones invierte el orden, copia todos los recuerdos al portapapeles o fija la ventana.

## Mi señorío (F2)

- **Ctrl+1 a Ctrl+4 (juego)**: pestañas. Ctrl+1 resumen, dominio e ingresos; Ctrl+2 súbditos; Ctrl+3 leyes; Ctrl+4 sucesión.
- **Intro sobre el título, un ducado o un condado**: abre su vista. **Sobre un mercado**: lo pliega o despliega. **Sobre un ingreso**: despliega su desglose. **Sobre tu señor**: su ficha. **Sobre la diarquía**: su ventana.
- **Mayús+V**: tooltip del juego; en un condado, el detalle de su prosperidad, su control y su opinión popular.

**Leyes** (Ctrl+3): Intro despliega los niveles de un grupo; **Ctrl+Intro promulga** la ley enfocada, con la confirmación del juego. Sobre una ley de sucesión, de género, de guerras fronterizas o provincial, Intro abre la ventana «Cambiar ley».

**Ventana «Cambiar ley»**: Re Pág y Av Pág pasan de las leyes a la ley elegida y a los vasallos poderosos. Intro elige una ley; Mayús+V lee sus efectos y por qué no está disponible; **Ctrl+Intro cambia la ley** a la elegida, con la confirmación del juego. Intro sobre un vasallo abre su ficha. Escape vuelve a Leyes. En una república, Ctrl+Intro propone la ley e Intro vota.

**Súbditos** (Ctrl+2): tres líneas por súbdito. Intro abre su ficha, Mayús+Intro sus interacciones y **Ctrl+Intro** hace la acción de la línea: dar una directiva (línea 1), liberar al tributario (línea 2) o modificar el contrato (línea 3).

**Sucesión** (Ctrl+4): Intro sobre un título abre su vista. Sobre «Nombrar heredero» abre la elección: Intro elige y **Ctrl+Intro nombra** al elegido.

**Jurisdicciones tributarias** (gobiernos de clan; Intro sobre su fila en el Resumen, Ctrl+1): Av Pág pasa del resumen a la lista. Dentro de cada jurisdicción, Intro abre la ventana de nombrar recaudador, la del decreto o la de los contribuyentes, y **Ctrl+Intro despide** al recaudador, con la confirmación del juego. Al nombrar y en el decreto, Intro elige y **Ctrl+Intro aplica**. En los contribuyentes, Intro marca o desmarca y **Ctrl+Intro quita** a los marcados; Av Pág lleva a los que puedes asignar, donde **Ctrl+Intro asigna**. Ctrl+1 y Ctrl+2 (juego) cambian entre las dos listas. Escape vuelve.

**Diarquía**: Intro elige un mandato o despliega un desglose; Ctrl+Intro nombra regente al candidato.

## Vista de condado

Se abre con Intro sobre una posesión en Mi señorío, desde una pista, con un vecino (Ctrl+Mayús+número dos veces), con Alt+X dos veces o con Alt+S (juego).

- **Re Pág y Av Pág**: Resumen, Estadísticas, Baronías, Posesión seleccionada y Distritos.
- **Resumen**: tras el titular van la cultura, el rito y los modificadores del condado. **Mayús+V** sobre un modificador lee sus efectos y cuánto le queda.
- **Opinión popular y control** (Estadísticas): se oye el valor actual; la opinión dice también hacia cuál tiende. **Intro** despliega el valor base y el cambio mensual, cada uno con sus causas. **Mayús+V** lee los efectos del nivel actual.
- **Izquierda y Derecha**: baronía anterior y siguiente.
- **Intro sobre «De iure…»**: abre la vista del título.
- **Intro sobre los botones del Resumen**: ir a la capital del condado, volver, siguiente posesión, personalizar título.
- **Personalizar título**: Intro sobre Nombre o Adjetivo empieza a escribir; Intro o Escape terminan. **Ctrl+Intro** termina y el juego pide confirmación. El escudo y el color del mapa no se pueden cambiar.
- **Estadísticas**: tras la prosperidad, la producción del condado (Intro sobre un bien despliega de dónde sale) y su producción posible, y las necesidades sin cubrir de tus posesiones en el mercado del condado; las ocultas van tras «Y N más».
- **Posesión seleccionada**: Intro sobre el nombre abre el título del escudo. En las capitales probadas abrió el del condado. Tras el terreno se oye el camino, si lo hay, con su nivel y si mejora o se deteriora; Mayús+V lee sus efectos, sus reglas y cuándo cambiará. Antes del impuesto van el tamaño del asentamiento con su tendencia mensual (Intro despliega el desglose; Mayús+V lee los efectos del nivel, el progreso hacia el siguiente y el tamaño base) y el mercado de la posesión con su prioridad: **Intro abre la ventana del mercado**, y Mayús+V explica la prioridad.
- **Baronía sin posesión**. Intro abre los tipos de posesión. Mayús+V lee el detalle y Ctrl+Intro inicia la construcción si está disponible.
- **Distritos**: Intro abre un distrito o elige uno nuevo en una casilla vacía; Ctrl+Intro cancela una obra. Tras el nombre se oyen los edificios adicionales, sin contar el principal, y las casillas libres; si no hay, no se dice nada.
- **Dentro de la construcción**: Re Pág y Av Pág pasan entre el distrito, el edificio elegido y las listas de lo que se puede construir; Intro elige; **Ctrl+Intro construye, mejora o pone la obra en cola**; Intro sobre «Cerrar la construcción» vuelve a la vista. Desde CK3 1.21.2 el distrito dice su tipo tras el nombre, las casillas y los edificios dicen «se podrá construir cuando puedas pagarlo» o «se podrá mejorar cuando puedas pagarlo», y si algo que no es el dinero impide construir se oye «Hay impedimentos: Mayús+V»: Mayús+V los lee.

## Cola de construcción (coma)

Se abre con la coma (juego). El juego la oculta mientras hay abierta una ventana a la derecha (F2 a F8). Puede estar abierta a la vez que la vista de condado: si la abres encima de la vista, la cola toma el foco, y al cerrarse la vista lo recupera.

- **Re Pág y Av Pág**: Activa, Cola y Reserva, como en la ventana. La primera línea, que se oye al abrirla, dice cuántas obras hay activas y en cola.
- **Arriba y Abajo**: las obras: qué se construye y dónde; en construcción, el progreso y el tiempo que queda; en cola, su puesto en la cola de su posesión. **Mayús+V** sobre una obra en cola: lo que está esperando.
- **Intro**: el clic del juego sobre la obra («Clic para seleccionar»); después el mod cierra la cola, para que se lea la ventana que abre el clic. **Ctrl+Intro**: la cancela o la quita de la cola; si el juego no lo permite, se oye el motivo.
- **Reserva**: una línea por categoría con la cantidad reservada. Intro pasa al siguiente botón de la ventana: Ninguna, 100, 250, 500 y otra vez Ninguna. Lo reservado no se gasta en empezar obras en cola.
- Reordenar la cola solo se puede arrastrando con el ratón: el mod no lo ofrece.
- **Escape** (juego): la cierra.

## Vista de título

- **Re Pág y Av Pág**: Resumen, Vasallos, Sucesión y Acciones.
- **Intro sobre una persona**: su ficha. **Sobre un título**: lo abre.
- **Intro sobre «N pretendientes»**: la lista de pretendientes (Mayús+V compara las fuerzas; Escape vuelve al título).
- **Intro sobre «Historia del título»**: los cambios de titular, uno por línea; Intro abre la ficha de cada titular y cierra las ventanas del título.
- **Intro sobre «Buscar un vasallo»** (también en la vista de condado): la lista de candidatos; Intro abre la concesión del título. En baronías y condados, **Ctrl+Intro** sobre «Crear un noble…» lo crea y le da el título al momento, sin confirmación.
- **Intro sobre «Cambiar las leyes de sucesión del título»**: Intro elige una ley y **Ctrl+Intro la añade**.
- **Ctrl+Intro sobre una acción**: crear, usurpar, destruir, hacer primario…, con la confirmación del juego.

## Ejército (F3)

- **Intro** sobre Refuerzo mensual lo activa o desactiva. En Crear regimiento abre los tipos. Intro elige el tipo y Ctrl+Intro crea el regimiento.
- **Intro sobre un regimiento** abre su vista. En la fila de acantonamiento, Intro permite elegir destino y Ctrl+Intro quita el acantonamiento. Ctrl+Intro en las filas de tamaño o destrucción aumenta, reduce o destruye el regimiento.
- **Caballeros y galardones**. Tres categorías, con Más y Menos: Galardones, Caballeros y Permisos.
  - **Galardones**. Intro sobre un hueco sin asignar abre Crear galardón. Intro sobre un galardón concedido abre su ventana.
  - **Caballeros**. Intro abre la ficha. Ctrl+Intro cambia el permiso entre Permitir, Obligar y Prohibir. Un caballero aclamado no admite Prohibir. Sobre un invitado abre la interacción de reclutamiento. «Sirve ahora» significa que hoy combate como caballero.
  - **Permisos**. Intro sobre «Permisos», o la tecla F, abre y cierra sus filtros. En la proeza mínima, Intro suma y Ctrl+Intro resta. En las casillas, Intro marca o desmarca. Casa y Vasallos solo se leen.
- **Crear galardón**. Intro elige un caballero; después, su atributo inicial y el nombre. **Ctrl+Intro sobre «Crear galardón» lo concede**. B vuelve a la lista de caballeros. Derecha recorre los atributos posibles de un candidato.
- **Un galardón concedido**. Ctrl+Intro mejora un atributo o retira el galardón. Intro sobre su nombre permite cambiarlo; Intro termina y Escape cancela.
- **Ctrl+Intro** en la fila correspondiente recluta solo hombres de armas o disuelve todos los ejércitos. La pestaña de ejércitos provinciales sigue sin lectura.
- **Ctrl+Intro sobre «Reclutar ejércitos»**: recluta.
- **Intro sobre «Ejércitos automáticos»**: los activa o desactiva. **Intro sobre «Ajustes»**: abre los ajustes; Ctrl+Intro cambia cada opción y «Aplicar» los guarda.
- **Intro sobre una compañía de mercenarios**: su detalle; Ctrl+Intro contrata, recluta o prorroga.

**Acantonar** (en la vista de un regimiento de hombres de armas):

- **Ctrl+Mayús+S**: entra en el modo de acantonar.
- **Arriba y Abajo**: baronías de tu dominio con lo que ganaría el regimiento en cada una. **Inicio y Fin**: la primera y la última.
- **Intro**: acantona allí. El acompañante hace el clic de mapa y dice si funcionó.
- **Escape**: cancela.

**Ejército seleccionado y combate** (desde la barra lateral). En un combate, Intro activa Ir allí o Cerrar. El mod no permite dar órdenes de marcha.

- **B y N (juego)**: ejército anterior y siguiente.
- **G, F, Alt+F, Alt+R y H (juego)**: unir, dividir a la mitad, crear ejército nuevo, dividir para asediar y detener.
- **Intro sobre «Cambiar comandante»**: la lista de candidatos con la ventaja de cada uno. Intro abre su ficha; **Ctrl+Intro lo nombra** o, si es un invitado, lo recluta. La última fila quita al comandante, también con Ctrl+Intro. Av Pág, ordenar y filtrar.
- **J (disolver) no funciona** mientras el mod lee el ejército, para que no lo disuelvas sin querer.

**Incursión** (Intro sobre la alerta «Sufriendo asalto» de Pistas, o seleccionar un ejército que saquea):

- **Arriba y Abajo**: tiempo restante, progreso, incursor, defensor, soldados, posesión, botín, fuerte y terreno.
- **Mayús+V**: la fecha de final, el desglose del progreso, el del nivel de fuerte o los efectos del terreno.
- **Intro**: sobre el incursor o el defensor, abre su ficha; sobre la posesión, la selecciona; sobre el botín, despliega o pliega su desglose; sobre «Tus ejércitos incursores» (solo en tu incursión), los selecciona; también «Ir allí» y «Cerrar».
- **Escape (juego)**: cierra la ventana.

**Asedio** (cuando el juego abre su ventana, por ejemplo al seleccionar un ejército que asedia):

- **Arriba y Abajo**: tiempo restante, progreso, sitiador, defensor, soldados, armas de asedio, eventos, suministros, enfermedad, murallas, fuerte, botín y terreno.
- **Ctrl+Intro sobre Asaltar**: empieza o detiene el asalto; si no se puede, se oye el motivo. Cuesta soldados cada día.
- **F (juego)** también asalta o detiene el asalto, y **H (juego)** abre la posesión; el mod anuncia las dos.
- **Escape (juego)**: cierra la ventana.

## Guerra

**Declarar guerra** (desde el menú de interacciones):

- **Intro**: elige el casus belli y el objetivo; sobre los aliados, abre su lista.
- **Ctrl+1** muestra rendición, **Ctrl+2** paz blanca y **Ctrl+3** imponer exigencias. Sin paz blanca, **Ctrl+2** muestra imponer exigencias.
- **Ctrl+Intro**: declara la guerra.

**Ver guerra** (Alt+W, lista de guerras o F1). Intro sobre Aliados despliega cada bando. Mayús+V da detalles. Abre las condiciones de paz con las mismas pestañas que en Declarar guerra. Intro elige cautivos. Ctrl+Intro en Confirmar acepta esa elección y en Enviar remite las condiciones.

**Lista de guerras** (Ctrl+Mayús+W): Intro abre la guerra elegida.

**Llamar a la guerra e intervenir en una guerra**: Intro elige la guerra (Mayús+V dice por qué no está disponible); Ctrl+1 a Ctrl+3 (juego), efectos; Ctrl+Intro envía.

**Resultado de una guerra** (se abre sola al terminar): Arriba y Abajo la recorren y **Ctrl+Intro la cierra**. Intro no la cierra, para que no la pierdas sin haberla leído.

**Resumen de batalla** (Intro sobre una batalla en Diplomacia, dentro de Tab): Intro sobre un comandante abre su ficha; en Detalles, Ctrl+1 y Ctrl+2 cambian de pestaña; Escape la oculta.

## Consejo, corte, intriga, facciones y decisiones

**Consejo (F4)**: Intro sobre un puesto lo despliega (ficha, nombrar o cambiar consejero y sus tareas); Intro elige una tarea. En la lista de candidatos, Intro abre la ficha y **Ctrl+Intro asigna**. Ctrl+2 muestra el consejo de tu señor y Ctrl+3 el del señor principal cuando existe. Ocho tareas de condado usan el foco de Alt+X, entre ellas Inventar derechos e Integrar título. Las tareas de corte que requieren mapa y otras tareas de mapa no reconocidas siguen sin acceso.

**Corte (F6)**: Intro sobre un puesto lo despliega (nombrar o sustituir, automatización y tareas). Al nombrar, Intro elige al candidato y **Ctrl+Intro nombra**. En «Tus cortesanos», las primeras filas son Invitar a Campeones e Invitar a pretendientes (Intro abre su detalle) y cuántos invitados y cortesanos hay. Sobre un invitado, **Ctrl+Intro abre la interacción para reclutarlo** y Mayús+V dice el coste; en su ventana, otro Ctrl+Intro la envía. Av Pág lleva a ordenar y filtrar, y X restablece los filtros.

**Prisión (Ctrl+3 en F6)**. Cada prisionero ocupa varias líneas. La primera dice su nombre, su prisión, el tiempo que lleva preso, su opinión y sus iconos; Intro abre su ficha. Siguen rescatar, liberar y ejecutar, cada una en su línea: **Ctrl+Intro la hace** y Mayús+V dice el motivo si no está disponible. En la última, Intro abre el menú con todas las interacciones de prisión. Ctrl+Arriba y Ctrl+Abajo saltan de prisionero a prisionero.

Al final están las acciones masivas: Ctrl+Intro en su línea, o las teclas del juego desde cualquier línea. Alt+1 pide rescate, Alt+2 libera y **Alt+3 ejecuta**. Mayús+V dice a quién afectan.

Con más de cuatro prisioneros se leen también la edad, las habilidades, la casa, los rasgos, la fe y la cultura, e Intro en «Dentro de las acciones masivas» deja fuera a ese prisionero o lo vuelve a incluir. Av Pág lleva a ordenar y filtrar, y X restablece los filtros.

**Comercio (F5)**. Ctrl+1 abre Rutas comerciales y Ctrl+3 Mercaderes clientes. Ctrl+2 corresponde a Experiencia comercial para mercaderes y sigue sin lectura. Av Pág cambia entre rutas, encargos y mercados según tu personaje. En modo de beneficio se leen las rutas de beneficio y, cuando corresponde, los encargos recibidos.

En Rutas automáticas, Intro cambia el estado y Mayús+V explica la opción. Si el juego impide planificar, por ejemplo al automatizar las rutas de distribución, desaparecen Crear ruta y las acciones de edición y eliminación de esas rutas. Crear una ruta de distribución requiere rango de duque o superior. Si Crear está deshabilitado, Intro lee el motivo. Eliminar solo aparece cuando es válido y pide confirmación. Mayús+V sobre una ruta suspendida explica la causa.

Bajo cada mercado: Ver el mercado, tus posesiones (Intro las pliega o despliega, como la flecha del juego) y sus necesidades sin cubrir; Mayús+V sobre una necesidad dice cuántas posesiones tuyas la necesitan y si la explota un monopolio. Las posesiones de los mercados desplegados se leen al final de Tus mercados, cada una con su prioridad y el nombre de sus necesidades. En Clientes, Intro abre la ficha de un mercader y Ctrl+Intro le encarga una ruta comercial. Crear ruta y Editar ruta abren el planificador de rutas, y Ver el mercado la ventana del mercado (las dos, más abajo).

**Encargar una ruta comercial** (Ctrl+Intro sobre un mercader cliente, o la interacción de su menú): en el orden de la ventana se oyen la interacción, «Elige un mercado» y cada mercado (Intro lo elige), después los bienes del mercado elegido, una línea por categoría con lo que le falta al mercado y los nombres de sus bienes («Cereales: faltan 2,3. Trigo, Arroz»). Arriba y Abajo cambian de categoría; Derecha e Izquierda recorren los bienes de la línea, cada uno con su balance («Trigo: -2,5», «Arroz. Cubierto»), e Izquierda desde el primero vuelve a la categoría. Intro elige un bien o dice por qué no se puede. Los bienes solos en su categoría van en una línea «Varios». Inicio y Fin saltan al principio y al final de la ventana. Después, el bien elegido, las opciones (Intro alterna el anzuelo fuerte), los efectos, la respuesta, el coste y el envío: Ctrl+Intro encarga la ruta o dice por qué no. Escape cierra la ventana. La misma ventana sirve para pedir un monopolio o una exención de peaje: ahí las opciones del monopolio y el nivel de peaje dicen «lectura pendiente».

**Ventana del mercado** (Ver el mercado en F5, o los enlaces de mercado del juego): Av Pág pasa entre el mercado, sus bienes y la pestaña del bien elegido. El mercado: su dueño (Intro abre su ficha), la capital, la prosperidad media y el peaje con sus ingresos. Si el mercado es tuyo, cada nivel de peaje con lo que paga el dueño de la ruta, lo que recibes y los ingresos previstos (Intro elige uno, como las flechas del juego), y Cambiar la política de peaje (Intro abre la confirmación del juego); después los puestos comerciales y las rutas de distribución y de beneficio con su dueño. Los bienes van en una línea por categoría, como en la ventana del encargo («Cereales: -2,0. Lo necesitan tus posesiones. Trigo, Arroz»); Derecha e Izquierda recorren los bienes con su balance, e Intro elige uno. Ctrl+1, Ctrl+2 y Ctrl+3 (juego) cambian entre Necesidades, Compran y Venden del bien elegido; si el juego deshabilita una pestaña (nada que comprar o ninguna necesidad del bien) o no hay bien elegido, la tecla dice por qué. Cada pestaña empieza por el bien, su superávit o déficit, y los precios de compra y venta en Mayús+V. Necesidades lista tus posesiones que lo necesitan por prioridad («Tus posesiones, activado»: Intro pasa a todo el mercado); Compran y Venden, los mercaderes y la cantidad que comerciaron (Intro abre su ficha). Inicio y Fin saltan al principio y al final del mercado y de los bienes. Escape cierra la ventana.

**Planificador de rutas** (Crear ruta o Editar ruta en F5): el mod habla mientras está abierto. Av Pág pasa entre la ruta, los mercados del mapa, los mejores comercios (solo en rutas de beneficio) y los bienes. La ruta: su tipo (distribución o beneficio, nueva o en edición), las paradas de mercado con su máximo, cada parada (Intro la quita), el mercado de tu capital (Intro lo añade), la longitud de la ruta con su máximo (y el aviso del juego si es demasiado larga), la capacidad y el beneficio previsto. Añadir o quitar un mercado se comprueba: al momento se oye «Añadido: …» o «No se ha añadido: …» con el número de paradas. Los mejores comercios son los que propone el juego («Seda. Compra en A, vende en B. Beneficio previsto: 2,5»): Intro añade los dos mercados a la ruta, con la misma comprobación. El juego solo calcula esta lista para las rutas de beneficio, las de los mercaderes: en una ruta de distribución llega vacía y la sección no aparece. La lista admite hasta 12 mercados del mapa. Incluye los que el juego marca en el mapa como mercados que la ruta puede tomar y los que ya están en la ruta («, tu capital», «, en la ruta»; Mayús+V lee la ficha del mercado del modo de mapa: excedentes, dueño y capital). Intro sobre uno lo añade a la ruta, con la misma comprobación que la capital («Añadido: …» o «No se ha añadido: …»). Sobre un mercado que ya está en la ruta, Intro lo dice: usa su parada para quitarlo. Los bienes: los transportados con su beneficio previsto (Intro quita uno), «Añadir el bien elegido» (Intro), los otros bienes que puede llevar la ruta con su beneficio (Intro añade uno), las necesidades principales (Intro elige el bien) y todos los bienes, una línea por categoría (Derecha e Izquierda; Intro elige). En una ruta de distribución, tras los mercados del mapa viene «Resultados de la ruta» (desde CK3 1.21.2): «Mostrando: Resultados» o «Necesidades» (Intro cambia), «Tus posesiones: marcado» o «sin marcar» (Intro cambia), y por cada mercado de la ruta lo que la ruta cambia allí (tus posesiones, condados, personajes y posesiones de otros, cada uno con su descripción) o las necesidades que cubre («Grano: cubre 2,0 de 5,0, cubierta»). Con menos de dos mercados, o sin cambios, se oye el mensaje del juego. Ctrl+Intro crea la ruta o confirma los cambios, o dice por qué no; en una ruta que editas sin cambios, cierra el planificador. Escape descarta (juego).

**Intriga (F7)**: conjuras, anzuelos y secretos; Intro sobre una persona abre su ficha. Bajo cada conjura tuya van sus puestos de agente: Intro sobre uno vacío abre los candidatos, donde **Ctrl+Intro invita**; **Ctrl+Intro** sobre uno ocupado retira al agente, con la confirmación del juego. La pestaña Títeres sigue sin lectura.

**Facciones (F8)**: Intro despliega una facción; Intro sobre Unirse o Abandonar; **Ctrl+Intro** presenta exigencias o crea una facción.

**Decisiones (F9)**: Intro pliega un grupo o abre el detalle de una decisión. En el detalle, **Ctrl+Intro toma la decisión** desde cualquier fila. En las decisiones con opciones, Intro elige la opción, Ctrl+Intro pasa a «Elegir una acción» y otro Ctrl+Intro la toma; Atrás (Intro) vuelve a las opciones. Las que piden elegir un personaje, un condado, un rito, un dogma u otro objetivo se manejan igual. Intro marca o desmarca «Notificar cuando esté disponible».

**Concertar matrimonio**:

- Cada candidato son tres líneas. **Intro** lo elige y **Alt+V** abre su ficha desde cualquier línea (Escape vuelve).
- **Av Pág** desde los candidatos: «Ordenar y filtrar». Intro despliega un filtro y elige una opción; Inicio y Fin; **X** restablece los filtros.
- **Ctrl+Intro**: envía la propuesta.

**Elecciones de un título**. Ctrl+1 abre Candidatos y Ctrl+2 Electores. Ctrl+Intro nomina a un candidato o, sobre un elector, abre la interacción para obligarlo a votar si está disponible.

**Pacto de vasallaje**: Intro elige un nivel o alterna un derecho; Ctrl+Intro modifica el pacto.

## Corte real (Mayús+F2)

- **Intro sobre una pestaña**: la activa. **Ctrl+1 a Ctrl+3 (juego)** y **Ctrl+4 (mod, Elementos visuales)** también. Solo el Salón del Trono tiene lectura; Grandeza, Artefactos y Elementos visuales dicen «Lectura pendiente».
- **Intro sobre «Celebrar corte» o «Pedir audiencia»**: abre el detalle de la decisión.

## Fe, cultura y creencias

**Fe** (Alt+R o Intro sobre Fe en F1) y **cultura** (Alt+T o Intro sobre Cultura): Re Pág y Av Pág cambian de categoría; Intro sobre una persona abre su ficha; en la cultura, Intro selecciona una era y Ctrl+Intro elige una innovación como fascinación (si eres el cabeza de la cultura).

- **Intro sobre «Modificar rito», «Reformar rito» o «Crear rito»** (categoría Acciones de la fe): abre la creación de un rito.
- **Intro sobre «Convertirse a esta fe» o «a este rito»** (la misma categoría, en la vista de otra fe): abre la conversión, con su coste y los vasallos que te seguirían. **Ctrl+Intro convierte en el acto desde cualquier línea: el juego no pide confirmación.**
- **Intro sobre «Divergir cultura»**: abre esa ventana.
- **Intro sobre «Realización espiritual»**: abre las creencias personales.

**Crear o reformar un rito**: Re Pág y Av Pág pasan entre Preceptos centrales, Pecados y virtudes, Doctrinas y Resumen; Intro sobre un hueco o una doctrina abre su lista; en el Resumen, **Ctrl+Intro crea, modifica o reforma el rito**.

**Divergir cultura**: Intro elige un pilar o la tradición que se sustituye; en el Resumen, **Ctrl+Intro diverge**.

**Creencias personales** (Ctrl+Alt+R):

- Re Pág y Av Pág cambian de categoría.
- Intro sobre «Adoptar» o «Cambiar dogma personal» abre la lista de dogmas; **Ctrl+Intro** elige uno. Intro sobre «Dejar de seleccionar», o Escape al cambiar, cancela.
- **Ctrl+Intro sobre «Rechazar dogma personal»**: lo rechaza.
- **Ctrl+1 y Ctrl+2 (juego)**: pestañas Dogmas y Doctrinas. Intro pliega los grupos.

## Casa, dinastía y residencia

Se abre con Intro sobre Casa o Dinastía en la ficha F1.

- Re Pág y Av Pág cambian de categoría; Intro sobre una persona abre su ficha; Intro sobre «miembros vivos» abre su lista; Intro sobre otra casa de la dinastía cambia a ella.
- **Legados**: Intro sobre uno desbloqueable lo desbloquea, tras la confirmación del juego.
- **Aspiración de casa**: Intro elige la aspiración y el nivel; Ctrl+Intro la cambia o la mejora.
- **Residencia**: Intro abre la mansión. Intro sobre un edificio abre su panel; **Ctrl+Intro construye o mejora**; Escape o Retroceso vuelven un nivel.

## Actividades (Mayús+F9)

- **Intro**: pliega un grupo o abre el detalle de una actividad.
- **Mayús+V**: qué te falta para celebrarla y qué ganas.
- **Ctrl+Intro sobre «Planificar»**: abre el planificador.
- **Invitaciones**: Ctrl+Intro sobre «Unirse» o «Rechazar invitación».
- **Mayús+F9 otra vez**: cierra la ventana.

**Planificador**: la primera fila es siempre «Dejar de planificar la actividad» (Intro sale). Intro elige el tipo, el lugar (sin ratón) y cada opción; Mayús+V lee su descripción; **Ctrl+Intro pulsa Confirmar o Empezar**. Se ofrecen los lugares que el juego marca en el mapa, hasta ocho; cada uno dice si es tu capital y si estás allí. La elección de varios destinos sigue sin lectura. Intro sobre un invitado de honor abre la lista para elegirlo.

**Invitados** (Intro sobre la fila de invitados del planificador): Intro incluye o excluye una categoría o cambia a un invitado de honor; **Ctrl+Intro** quita a un invitado de honor; Mayús+V sobre un invitado dice por qué aceptará o no; Av Pág, ordenar y filtrar; Escape vuelve al planificador.

**Intención** (Intro sobre su fila, en el planificador o en la actividad en curso): Intro elige una; Mayús+V lee qué hace. Si pide un objetivo, Intro sobre «Objetivo» abre la lista de personajes, Ctrl+2 sus filtros e Intro elige a uno. **Ctrl+Intro confirma**; Escape sale sin cambiar nada.

**Actividad en curso** (Alt+A, o Intro sobre ella en Mayús+F9): estado, tiempo, fases, lugar y personajes. Intro sobre «Tu intención», «Lista de invitados» o «Registro» abre esa ventana y Escape vuelve; sobre el lugar, mueve la cámara; sobre un personaje, abre su ficha; en una cacería, sobre la probabilidad de éxito, despliega de qué depende. Al terminar se lee la conclusión con sus efectos; Escape la cierra.

## Pestes, situaciones y leyendas

Son tres pestañas de la misma ventana: Ctrl+1 Situaciones, Ctrl+2 Leyendas y Ctrl+3 Pestes. Cada una dice su nombre al abrirse.

**Pestes** (P, o Ctrl+3 en Situaciones): Intro sobre una sección la pliega o la despliega; Intro sobre una peste abre su detalle y mueve la cámara; Retroceso o B vuelven a Pestes; Intro sobre una baronía o sobre el lugar del brote abre su vista; Mayús+V lee los niveles de infección. Al final está el médico personal: Intro abre su ficha, o su nombramiento si el puesto está vacante; Intro sobre una tarea la activa o la desactiva.

**Situaciones** (0): Alt+1 tus situaciones y Alt+2 las demás. Intro sobre una situación abre su ventana, con su fase, regiones y participantes; Ctrl+Intro muestra u oculta su atajo en la interfaz. Faltan catalizadores, fases futuras y detalles específicos de cada situación.

**Leyendas** (L): primero, la leyenda que impulsas o has elegido. Derecha pasa a la pestaña visible: Alt+1 leyendas del señorío (semillas, en formación, completadas y el cronista de la corte), Alt+2 lejanas y Alt+3 biblioteca. Intro sobre una sección la pliega; sobre una leyenda la elige y abre su crónica; Ctrl+Intro la elige y lleva la cámara a su zona. Intro sobre una semilla empieza la leyenda o dice qué falta. La crónica y la creación todavía no se leen.

## Lecciones del tutorial y mensajes

- Cuando oigas el aviso de una lección, pulsa **Ctrl+Mayús+T** para leerla. Arriba y Abajo recorren el texto y los botones. Intro pulsa el botón enfocado. **Ctrl+Intro** sobre Omitir lección la omite.
- Se conserva la instrucción original de CK3, incluso cuando pide hacer clic o pasar el cursor. La fila **Con el mod** explica cómo usar el teclado o indica qué acciones siguen requiriendo ratón. Si Siguiente está deshabilitado, Intro repite la instrucción y la pista cuando la hay.
- En los pasos que piden abrir una ayuda dentro de otra, pulsa **Intro en Continuar sin ratón** para avanzar al mismo paso que con el ratón.
- Escape devuelve el foco a la partida sin cerrar la lección. Cuando el tutorial muestre tu retrato, F1 abre tu ficha aunque las pestañas principales estén ocultas. **Ctrl+Mayús+T** vuelve a la lección.
- **M (juego)** abre Mensajes en su configuración. Pulsa **Ctrl+2** para leer los últimos 75 avisos y **Ctrl+1** para volver. Mayús+V lee cada tooltip.
- **Registro de mensajes**: **Derecha** e **Izquierda** recorren los enlaces del mensaje (personajes, títulos, posesiones, mercados, fes, ritos…) y sus retratos. **Intro** abre el enlace; una doctrina o un dogma abren tus Creencias personales en su pestaña; Escape cierra lo abierto y vuelve a él. Izquierda en el primero vuelve al mensaje.
- **Configuración de mensajes**: cada mensaje dice su nombre, su aspecto (registro, aviso, ventana o nunca) y si pausa el juego.
  - **Intro** sobre un mensaje marca o quita la pausa; sobre un grupo, lo pliega o despliega.
  - **Ctrl+Arriba** y **Ctrl+Abajo** van de grupo en grupo.
  - **Intro** en la búsqueda, la primera fila, permite escribir; Intro o Escape terminan.
  - **Ctrl+Intro** aplica los cambios y cierra, desde cualquier fila. Con **Escape** el juego pregunta antes de descartarlos.
  - **Izquierda** y **Derecha** sobre un mensaje cambian su aspecto. El valor nuevo se dice uno o dos segundos después.

## Menú de pausa (Escape)

- **Arriba y Abajo**: recorren el menú; lo bloqueado dice «no disponible» y Mayús+V dice por qué.
- **Intro**: abre Guardar partida, Cargar partida, Cambiar personaje, Salir de la partida o Configuración.
- **1, 2, 3 y 0 (juego)**: Guardar, Cargar, Cambiar personaje y Configuración; el mod dice lo que hacen.
- **Escape**: vuelve a la partida.

**Guardar**: Intro sobre el nombre empieza a escribirlo (se anuncia cada letra; Intro o Escape terminan). Mayús+V sobre una partida existente da sus datos. **Ctrl+Intro guarda.**

**Cargar**: Intro elige una partida o alterna «Mostrar partidas no válidas»; **Inicio y Fin** van a la primera partida y al último botón; Mayús+V lee los datos y los avisos de la partida; **Ctrl+Intro carga**.

**Cambiar personaje** (Intro o 3). Es el vestíbulo de «Elegir otro personaje», con la partida empezada:

- **Arriba y Abajo**: fecha, pestañas y ficha del personaje elegido. **Re Pág y Av Pág**: ficha, gobernantes sin tierras (con su pestaña), reglas y otros botones.
- **Intro**: cambia de pestaña, elige un gobernante sin tierras, abre las Reglas, elige un personaje al azar u observa.
- **G, Alt+V, Mayús+V y Alt+R**: como en «Elegir otro personaje». X y Z no cambian la dificultad, y las Reglas solo se leen: tras la última está Cerrar, y Escape las cierra desde cualquiera.
- **Ctrl+Intro**: sigue la partida con el personaje elegido.
- **Escape**: cierra la vista y vuelve a la partida con el personaje de antes.

**Salir de la partida** (también con Alt+F4): Intro marca o desmarca guardar antes de salir; **Ctrl+Intro** sobre «Salir al menú principal» o «Salir a escritorio»; Intro o Escape cancelan.

**Configuración**:

- **Arriba y Abajo**: recorren los ajustes. **Re Pág y Av Pág**: saltan de categoría. **Inicio y Fin**: primer y último ajuste.
- **Izquierda y Derecha**: cambian una lista de opciones o mueven un deslizador un paso (pulsa una vez por paso).
- **Ctrl+Espacio**: marca una casilla o pulsa «Reiniciar consejos reactivos».
- **1, 2 y 3 (juego)**: páginas Partida, Gráficos y Audio.
- **Alt+V** repite y **Mayús+V** lee la ayuda del ajuste.
- **Ctrl+Intro o Escape**: guardan y cierran; se oye «Configuración guardada».

## Teclas que el mod protege o cede

Para evitar acciones sin querer, el mod cambia algunas teclas del juego:

- **Escape** no cierra una propuesta sin responder (la rechazaría).
- **Supr** no hace nada en la categoría Diplomacia de Pistas (rechazaría la oferta).
- **J** no disuelve un ejército mientras el mod lo lee.
- **G** y **H** no hacen nada en «Buscar un vasallo» (crearían un noble y le darían el título al instante).
- **Intro** no empieza una partida nueva; se empieza con Ctrl+Intro. **Alt+C** tampoco.
- En el menú principal, **Intro** actúa sobre la opción que el mod te ha anunciado, no siempre sobre Continuar como en el juego.
- **Ctrl+Mayús+S** y **Ctrl+Mayús+T**, que en 1.21 son modos de mapa del juego, ceden ante acantonar y ante la lección del tutorial cuando estas están abiertas.
- Durante un evento, las teclas de la campaña quedan bloqueadas. **Imprimir pantalla** sigue funcionando.
