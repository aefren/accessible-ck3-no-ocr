# Auditoría de la documentación de Accessible CK3 0.14.0

23 de diciembre de 2026 · Revisión de `f1979c7` y del ZIP local de la versión 0.14.0 experimental, generado con CK3 1.21.2.

**Las guías sirven para orientarse, pero contienen errores que pueden cambiar una partida.** Conviene corregir primero la selección de personaje, las acciones de Intro y el foco del mapa. Los mismos problemas aparecen en español e inglés. Este informe conserva la distinción entre lo que programó el mod, lo que comprueban las pruebas y lo que confirmó el jugador con lector.

## Correcciones prioritarias

### 1. Mayús+V puede cambiar con quién empiezas

[ATAJOS, líneas 65 y 79–83](../ATAJOS.md#pantalla-de-elección) y [KEYS, líneas 67 y 81–85](../KEYS.md#selection-screen) dan a entender que consultar al gobernante conserva la selección anterior. En la exploración geográfica lo afirman expresamente.

En las listas de destacados y de títulos, **Mayús+V solicita la selección del personaje y lee su información cuando CK3 la confirma**. Alt+V lo selecciona y abre la ficha. Si eliges a una persona y consultas a otra con Mayús+V, Ctrl+Intro puede empezar con la segunda. Antes de iniciar, vuelve a seleccionar a quien quieras usar. Esta advertencia se aplica a las listas, no al consultar un campo dentro de la ficha ya abierta.

Los dos atajos comparten la acción de selección en [destacados](../tools/bookmark_tooltip.py#L38) y [geografía](../tools/lobby_character.py#L47). Hay pruebas específicas para [destacados](../tests/test_focused_character_selection.py#L77) y [titulares](../tests/test_lobby_character.py#L101). El [inicio de campaña](../tools/campaign_start.py#L21) también admite Ctrl+Intro desde la ficha, sin tener que cerrarla antes.

Además, «cualquier gobernante del mapa» en ESTADO y STATUS es demasiado amplio. El [navegador](../tools/geography_inventory.py#L247) ofrece regiones y títulos de reino, ducado y condado. La selección requiere un título válido con titular y que CK3 permita jugar con él. Este recorrido no ofrece una lista general de personajes sin tierras.

**Escape depende del nivel.** La línea 84 de ATAJOS y la 86 de KEYS solo describen la salida al menú principal. Dentro del [navegador geográfico](../tools/geography_gui.py#L181), Escape retrocede un nivel como Retroceso. En la raíz cierra el navegador. Desde el vestíbulo sin el navegador abierto, Escape vuelve al menú principal. G regresa a la raíz, Inicio y Fin van a los extremos y Re Pág y Av Pág [saltan veinte posiciones](../tools/geography_table.py#L30).

### 2. Intro puede tener consecuencias inmediatas

[ATAJOS, línea 15](../ATAJOS.md#cómo-funciona) y [KEYS, línea 17](../KEYS.md#how-it-works) garantizan que Intro nunca hace nada irreversible. La propia sección de eventos contradice esa garantía.

**En una opción de evento habilitada, Intro la elige directamente.** También ejecuta acciones como [entrar en una facción o abandonarla](../tools/factions_sheet.py#L61), asignar una tarea de consejo o descartar un resumen de batalla. Ctrl+Intro es frecuente para confirmar, pero depende de la ventana y de la fila. Conviene advertir de las excepciones antes de enumerar los atajos comunes. Véanse [selección de evento](../tools/event_accessibility.py#L309) y [resumen de batalla](../tools/battle_summary_sheet.py#L380).

Las cuatro guías también generalizan el aviso de ventana sin lectura. El mod [detecta determinadas clases de ventana](../tools/campaign_sheets.py#L146) y, cuando [cede el foco](../tools/sheet_engine.py#L1390), el siguiente Intro puede actuar en la ventana nativa. El aviso y el cierre con Escape no están garantizados en cualquier pantalla. Conviene evitar pulsar Intro a ciegas tras ese aviso.

### 3. El condado de Alt+X persiste y es el destino de algunas tareas de F4

[ATAJOS, líneas 104–106](../ATAJOS.md#en-la-partida-teclas-generales) y [KEYS, líneas 106–108](../KEYS.md#in-the-campaign-general-keys) dicen que sin vista abierta se consulta la capital. **Escape conserva el último condado enfocado. Inicio devuelve el foco y la cámara a la capital, aunque quede abierta la vista del condado anterior.** Conviene comprobar el destino con Alt+X antes de asignar una tarea. Con la vista cerrada, Alt+X dos veces sin soltar Alt abre la del foco actual.

Los números ofrecen hasta diez posiciones. Puede haber huecos y zonas de mar que se anuncian pero no se abren. Un condado al otro lado de un estrecho sí se puede seleccionar. Esto afecta también a [ESTADO, línea 103](../ESTADO.md#en-la-partida-tiempo-mapa-y-avisos) y [STATUS, línea 105](../STATUS.md#in-the-campaign-time-map-and-notices). Hay [pruebas del mapa](../tests/test_province_navigation.py#L180) y [evidencia en partida](foco-provincia-0.5.3.md#comprobado-en-el-juego-16-de-octubre-de-2026).

[Consejo en las guías](../ATAJOS.md#consejo-corte-intriga-facciones-y-decisiones) generaliza la regla a todas las tareas de mapa. El [código de F4](../tools/council_sheet.py#L190) reconoce ocho tareas de condado, entre ellas Inventar derechos e Integrar título. Para las de corte que exigen mapa y las demás tareas de mapa no reconocidas, anuncia que siguen sin acceso. Las tareas sin mapa tienen su propio recorrido.

### 4. Guerra y elecciones cambian de acción según la pestaña

- [Guerra](../ATAJOS.md#guerra) y [War](../KEYS.md#war). Cuando no hay paz blanca, **Ctrl+2 muestra Imponer exigencias**. Se aplica tanto al [declarar guerra](../tools/declare_war_sheet.py#L202) como al [ver la guerra](../tools/war_overview_sheet.py#L95). Para ofrecer paz hay que abrir las condiciones con la pestaña correspondiente. Ctrl+Intro en Confirmar acepta la selección de cautivos y en Enviar remite las condiciones. Son [acciones distintas](../tools/war_overview_sheet.py#L215).
- Elecciones de título, líneas 331 de ATAJOS y 333 de KEYS. Ctrl+Intro nomina en Candidatos. En Electores abre la interacción para obligar a votar cuando el juego lo permite. Véanse las [acciones de candidato y elector](../tools/title_election_sheet.py#L29).

### 5. En F5 pueden desaparecer los controles de planificación

La descripción de Comercio en ATAJOS, línea 311, y KEYS, línea 313, hace esperar Crear, Editar y Eliminar en todos los casos. [La hoja de Comercio](../tools/trade_sheet.py#L64) oculta Crear y las acciones de edición y eliminación de rutas de distribución si CK3 impide planificar, como al automatizarlas. Eliminar exige además que el comando sea válido. Una fila visible pero deshabilitada es otro caso. Los encargos tienen reglas propias.

También hay [lectura de rutas de beneficio y encargos recibidos](../tools/trade_sheet.py#L85) cuando CK3 los ofrece. No hay base para dar por probada toda la experiencia del mercader. El [planificador](../tools/trade_planner_sheet.py#L160) reserva hasta 12 entradas para mercados del mapa. Esa cifra no es el máximo de paradas de una ruta.

## Funciones que faltan en las guías de teclas

Se comprobó su implementación. Las condiciones del juego siguen vigentes. La presencia de un botón en el código no acredita que se haya completado cada recorrido con lector.

- **Barra lateral.** Intro en el [menú de interacciones](../tools/interaction_menu_sheet.py#L97) fija o quita a la persona. Ctrl+Intro sobre un [personaje fijado](../tools/outliner_sheet.py#L109) lo quita de la barra.
- **Condado.** Intro en [Baronía sin posesión](../tools/county_sheet.py#L438) abre la elección de tipo. Mayús+V consulta el detalle y [Ctrl+Intro inicia la construcción](../tools/holding_type_sheet.py#L29) si es válida.
- **F3.** Intro cambia el refuerzo mensual. Ctrl+Intro en la fila correspondiente permite reclutar solo a los hombres de armas o [disolver todos los ejércitos](../tools/military_sheet.py#L96). El bloqueo de J en la vista individual sigue siendo correcto. En [Crear regimiento](../tools/maa_type_sheet.py), Intro elige un tipo y Ctrl+Intro lo crea. En [un regimiento](../tools/regiment_sheet.py#L39), Ctrl+Intro permite cambiar el tamaño, destruirlo o quitar el acantonamiento según la fila. En [Caballeros](../tools/knights_sheet.py#L43), cambia el permiso o abre el reclutamiento de un invitado.
- **F4.** Cuando CK3 lo ofrece, [Ctrl+3 abre el consejo del señor principal](../tools/council_sheet.py#L70).
- **F6.** En Prisión permanecen activas las [acciones colectivas](../tools/court_sheet.py#L52) del juego. Alt+1 pide rescate, Alt+2 corresponde a liberación y **Alt+3 a ejecución**. La primera fila las anuncia. Merecen figurar también en ambas guías por sus consecuencias.
- **Combate.** La lectura del enfrentamiento incluye [Ir allí y Cerrar](../tools/combat_sheet.py). Las órdenes de marcha por teclado y el control táctico siguen pendientes. Conviene distinguir estas acciones de navegación de las órdenes del ejército.

## Límites que conviene hacer explícitos

El manifiesto de la entrega contiene **ocho pestañas con lectura pendiente en seis ventanas**. Se identifican por las categorías terminadas en `_pending`, que producen el [aviso de lectura pendiente](../tools/sheet_engine.py#L654). Este recuento solo abarca pestañas completas.

| Ventana | Pestañas pendientes | Cobertura de las guías |
| --- | --- | --- |
| [Mensajes](../tools/messages_sheet.py#L34) | Configuración | Falta distinguirla del registro. M abre la ventana y Ctrl+2 permite leer los últimos 75 avisos. |
| [Ejército](../tools/military_sheet.py#L196) | Ejércitos provinciales | Falta el límite en F3. |
| [Intriga](../tools/intrigue_sheet.py#L93) | Títeres | Falta el límite en F7. Las conjuras, los anzuelos y los secretos sí se leen. |
| [Comercio](../tools/trade_sheet.py#L247) | Experiencia comercial | Lo indica la guía de teclas. |
| [Decisiones](../tools/decisions_sheet.py#L44) | Grandes proyectos | Figura entre los límites generales. |
| [Corte real](../tools/royal_court_sheet.py#L156) | Artefactos, Grandeza y Elementos visuales | Las guías lo indican. |

Otras limitaciones dentro de ventanas con lectura parcial también afectan a recorridos concretos.

- **Actividades.** El [planificador](../tools/activity_planner_sheet.py#L157) avisa que elegir varios destinos sigue sin lectura. Reserva [ocho posiciones](../tools/activity_planner_sheet.py#L52) para lugares del mapa. Conviene acotar la afirmación sobre elegir lugar y empezar una actividad a los recorridos compatibles.
- **Situaciones.** Se leen la fase actual, regiones y participantes. [Los catalizadores, las fases futuras y detalles propios de cada situación](../tools/situation_sheet.py#L63) siguen pendientes.
- **Interacciones.** La ventana común puede leer el título, artefacto o unidad de hombres de armas elegidos, pero [no permite elegir otro de esos objetivos](../tools/interaction_parts.py#L90). También avisa de que faltan [detalles de la conjura](../tools/interaction_parts.py#L157). El selector de monopolio existente sí tiene implementación.
- **Títulos.** Se pueden abrir [Historia del título y Buscar vasallo](../tools/title_sheet.py#L219), pero las ventanas de destino siguen sin lectura.

## Qué se ha probado realmente

- **Inglés.** [ESTADO, línea 36](../ESTADO.md#antes-de-empezar-requisitos-y-límites) y [STATUS, línea 38](../STATUS.md#before-you-start-requirements-and-limits) aún dicen que faltan Nueva partida y eventos en inglés. Hay [eventos de China confirmados por el jugador](situaciones-eventos-0.10.4.md#L65) y [reapertura del tutorial desde Nueva partida](tutorial-1.13.8.md#prueba-del-jugador) en inglés. Esto no confirma todos los escenarios ni la corrección de Japón.
- **CK3 1.21.2.** El aviso general de ESTADO y STATUS sigue describiendo la adaptación inicial como probada solo automáticamente. Posteriormente se confirmó en partida la [navegación del condado y la construcción, el mercado, el tamaño y la apertura de la cola vacía](vista-condado-1.13.1.md#L45). Falta verificar la cola con obras y la reserva. El título abierto con Intro sobre una baronía se observó en dos capitales. [Falta una baronía que no sea capital](vista-condado-1.13.1.md#L25).
- **Incursiones.** [La sesión de Ulster](incursion-1.13.2.md) muestra el aviso corregido, apertura, lectura y vuelta a Pistas. Es evidencia registrada. Falta confirmación del jugador sobre el recorrido, los desgloses corregidos y una incursión propia. No se deben dar las diez alertas por verificadas a partir de una.
- **Comercio.** El resumen todavía deja en duda la longitud de la ruta pese a la [lectura registrada en la segunda prueba](comercio-0.10.3.md#L117). También cita la [creación confirmada de Bohemia–Moravia](comercio-0.10.3.md#L156). Conviene separar ese resultado de la edición, otras modalidades y la validación de cada pulsación.
- **Tutorial.** Las cifras son correctas para 1.21.2. Hay indicaciones en 282 de 538 pasos y tres transiciones de ayudas anidadas. Algunas indicaciones explican una limitación. Los dos archivos de instrucciones del paquete deberían precisar que «Con el mod» solo aparece en determinados pasos. [La prueba de China](tutorial-1.13.8.md#prueba-del-jugador) llegó a Liege. Los tres recorridos completos siguen pendientes.
- **Compatibilidad y lector.** El paquete admite la serie 1.21.x. El parche de generación fue 1.21.2. Las guías distinguen correctamente NVDA de los lectores pendientes. [Prism](migracion-prism.md) envía voz y braille por separado. La lectura sobre una línea braille física sigue pendiente.

## Qué conviene conservar y qué quedó antiguo

El resumen de más de 70 paneles está respaldado por el [registro de campaña](../tools/campaign_sheets.py#L223). El ZIP contiene 79 entradas habilitadas, 74 fuera de la capa de pausa. El alcance general de la partida individual, la ausencia de OCR, la excepción del clic asistido para acantonar, la falta de órdenes de marcha manuales, los buscadores sin lectura y la imposibilidad de reordenar la cola por teclado concuerdan con lo revisado.

El [README](../README.md#en-español) separa el historial de la presentación actual. Sin embargo, el bloque posterior de [instalación de desarrollo](../README.md#usar-la-instalación-de-desarrollo) vuelve a afirmar que Intro solo funciona en Nueva partida y que faltan fichas, tutorial y filas de DLC. Conviene conservar las notas históricas fechadas y sustituir esas instrucciones por enlaces a las guías vigentes. [Instalación de desarrollo](instalacion-desarrollo.md) aún encabeza su estado actual con 0.9.1 y un fallo del instalador superado en las comprobaciones posteriores.

**Antes de compartir registros.** La línea 1163 del README afirma que no se registra texto escrito. Al [editar el nombre de una partida guardada](../companion/main.py#L33) con CK3 en primer plano, la compañera [genera eventos de eco con el carácter](../companion/keyboard_trace.py#L318) y [los escribe en el registro](../companion/main.py#L321). También registra [el texto enviado al lector](../companion/speech.py#L200). Las instrucciones de incidencias deberían recomendar revisar la copia de los registros antes de adjuntarla, incluidos nombres de partidas, texto anunciado y rutas del perfil. Esta observación se refiere al eco dentro del juego.

## Alcance de la verificación

Se contrastaron README, las dos parejas de guías, las instrucciones del paquete y las notas de 0.14.0 con el manifiesto, los módulos de las ventanas, pruebas y evidencias de sesiones. Los seis documentos del ZIP local coinciden byte a byte con el repositorio. README.txt y LEEME.txt coinciden con las plantillas tras sustituir las versiones y normalizar la codificación y los saltos de línea. Las 79 entradas coinciden por foco con el registro del código.

Pasaron **588 pruebas seleccionadas** de Python en cuatro ejecuciones de 469, 96, 17 y 6 casos. Se cubrieron, entre otras áreas, selección, tutorial, mapa, comercio, guerra, eventos, ventanas principales y eco de escritura. No se ejecutó la suite completa.

Además se hicieron dos comprobaciones en el evaluador de la interfaz. Con [GeographyGuiTests](../tests/test_geography.py#L211), dos Intro y tres Escape devolvieron sucesivamente a la región superior, la raíz y el vestíbulo. Con [TradeSheetTests](../tests/test_trade_sheet.py#L70), la misma ruta de distribución mostró Editar, Eliminar y Crear con `CanPlayerPlanTradeRoutes` activo y omitió las tres filas al desactivarlo.

La comprobación [check_docs](../tools/build_release.py#L131) pasó. Comprueba presencia y versiones, pero no contrasta el significado de las teclas ni el grado de validación de cada función. Para futuras entregas sería útil comparar la lista de pestañas pendientes del manifiesto con las dos guías y revisar explícitamente acciones que cambien la selección o ejecuten decisiones.

No se inició CK3 ni se modificaron el perfil, las guías de jugador o el paquete. La auditoría no acredita por sí sola nuevos recorridos con lector.
