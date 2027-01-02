# Accessible CK3 (No OCR): qué se puede hacer hoy y qué falta

Versión del mod: **0.15.0 experimental**. Versión del juego: **Crusader Kings III 1.21.x**. Estado revisado el 2 de enero de 2027.

Este documento quiere ser sincero: dice lo que el mod ya permite hacer con lector de pantalla, lo que todavía no se puede hacer y los fallos que se conocen. Las teclas de cada ventana están en [ATAJOS.md](ATAJOS.md). Versión en inglés: `STATUS.md`.

## Qué es

Accessible CK3 (No OCR) hace jugable Crusader Kings III con lector de pantalla y solo con el teclado. Lo desarrolla una persona ciega, que es también quien lo prueba.

Tiene dos partes:

- **El mod**: adapta las ventanas del juego para que se puedan recorrer con el teclado. Lee los textos, los tooltips y los botones reales del juego, y pulsa los mismos botones que pulsaría el ratón. No simplifica el juego ni decide por ti: conserva requisitos, costes, confirmaciones y probabilidades.
- **El programa acompañante**: se ejecuta junto al juego y envía al lector de pantalla lo que el mod le indica.

No usa OCR, ni reconocimiento de imágenes, ni inteligencia artificial durante la partida, ni conexión a internet. Tampoco usa el ratón, con dos excepciones, explicadas más abajo.

Más de 100 ventanas y paneles de la partida tienen lectura propia, además del menú principal, Nueva partida y el menú de pausa. El proyecto empezó el 23 de septiembre de 2026.

## Novedades desde la 0.14.0

Las teclas están en [ATAJOS.md](ATAJOS.md). Más abajo se indica, ventana por ventana, qué se ha probado en una partida y qué no.

- **Rapidez**: el mod responde antes, sobre todo al pulsar varias teclas seguidas, y las ventanas que has cerrado ya no frenan el juego.
- **Buscar personajes y títulos**: el buscador de personajes (C), con búsqueda por texto, orden y filtros, y Buscar título (V), que también te lleva al condado del título.
- **Mensajes (M)**: se lee la ventana entera. En el registro, Derecha e Izquierda recorren los enlaces y los retratos de cada mensaje e Intro los abre. En la configuración puedes elegir cómo te avisa el juego de cada mensaje y si pausa la partida.
- **Ficha de personaje (F1)**: el inventario, con el detalle y la historia de cada artefacto, y el linaje.
- **Mi señorío (F2) y los títulos**: la ventana «Cambiar ley», nombrar heredero, las jurisdicciones tributarias de los gobiernos de clan, la historia de un título, buscar un vasallo a quien concederlo, añadirle una ley de sucesión y cambiarle el nombre.
- **Vista de condado**: la opinión popular actual, la cultura, el rito y los modificadores en el Resumen, y los edificios adicionales y las casillas libres de cada distrito.
- **Corte (F6) y caballeros**: la pestaña Prisioneros completa, reclutar invitados, los galardones y los permisos de los caballeros.
- **Guerra**: los asedios, el resultado de una guerra y elegir el comandante de un ejército.
- **Interacciones, decisiones y conjuras**: conceder y revocar títulos, el chantaje, los puestos del consejo y de la corte, las decisiones que piden elegir algo, los agentes de una conjura y la propuesta de matrimonio que recibes, completa.
- **Actividades**: sus eventos, los invitados, tu intención y la ventana de una actividad en curso (Alt+A).
- **Situaciones, Leyendas y Pestes**: se leen como las muestra la ventana. Leyendas es nueva.
- **Fe**: convertirse a otra fe o a otro rito.
- **Cuando muere tu gobernante**: la ventana de sucesión.
- **Menú de pausa**: Cambiar personaje. Al cargar, cada partida dice si no admite logros o si puede cerrar el juego.
- **Teclas**: Inicio y Fin van al primer y al último elemento en todas las ventanas que lee el mod. Ctrl+Arriba y Ctrl+Abajo saltan de nombre a nombre en las listas largas de personajes.
- **Corregido**: el juego podía cerrarse al planear un festín o al recorrer un desglose desplegado, los eventos de una actividad no se podían responder y el mod a veces se quedaba mudo tras cargar desde el menú de pausa.

## Antes de empezar: requisitos y límites

- **Windows de 64 bits** y un **lector de pantalla**. La compañera usa Prism para detectar lectores como NVDA, ZDSR y JAWS. Abre solo el lector que quieras usar. El jugador confirmó la lectura en partida con NVDA. Falta probar esta versión con los demás lectores. Falta comprobar la salida en una línea braille física.
- **CK3 1.21.x de Steam.**
- **DLC**: el mod se desarrolla y se prueba con estos 13 DLC: The Royal Court, Tours and Tournaments, Roads to Power, All Under Heaven, Khans of the Steppe, The Northern Lords, The Fate of Iberia, Legacy of Persia, Friends and Foes, Wards and Wardens, Garments of the Holy Roman Empire, Fashion of the Abbasid Court y Elegance of the Empire. No se ha probado con Legends of the Dead, Silk & Silver, By God Alone, Coronations ni Wandering Nobles: el juego funciona con ellos, pero puede que el mod no lea las ventanas y los eventos que añaden. Los paquetes de atuendos, arte, edificios y música no cambian lo que lee el mod.
- **Arranca siempre con `start.bat`**, con el lector de pantalla ya abierto, y no desde Steam ni desde el lanzador de Paradox. Si no, el acompañante no se pone en marcha y no oirás nada.
- **Solo partidas de un jugador.** En multijugador el mod no hace nada.
- **Idioma.** Los textos originales se leen en el idioma de CK3. Los avisos e instrucciones propios del mod usan español si el juego está en español e inglés en los demás casos. El instalador usa inglés.
  Hasta la 0.14.0, la mayoría de las pruebas se hicieron con el juego en español. Desde entonces se hacen en inglés.
- **Ironman, logros y otros mods**: no se han comprobado y no se promete nada. El mod sustituye muchas ventanas del juego, así que es probable que choque con otros mods de interfaz.
- **Memoria**: en las mediciones del desarrollador, CK3 ocupa en partida unos 9 GB con el mod, frente a unos 8 GB sin él.
- **Las dos excepciones del ratón**: el juego solo permite acantonar hombres de armas con un clic en el mapa, y cambiar el aspecto de un mensaje con un clic en su lista. En esos casos, a petición tuya con el teclado, el acompañante hace ese clic sobre lo que has elegido, comprueba el resultado y te lo dice, también si falla. Después devuelve el puntero a su sitio.
- **Es experimental**: puede haber fallos y algún cierre del juego. Más abajo se explica qué registros ayudan a encontrarlos.

## Instalar, jugar y desinstalar

Lo normal es usar el paquete de una release: un zip con `install.bat`, `start.bat` y `uninstall.bat`. Lleva todo lo que necesita, así que no hay que instalar nada más. Su archivo `LEEME.txt` repite estos pasos.

1. Descomprime el zip en una carpeta tuya, por ejemplo en Documentos, y no dentro de la carpeta del juego. Conserva esa carpeta mientras uses el mod: `start.bat` y `uninstall.bat` la necesitan.
2. Cierra CK3 y ejecuta `install.bat`. Busca el juego en tus bibliotecas de Steam, comprueba que pertenece a la serie 1.21.x, copia el mod en la carpeta de mods del juego (dentro de Documentos) y lo activa. Tarda unos 20 segundos. Al terminar dice el resultado y espera a que pulses una tecla.
3. Para jugar, abre tu lector de pantalla y ejecuta `start.bat`. Arranca CK3 y el acompañante.
4. Para desinstalar, cierra CK3 y ejecuta `uninstall.bat`. Retira el mod y lo desactiva. Tus partidas y tus otros mods se conservan.

Los mensajes del instalador están en inglés, sea cual sea el idioma del juego o de Windows. Si algo falla, el instalador lo dice en una línea que empieza por «Error:». Los casos más probables:

- **CK3 está abierto** («Close CK3 before…»): hay que cerrarlo; el instalador no lo cierra.
- **Una versión del juego fuera de la serie 1.21.x** («This version of the mod is for CK3…»): dice para qué versión es el mod y cuál tienes, y no instala nada. Hay que esperar a una versión del mod para tu versión del juego.
- **Un archivo distinto en el parche exacto usado para generar el mod** («A file of your copy of CK3 is not the one the mod expects…»): lo nombra. Verifica la integridad de los archivos del juego en Steam y vuelve a probar.
- **El juego no está en una biblioteca de Steam** («CK3 was not found…»): indícale la carpeta. En el Explorador, con la carpeta del paquete abierta, pulsa Alt+D, escribe `cmd` y pulsa Intro; en la consola, escribe `install.bat -GameRoot "D:\Juegos\Crusader Kings III"` con tu ruta. `start.bat` admite la misma opción.

**Actualizar el mod**: descomprime el paquete nuevo en otra carpeta y ejecuta su `install.bat`, que sustituye a la versión anterior. Después puedes borrar la carpeta vieja.

Tras una actualización de CK3, `start.bat` acepta los demás parches de la serie 1.21.x. Los cambios del juego pueden afectar a la lectura o al teclado. Para otras series, como la 1.22.x, necesitas una actualización del mod.

**Desde el código fuente**, como el desarrollador, hace falta Python 3 (probado con 3.12) con numpy y Pillow. `dev_install.bat` genera el mod a partir de tu copia de CK3, porque el repositorio no lleva archivos del juego, y tarda unos dos minutos; si después no cambia nada del generador ni del juego, reutiliza el mod ya generado y solo lo copia, en unos 30 s. `dev_prepare.bat` lo genera sin instalarlo, también con el juego abierto. Después se usan `start.bat` (o `dev_start.bat`, que arranca el juego en modo depuración) y `dev_uninstall.bat`.

## Cómo se indica el estado de cada función

- **Probado**: el desarrollador lo ha usado en una partida con lector de pantalla y funcionó.
- **Probado en parte**: se probó lo principal; alguna acción concreta no se ha podido probar todavía (se indica cuál).
- **Sin confirmar** indica que la función está implementada pero falta confirmar su uso con lector. Un registro puede mostrar que se envió un anuncio sin acreditar que se oyera.

### Aviso sobre la versión 1.21 del juego

El paquete de la 0.15.0 se generó con CK3 1.21.2. El instalador y el arranque aceptan la serie 1.21.x. Otros parches pueden cambiar el funcionamiento de las ventanas.

Las primeras pruebas con lector se hicieron en CK3 1.20. Las de las últimas versiones, en 1.21.2: F1, Mi señorío, la vista de condado, la corte y los prisioneros, los caballeros, el matrimonio, declarar y ganar una guerra, los festines, Mensajes, los buscadores y Cambiar personaje, entre otras. La residencia no se ha revisado desde 1.20. Las pruebas anteriores de F3, nombres de hijos, tropas contratadas y comercio no cubren todos los cambios del parche.

### Qué oyes ante una ventana que el mod no lee

Si oyes «Ventana del juego sin lectura todavía», el juego puede recibir el siguiente Intro. Prueba Escape para volver. Algunas ventanas sin adaptar pueden abrirse sin aviso.

## Lo que ya se puede hacer

### Menú principal y partidas guardadas

- **Probado**: recorrer el menú principal por secciones: el menú, el Personaje de la semana, redes sociales, DLC y versión, con los tooltips del juego.
- **Probado**: Continuar la última partida.
- **Sin confirmar**: el aviso de que la partida no ha empezado a cargar 15 segundos después de pulsar Continuar.
- **Probado**: Cargar partida y Configuración desde el menú principal.
- Las demás opciones del menú (multijugador, logros, enciclopedia, créditos, cuenta) y los botones Empezar y Reglas de juego del Personaje de la semana **solo se leen**: el mod no deja activarlos todavía.

### Empezar una partida nueva

- **Probado**: leer y cerrar la bienvenida del tutorial. En 0.14.0 se probó volver a abrirla con Arriba e Intro desde el resumen de Nueva partida e iniciar el tutorial de China con Ctrl+Intro.
- **Probado**: elegir fecha, escenario y personaje destacado, con su ficha completa (rasgos, habilidades, linaje, historia, acompañantes) y los tooltips.
- **Corregido en 0.11.0, sin confirmar**: los personajes destacados de «A Never-Waning Moon» (Japón, 1066) decían «Colección incompleta o no disponible»; ahora se leen sus descripciones. Cada elemento dice ahora su nombre, si está seleccionado, la acción, la descripción y, al final, su posición («1 de 5»), para que la posición ya no corte la descripción. Ya no se dice «Disponible» (solo «No disponible» cuando lo está) y desaparece «Cargando colección»: al entrar en una sección se dice solo su nombre y al recargar la misma tras Intro no se dice nada.
- **Probado**. Puedes recorrer regiones, reinos, ducados y condados y elegir a un titular jugable. Mayús+V selecciona al titular al leerlo. No hay una lista general de personajes sin tierras.
- **Probado**: leer, cambiar y aplicar las Reglas de juego. Las categorías y los preajustes de reglas no están adaptados.
- **Probado**: consultar la lista de DLC (solo lectura, como en el juego).
- **Sin confirmar**: cambiar la dificultad y activar o desactivar Ironman.
- **Probado**: empezar la partida.

### En la partida: tiempo, mapa y avisos

- **Probado**: consultar la fecha, la velocidad y la pausa; los cambios de velocidad y de pausa se anuncian.
- **Probado**: el resumen de recursos: oro con su balance, prestigio y nivel de fama, piedad y nivel de devoción, renombre, soldados, límite de dominio y demás.
- **Probado**. El mapa permite avanzar de condado en condado, consultar cultura, rito y gobernante y volver a la capital. Alt+X conserva el último foco tras cerrar la vista. Hay hasta diez posiciones vecinas en sentido horario, incluidas zonas de mar de solo lectura. No hay cursor libre.
- **Probado**: Pistas y alertas, con una tercera categoría para las ofertas diplomáticas y los resultados de batallas. Se anuncian «Nueva pista», «Nueva alerta» y «Nuevo aviso diplomático».
- **Sin confirmar** (nuevo de 0.14.0): diez alertas que se leían como una clave técnica, como «action_being_raided_label», dicen ahora su nombre: te saquean, nombrar sucesor, autoridad nómada, ambición de la casa, rango de la república, propósito y tamaño de la compañía, huir a otro reino y los dos ataques de grandes proyectos, que leen el tooltip del juego. El registro de Ulster muestra el aviso de incursión corregido. Queda por confirmar el conjunto con lector.
- **Probado**: los avisos del juego que aparecen y desaparecen solos (los del centro de la pantalla y los del registro de mensajes) se leen al aparecer, y el Registro de mensajes guarda los últimos 75 para releerlos.
- **Probado en parte** (nuevo de 0.15.0): recorrer los enlaces y los retratos de un mensaje del registro con Derecha e Izquierda, y abrirlos con Intro. Se abren personajes, títulos, posesiones, culturas, casas, dinastías y artefactos. Lo no probado: abrir una posesión, una cultura, una dinastía y un artefacto.
- **Probado en parte** (nuevo de 0.15.0): abrir los enlaces de un mensaje a un mercado, una fe, un rito, una peste y una leyenda. El mercado se abre y se lee. Sin probar: volver de él con Escape y los demás. Una doctrina o un dogma abren tus Creencias personales en su pestaña, como en el juego. Un rito se abre si es el del mensaje, el tuyo o el principal de tu fe. Los enlaces a un bien comercial, una decisión, un lugar sagrado, una región o una situación se leen, pero no se abren; no se ha encontrado ningún mensaje que los use.
- **Probado en parte** (nuevo de 0.15.0): la Configuración de mensajes (M). La lectura de los grupos y de cada mensaje, con su aspecto y su pausa, funciona en partida. Cambiar el aspecto con Izquierda y Derecha también. Falta probar la búsqueda, marcar la pausa, restablecer y aplicar.
- **Probado**: la barra lateral: personajes fijados, ejércitos, posesiones, residencia y títulos.
- **Probado**: el menú de interacciones de cualquier persona, con sus categorías, su dificultad y el motivo de las no disponibles.
- **Probado en parte.** El mod lee las lecciones y los consejos. En CK3 1.21.2, 282 de los 538 pasos tienen una indicación de teclado o un aviso sobre una limitación. «Continuar sin ratón» aparece en los tres pasos de ayudas anidadas. El jugador confirmó la lectura en el tutorial de China. Queda por comprobar el recorrido completo de las tres modalidades. [Teclas del tutorial](ATAJOS.md#iniciar-el-tutorial).
- **Probado** (nuevo de 0.15.0): el buscador de personajes (C): búsqueda por texto, los 100 primeros personajes con sus datos, filtros, orden por habilidad y abrir la ficha de un personaje. «Ordenar por» se lee, pero solo se cambia con el ratón, y los filtros guardados no se leen.
- **Probado** (nuevo de 0.15.0): buscar un título por su nombre (V), abrirlo, volver a la lista e ir a su condado en el mapa.

### Eventos, propuestas y confirmaciones

- **Probado**: los eventos se leen enteros: título, descripción, opciones (también las no disponibles) y sus consecuencias. Puedes consultar a los protagonistas, con su opinión, y abrir su ficha. Funciona también con las cadenas de eventos y con el evento de celebrar corte.
- **Probado en parte** (corregido en 0.11.0): los eventos de una situación (el ciclo dinástico de China, la Iglesia cristiana, güelfos y gibelinos, la Gran Estepa). La descripción no se podía leer y ahora lee también el bloque de la situación tras la narración: en qué grupo estás, la era o fase con su explicación y tu movimiento. Además, cualquier evento con un enlace, formato o icono desconocido se lee en lugar de quedarse en silencio. Probado con el ciclo dinástico de China («Tension» y «Advancement»); las demás situaciones aún no se han probado.
- **Probado**: poner nombre a un hijo recién nacido, con las sugerencias del juego.
- **Probado**: las propuestas que te hace otro personaje (alianza, matrimonio, llamada a la guerra, unirte a una guerra…), con su carta, sus efectos y sus respuestas. **Escape ya no rechaza una propuesta por accidente.**
- **Probado en parte** (nuevo de 0.15.0): la propuesta de matrimonio que recibes, completa. Se leen la opinión y los iconos de los tres retratos, los hijos, la relación entre casas y el prestigio de cada uno. Falta probar la cifra de consanguinidad y una propuesta con rasgos congénitos o con alianza.
- **Probado**: las confirmaciones del juego («¿Seguro que quieres…?»).

### Personajes (F1)

- **Probado**: la ficha de cualquier personaje: identidad, opinión hacia ti con su desglose, rasgos, habilidades, fe y cultura, familia y personas clave con los iconos de su retrato (rehén, con ganchos, heredero…), señorío y recursos, títulos, derechos, diplomacia, modificadores y muertes, y ubicación (rumbo y número de condados desde tu capital).
- **Probado en parte**: las memorias del personaje. Se leen con su fecha. Lo no probado: invertir el orden y copiarlas al portapapeles.
- **Probado**: ir de una ficha a otra y volver a la anterior.
- **Probado**: las casillas libres de la familia: buscar cónyuge, buscar concubina, educar a un vástago, ofrecer un pupilo o una tutela.
- **Probado en parte**: el menú de vecinos del señorío: los gobernantes que rodean tu señorío, con su rumbo y sus soldados. Probados los vecinos por tierra. Está **sin confirmar** la lista por mar y el aviso de que están en guerra.
- **Sin confirmar**: la vista detallada de Diplomacia.
- **Probado en parte** (nuevo de 0.15.0): el inventario, propio y ajeno, y el detalle de un artefacto con su historia. Lo no probado: equipar, quitar y las acciones sobre un artefacto.
- **Probado** (nuevo de 0.15.0): el linaje, con un solo personaje jugado.
- **Probado en parte**: el estilo de vida y el enfoque de educación de un niño. Desbloquear un don funciona. Lo no probado: reiniciar los dones y elegir el enfoque de un niño.
- **Probado**: las guerras de un personaje, incluidas las ajenas, y la vista Ver guerra.
- **No se leen todavía**: las filas nuevas de la ficha en 1.21 (mercaderes, puestos comerciales, compañía).

### Casa y dinastía

- **Probado**: la casa y la dinastía, con sus miembros, legados (también desbloquearlos) e historia de las relaciones entre casas.
- **Sin confirmar**: la aspiración de casa, la unidad de la casa y las casas ajenas.
- **Probado** en 1.20: la residencia (mansión japonesa): edificios, mejoras y construcción. En 1.21 la ventana cambió y no se ha revisado.

### Tu señorío (F2) y el territorio

- **Probado** en 1.20: el resumen, el dominio y los ingresos de Mi señorío. En 1.21 el desarrollo pasó a ser prosperidad y el dominio se agrupa por mercados: también **probado**, con los desgloses de prosperidad, control y opinión popular, salvo los ingresos desplegados. **Probado** (nuevo de 0.15.0): cada mercado dice tu peaje, si es tuyo, y los bienes que le faltan.
- **Probado**: las leyes: leer cada grupo y promulgar una ley nueva, con su confirmación.
- **Probado en parte** (nuevo de 0.15.0): la ventana «Cambiar ley», para las leyes de sucesión, de género, de guerras fronterizas y provinciales. Da las leyes que se pueden elegir con sus efectos y su coste, y qué vasallos poderosos aprueban o se oponen. Abrirla, leerla, abrir la ficha de un vasallo y volver con Escape funciona. Lo no probado: cambiar una ley, las provinciales y, en las repúblicas, la asamblea y sus votaciones.
- **Probado en parte**: la sucesión y los súbditos (vasallos con sus contratos y su opinión). Lo no probado: las acciones sobre cada súbdito (dar directiva, liberar tributario, modificar contrato) y el kurultái.
- **Probado en parte**: la diarquía. Lo no probado: mover la balanza y terminar o afianzar la regencia.
- **Probado**: la vista de condado: datos, baronías, modificadores, posesión seleccionada y, en 1.21, distritos y construcción (elegir edificio, construir, mejorar, cancelar y poner en cola). **Probado** (nuevo de CK3 1.21.2): el tipo de distrito, «se podrá construir cuando puedas pagarlo» y lo que impide construir, con Mayús+V. **Probado** (nuevo de 0.15.0): los edificios adicionales y las casillas libres de cada distrito en la lista. **Fallo conocido**: la primera vez que se llega a un edificio o distrito posible puede faltar «no puedes pagarlo»; Mayús+V sí dice el oro que falta.
- **Probado en parte** (corregido en 0.15.0): la vista de condado decía como opinión popular actual el valor hacia el que tiende. Ahora dice los dos. La cultura, el rito y los modificadores pasan al Resumen. Nuevo en la misma vista: el tiempo que les queda a los modificadores, los efectos del nivel de opinión, control y prosperidad, y los desgloses del valor base, de cada bien producido y del botín. Probadas las dos opiniones, la cultura, el rito y los modificadores. El desglose del impuesto sigue sin leerse.
- **Probado** (nuevo de 0.14.0): en la vista de condado, el tamaño del asentamiento y el mercado de la posesión (Intro abre la ventana del mercado), la producción del condado y las necesidades del mercado sin cubrir de tus posesiones, e Intro sobre el nombre de la baronía, que en las capitales probadas abrió el título del condado (antes, Intro sobre la posesión seleccionada no hacía nada). **Sin confirmar**: el título que abre otra baronía, el camino de la posesión (la probada no tenía) y la **cola de construcción** (coma) con obras: obras activas y en cola, cancelarlas con Ctrl+Intro y la reserva. Abrirla sin obras está probado. Reordenar la cola necesita el ratón.
- **Probado**: la vista de un título (ducado, reino, imperio): titular, vasallos, sucesión y pretendientes.
- **Probado en parte**: las acciones sobre un título. Crear un ducado, partiendo de Pistas, funciona, con la confirmación del juego. Lo no probado: usurpar, destruir y hacer primario.
- **Probado en parte** (nuevo de 0.15.0): personalizar un título. La ventana se lee. Lo no probado: cambiar el nombre y el adjetivo. El escudo y el color del mapa no se pueden cambiar.
- **Probado en parte** (nuevo de 0.15.0): nombrar heredero desde Sucesión de Mi señorío. Se oye que no está disponible y el motivo. Lo no probado: la ventana para elegirlo.
- **Probado en parte** (nuevo de 0.15.0): la historia de un título. Se leen los cambios de titular. Escape vuelve a la vista del título. Lo no probado: abrir la ficha de un titular con Intro.
- **Probado en parte** (nuevo de 0.15.0): buscar un vasallo a quien conceder un título. Desde la vista de condado, la lista se lee, Intro abre la concesión y Escape vuelve. Lo no probado: abrirla desde la vista del título y crear un noble a quien dárselo.
- **Sin confirmar** (nuevo de 0.15.0): añadir una ley de sucesión a un título.
- **Sin confirmar** (nuevo de 0.15.0): las jurisdicciones tributarias de los gobiernos de clan: nombrar, sustituir y despedir recaudadores, cambiar el decreto fiscal y repartir los contribuyentes.
- **Probado en parte**. Ocho tareas de condado del consejo, como Inventar derechos o Integrar título, usan el condado enfocado. Compruébalo con Alt+X antes de asignarlas. Inventar derechos está probado. Las tareas de corte que requieren mapa y otras tareas de mapa no reconocidas siguen sin acceso.
- **Probado en parte**: transferir un vasallo, las elecciones de un título y el pacto de vasallaje, abiertos desde Pistas. Se leen, pero no se ha probado cada envío.

### Ejército y guerra

- **Probado**: el ejército (F3): soldados, levas, hombres de armas, regimientos, caballeros, mercenarios y órdenes militares; reclutar ejércitos; contratar mercenarios.
- **Probado en parte** (nuevo de 0.15.0): los galardones y los permisos de los caballeros. Crear un galardón, leer su ventana y cambiar los permisos funciona. Lo no probado: añadir un atributo a un galardón, cambiarle el nombre, su historia y retirarlo. Los filtros Casa y Vasallos de los permisos se leen, pero no se pueden cambiar.
- **Probado**: acantonar hombres de armas en una baronía de tu dominio, sabiendo lo que gana el regimiento en cada una (con el clic de mapa explicado arriba).
- **Sin confirmar**: los ejércitos automáticos: activarlos y sus ajustes.
- **Probado**: la ventana de un ejército seleccionado y la de un combate en curso, con lectura de datos: estado, desgaste, suministros, comandante, tropas, fase, ventaja, terreno… En combate, Intro permite ir allí o cerrar. Las teclas del juego para unir, dividir o detener ejércitos siguen funcionando; que el mod las anuncie está **sin confirmar**.
- **Incursiones**. El registro de Ulster muestra que Intro sobre la alerta abrió la ventana y que se recorrieron tiempo, progreso, incursor, defensor, tropas, guarnición, posesión, botín, fuerte y terreno. Escape volvió a Pistas. **Sin confirmar** con lector el desglose del botín, los efectos del terreno, las fichas, la selección de la posesión, Ir allí, Cerrar y las incursiones propias.
- **Probado**: declarar guerra (casus belli, objetivos, costes) y la lista de tus guerras.
- **Probado en parte**: la paz desde Ver guerra. Se leen las condiciones de la paz blanca y de exigir tus demandas, y exigirlas terminó la guerra. Lo no probado: rendirse, ofrecer la paz blanca, elegir rehenes y los aliados del atacante. Al declarar guerra se oye por qué no está disponible («Ningún casus belli elegido»).
- **Probado**: llamar a la guerra a un aliado, que aceptó y se unió. **Sin confirmar**: intervenir en una guerra ajena.
- **Probado en parte**: el resumen de una batalla terminada.
- **Probado** (nuevo de 0.15.0), con una victoria: el resultado de una guerra: quién ganó, las bajas de cada bando y lo que se gana y se pierde.
- **Probado en parte** (nuevo de 0.15.0): la ventana de un asedio. Se leyeron el tiempo restante, el progreso y los dos bandos. **Sin confirmar**: armas de asedio, suministros, enfermedad, murallas, botín y asaltar.
- **Sin confirmar** (nuevo de 0.15.0): elegir o quitar el comandante de un ejército.

### Consejo, corte, intriga, facciones y decisiones

- **Probado**: el consejo (F4): cada puesto con su consejero, opinión y habilidad; nombrar y cambiar consejeros; elegir sus tareas.
- **Probado**: la corte (F6): cortesanos, presos y puestos de la corte (nombrar y sus tareas). Los botones para invitar campeones o pretendientes se leen.
- **Probado**: el comercio (F5), desde el lado del gobernante: tus rutas con sus bienes, editarlas y eliminarlas, las rutas por encargo, tus mercados con sus necesidades sin cubrir y tus posesiones, y los mercaderes clientes (encargar una ruta con Ctrl+Intro). Como en el juego, F5 no se abre con un personaje sin tierras, salvo que sea mercader. **Sin confirmar** (nuevo de CK3 1.21.2): activar y desactivar las rutas automáticas con Intro. En modo de beneficio también se han implementado las rutas de beneficio y los encargos recibidos. La automatización puede ocultar los controles de planificación.
- **Probado**: la ventana del encargo (mercado, bienes por categoría con su balance, opciones, efectos, respuesta, coste y envío con Ctrl+Intro). En la misma ventana, las opciones del monopolio y el nivel de peaje aún no se leen.
- **Probado en parte**. Se leyeron el mercado, sus peajes, bienes, necesidades y vendedores. En el planificador se oyeron la longitud, las paradas, la capacidad y el beneficio. El jugador confirmó añadir mercados sin ratón y crear la ruta Bohemia–Moravia. La lista admite hasta 12 mercados del mapa. **Sin confirmar** los motivos de pestañas deshabilitadas, compradores, mejores comercios, quitar paradas, bienes recomendados, confirmar cambios de edición y Resultados de la ruta.
- **Probado**: cada cortesano o invitado en tres líneas: identidad, habilidades, y casa y rasgos.
- **Probado en parte** (nuevo de 0.15.0): reclutar a un invitado con Ctrl+Intro, el título al que tiene derecho, cuántos hay en la corte y el número de puestos. Lo no probado: «plebeyo» en quien no tiene casa, el criterio de orden, y ordenar y filtrar cortesanos.
- **Probado en parte** (nuevo de 0.15.0): la pestaña Prisioneros completa. Se leen cada prisionero con su opinión, sus botones con su disponibilidad y su motivo, y las acciones masivas. Ejecutar o liberar a un prisionero abre antes una ventana con los efectos, y liberar funciona. Lo no probado: rescatar, las interacciones de prisión, hacer una acción masiva y, con más de cuatro prisioneros, sus habilidades, casa, rasgos, orden y filtros.
- **Probado** (nuevo de 0.15.0): el desglose de los ingresos y los gastos del oro (Alt+Z y Mayús+V). Alt+Z puede decir una unidad de más; el desglose da la cifra de la pantalla.
- **Probado**: la intriga (F7): conjuras, anzuelos y secretos.
- **Sin confirmar** (nuevo de 0.15.0): los puestos de agente de cada conjura tuya: ver quién los ocupa y qué aporta, invitar a alguien, retirarlo y activar la invitación automática.
- **Probado**: las facciones (F8): unirse, abandonar, presentar exigencias y crear una facción.
- **Probado en parte**: las decisiones (F9) y su detalle, también las que tienen opciones, como Aislar capital. Falta probar elegir una opción y tomar la decisión.
- **Sin confirmar** (nuevo de 0.15.0): las decisiones que piden elegir un personaje, un condado, un rito, un dogma, un lugar sagrado, una ruta comercial, un mercado, un artefacto, un edificio, una categoría de bienes o un monopolio.
- **Probado**: la corte real: encabezado, pestañas, Salón del Trono y celebrar corte.
- **Probado**: casi todas las interacciones con otros personajes (pedir alianza, invitar a la corte, acusar, conjuras…) con su respuesta prevista, su coste y sus efectos. **Sin confirmar** (nuevo de CK3 1.21.2): elegir un monopolio comercial existente en la ventana de una interacción, por ejemplo para romperlo.
- **Sin confirmar** (nuevo de 0.15.0): elegir otro título, artefacto, distrito o unidad de hombres de armas en la ventana de una interacción.
- **Probado en parte** (nuevo de 0.15.0): conceder un puesto de la corte. Se leen los puestos con la aptitud y el salario, y Escape sale. Lo no probado: elegir uno y enviarlo.
- **Probado** (nuevo de 0.15.0): conceder un título. Un condado pasó a un hijo, que quedó como vasallo.
- **Sin confirmar** (nuevo de 0.15.0): revocar un título, chantajear o exponer un secreto, y pedir un puesto en el consejo o en la corte.
- **Probado**: concertar matrimonio: los candidatos, ordenar y filtrar, y enviar la propuesta.
- **Probado en parte**: el detalle completo al concertar un matrimonio. Se leen la descendencia, los rasgos congénitos y si no habrá alianza. Lo no probado: las alianzas con su fuerza militar.

### Sucesión, cuando muere tu gobernante

- **Sin confirmar** (nuevo de 0.15.0): la ventana de sucesión. Dice qué ha pasado, cuánto jugaste con el personaje y quién es tu heredero, con los títulos heredados, los perdidos y tu linaje. Permite continuar con el heredero o elegir otro destino. Sin heredero, permite elegir otro personaje, observar o salir. Si a la vez hay un evento abierto, se lee primero el evento.

### Religión y cultura

- **Probado**: la vista de la fe y la de la cultura: doctrinas, preceptos, virtudes y pecados, lugares sagrados, tradiciones, eras e innovaciones.
- **Sin confirmar** (nuevo de 0.15.0): convertirse a otra fe o a otro rito, con su coste y los vasallos que te seguirían.
- **Probado en parte**: crear o reformar un rito. Falta crear uno de verdad, porque hace falta mucha piedad.
- **Sin confirmar**: divergir de la cultura.
- **Probado en parte**: las creencias personales: adoptar y cambiar un dogma. Lo no probado: rechazar un dogma y la pestaña Doctrinas.

### Actividades, situaciones, leyendas y pestes

- **Probado**: la lista de actividades, el detalle de cada una y el planificador: tipo, un destino (hasta ocho lugares en la lista) y opciones, hasta empezarla.
- **Sin confirmar**: responder a una invitación a una actividad.
- **Probado** (corregido en 0.15.0): planear un festín y empezarlo. Antes, CK3 podía cerrarse al abrir el planificador.
- **Probado en parte** (corregido en 0.15.0): los eventos que salen durante una actividad (festín, cacería, gira, torneo, boda, funeral, carrera de carros…). Antes pausaban la partida y no se podían responder. En un festín se leen el título, la descripción, los protagonistas y las opciones, y se respondieron seis eventos hasta el final. Lo no probado: los eventos de las demás actividades.
- **Sin confirmar** (nuevo de 0.15.0): la ventana de una actividad en curso (Alt+A): estado, tiempo, fases, personajes, invitados, registro y conclusión con sus efectos; elegir o cambiar la intención; y la probabilidad de éxito y las recompensas de una cacería. No se leen las piezas propias de otras actividades, como torneos, giras o peregrinaciones, ni el progreso de una gran cacería nómada.
- **Sin confirmar** (nuevo de 0.15.0): los invitados al planificar una actividad: incluir o excluir categorías, elegir a los invitados de honor y saber quién aceptará y cuánto tarda en llegar.
- **Probado**. Se leen las situaciones en curso, fase actual, regiones y participantes. Faltan los catalizadores, las fases futuras y detalles propios de cada situación.
- **Probado** (nuevo de 0.15.0): Situaciones separa las tuyas de las demás, como la ventana. **Sin confirmar**: Ctrl+Intro muestra u oculta el atajo de cada una.
- **Probado**: las pestes del señorío, cercanas y mundiales, con el detalle de cada brote y su nivel de infección.
- **Probado** (nuevo de 0.15.0): el médico personal al pie de Pestes, con su aptitud y sus tareas, y el lugar del brote como enlace a su baronía.
- **Probado** (nuevo de 0.15.0): Leyendas (L o Ctrl+2) sin ninguna leyenda. **Sin confirmar**: una leyenda de verdad, las lejanas, la biblioteca y el cronista de la corte, que solo existe con el DLC Legends of the Dead. Falta la crónica, donde se impulsa, mejora y completa una leyenda, y la ventana de creación.

### Menú de pausa

- **Probado**: el menú de pausa, guardar partida (escribiendo el nombre) y salir al menú o al escritorio.
- **Probado** (corregido en 0.15.0): cargar partida desde el menú de pausa. Antes el mod se quedaba mudo algunas veces después de cargar. Si vuelve a pasar, sal al menú principal y carga desde allí.
- **Probado** (nuevo de 0.15.0): Cambiar personaje. Antes la vista callaba y ni Escape respondía. Probado: abrirla, elegir a otro gobernante en las regiones (G y Alt+V) o al azar, recorrer la lista de gobernantes sin tierras, seguir la partida con uno de ellos o con el elegido al azar (Ctrl+Intro) y volver sin cambiar (Escape). También las reglas (Alt+R), que con la partida empezada solo se leen, como en el juego. Sin probar: observar y seguir con alguien elegido en las regiones. Crear un gobernante, abrir para multijugador y el filtro de la lista solo se leen.
- **Probado**: Configuración. Las listas de idioma, modo de pantalla, resolución, monitor y tarjeta gráfica solo se leen; la escala de la interfaz y de renderizado, también. Los deslizadores (volúmenes y retardos) se cambian de paso en paso.

## Lo que todavía no se puede hacer

Estas son las principales limitaciones de esta versión.

1. **Mover ejércitos.** El mod no permite dar órdenes de marcha por teclado. Para los desplazamientos en guerra puedes usar los ejércitos automáticos. Los atajos originales para unir, dividir o detener siguen activos cuando el juego lo permite. Falta un recorrido accesible para seleccionar varios ejércitos y reorganizarlos.
2. **Buscar en el mapa.** Los modos de mapa no se leen. Para llegar a un lugar puedes buscar su título (V), avanzar de vecino en vecino o abrirlo desde una ficha, una pista o tu señorío.
3. **Ventanas grandes sin lectura**: libro de cuentas (Mayús+F1), administración del gobierno (Alt+F1), enciclopedia (F10), crónica y creación de una leyenda, árbol dinástico, colegio cardenalicio (Alt+G), gran guerra santa, grandes proyectos, viajes, la ventana propia de una lucha, confederaciones, Ruta de la Seda y puntos de reunión.
4. **Interacciones con ventana propia**: conceder nombramientos, convertir en concubina, comenzar una facción de pretendiente y migrar. En la ventana común falta leer detalles de la conjura.
5. **Algunas decisiones con ventana propia**: crear una orden sagrada, revocar el arriendo de una orden, y las que piden elegir un reino o un condado o una baronía de un título de tu señorío. La lista para elegir no se lee y el mod no avisa de ello.
6. **Tesoro**: cambiar el presupuesto del tesoro.
7. **Fe y cultura**: hibridar o reformar una cultura, comparar fes, los santos, y elegir el nombre, el icono o el color de un rito o una cultura nuevos.
8. **Corte real y artefactos**: las pestañas Grandeza, Artefactos y Elementos visuales dicen «Lectura pendiente». No se puede colocar un artefacto en la corte, repararlo, reforjarlo, cambiarle el nombre ni consagrarlo.
9. **Corte**: el puesto de consejo del cónyuge, que en 1.21 aparece en la lista de puestos, no se lee; por eso los puestos ya no dicen «1 de N».
10. **Actividades**: la selección de varios destinos y el panel de viaje del planificador. La lista de lugares tiene los que el juego marca en el mapa; los demás solo se eligen con el ratón.
11. **Ejército**: los cambios de fase y el final de un combate no se anuncian solos; hay que recorrer la ventana.
12. **Otros**: el diseñador de gobernantes, personalizar el retrato, multijugador, las categorías y preajustes de reglas, Empezar y Reglas de juego desde el Personaje de la semana, y los títulos eclesiásticos, órdenes sagradas y compañías de mercenarios en la vista de título.
13. **Mensajes (M)**: escribirse un mensaje personalizado (N) no tiene lectura.
14. **Pestañas y ventanas sin lectura**. Ejércitos provinciales (F3), Títeres (F7) y Experiencia comercial (F5).

## Fallos conocidos

Fallos registrados en el diario de desarrollo que siguen sin corregir:

- **Pestes**: tras cerrarla con Escape, la ventana vuelve a abrirse sola unos dos segundos después. En las últimas pruebas no pasó.
- **Pistas**: al cerrar con Escape una vista de título abierta desde Pistas, a veces se oye «Ventana del juego sin lectura» sin que haya ninguna, y el Escape siguiente cierra Pistas.
- **Pistas en silencio**: si desaparece la pista enfocada, por ejemplo tras encargar desde ella una ruta comercial, las flechas no dicen nada. Pulsa Escape y después Tab.
- **Buscar título**: si abres desde ahí la ficha de un personaje y pulsas Intro sobre su ubicación, el condado se abre, pero sigues oyendo el buscador. Pulsa Escape para cerrarlo.
- **Menú de interacciones**: Retroceso cambia en silencio el personaje de la ficha que hay debajo.
- **Barra lateral (Ctrl+Mayús+Q)**: no responde desde una ficha ni desde la lista de guerras. Ciérralas antes.
- **Ubicación en F1**: si abriste la ficha desde la barra lateral, Ctrl+Intro mueve la cámara, pero «Cámara en» solo se dice al cerrar la barra.
- **No disponible sin decirlo**: la fila de un invitado en Caballeros no dice si se le puede reclutar, y al ofrecer vasallaje la exención religiosa se lee como si siempre se pudiera elegir.
- **Distritos**: las casillas libres que dice la lista pueden no coincidir con las que hay dentro del distrito.
- **Salir de la partida**: con un evento abierto debajo, la confirmación no responde a las flechas.
- **Textos del juego**: desde 0.11.0 el mod ya no deja sin leer un texto por un enlace, un formato o un icono que no conoce, ni en los eventos ni en Nueva partida, los menús, las hojas, las provincias o el reloj: los retira como lo hace el juego y dice el icono por su nombre interno (en inglés, por ejemplo «Imperial grace»), y anota lo nuevo en su registro. Antes, cada tipo nuevo dejaba el texto sin leer y, si era una opción de un evento, Intro no la elegía. Todavía puede salir «No se pudo leer este elemento del evento» si el propio juego no consigue completar un texto.
- **Construcción**: «Obra en cola» puede anunciarse aunque la obra no se haya puesto en cola. La primera vez que se abre la construcción a veces falta una lectura, y la primera pasada por los distritos posibles puede no decir «no puedes pagarlo».
- **Concertar matrimonio**: la fila de fe y alianza posible tarda unos 3 segundos en leerse (el retraso viene del juego).
- **Configuración**: si mantienes pulsada Izquierda o Derecha en un deslizador, suena muchas veces, pero el valor solo avanza un paso cada pocos segundos. Pulsa una vez por paso.
- **Cifras**: desde 0.15.0, las que tienen un decimal se cortan como en la pantalla. Confirmado en Mi señorío; en las demás ventanas, sin comparar todavía. En Comercio y en algunos números enteros aún puede haber una diferencia mínima.
- **Desgloses**: al desplegar uno se leen sus filas principales, pero no las que hay dentro de cada una. Leerlas podía cerrar el juego, así que se quitaron en 0.15.0.
- **Traducción del juego**: en el desglose de la opinión, la relación de casa se oye sin su nivel. Es un fallo de la traducción española de CK3, que también se ve en pantalla.

## Si algo falla

Los registros se vacían cada vez que arrancas con `start.bat`, así que guárdalos antes de volver a jugar. Están en la carpeta de CK3 dentro de Documentos (`Documentos\Paradox Interactive\Crusader Kings III`):

- `aac-dev-logs\current\reader.jsonl`: lo que el acompañante recibió y lo que dijo.
- `logs\debug.log` y `logs\error.log`: los registros del juego.
- `crashes\`: si el juego se cerró de golpe, la carpeta del cierre.

Los fallos se informan en las issues del proyecto en GitHub: https://github.com/aefren/accessible-ck3-no-ocr/issues (hace falta una cuenta gratuita de GitHub). Se puede escribir en español. Ayuda mucho decir qué ventana tenías abierta, qué tecla pulsaste y qué oíste, y adjuntar los registros. Antes de adjuntar registros, revisa la copia y oculta los datos personales. Pueden aparecer rutas con tu usuario de Windows, el texto enviado al lector y los caracteres escritos al nombrar una partida guardada.
