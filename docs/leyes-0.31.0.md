# Leyes de Mi señorío y ventana «Change law» (0.31.0 a 0.31.2)

Pedido del jugador (2 de enero de 2027), con una captura de «Your Realm», pestaña Laws: «Investiga terminar de hacer accesible la vista de leyes. Se debe mostrar todo lo que se ve en pantalla al lector de pantalla.»

## Qué faltaba

Comparado lo que se oía en la sesión `c6705380` con `window_my_realm.gui` y `window_change_law.gui` de CK3 1.21.2:

| En pantalla | Antes | Ahora |
| --- | --- | --- |
| Clic en Succession Law, Gender Law o Border Wars Policy | no abría nada | abre «Change law», que se lee entera |
| Número de cada casilla | no se leía | «Laws available: 0» |
| «Changing Laws within your Realm requires approval…» | solo con Mayús+V | una línea |
| Número de niveles de Autonomous Vassals | no se decía | «level 1 of 4» |
| Ventana «Change law» | sin lectura | hoja nueva |

**Causa de que Intro no abriera nada**: CK3 1.21 cambió el nombre de la ventana de `succession_law_change` a `law_change`. El mod usaba el antiguo y `error.log` decía «unknown game view». Ahora `check_engine_api.py` comprueba también que existe cada ventana que abre el mod.

## Pestaña Laws (F2, Ctrl+3)

- **Realm Laws**: «Autonomous Vassals, level 1 of 4. Enter: expand the levels.» Después, los votos de los vasallos poderosos y la frase de la ventana. Mayús+V sobre los votos explica qué es un vasallo poderoso.
- **Succession Laws**: «Succession Law: Confederate Partition. Laws available: 0. Enter: change.» Intro abre la ventana. Si no puedes cambiar la ley, Intro dice el motivo. El número sale con la condición del juego, `CanRulerChange`.
- **República**: el tipo de república no tiene niveles. Intro abre su ventana, como el botón del juego.

## Ventana «Change law»

Re Pág y Av Pág cambian de categoría. Escape vuelve a la pestaña Laws.

| Categoría | Contenido | Teclas |
| --- | --- | --- |
| **Laws** | las leyes que se pueden elegir, con los títulos de la ventana («Multiple Realm Heirs», «Elective succession»…); si está elegida, en vigor o no disponible, y su coste | Intro elige; Mayús+V lee los efectos y por qué no se puede |
| **Chosen law** | nombre, efectos, coste y «Change law» | Mayús+V sobre el coste, su desglose; sobre «Change law», el motivo |
| **Powerful Vassal Approval** | cada vasallo a favor y en contra, con edad, relación, opinión e iconos | Mayús+V, por qué aprueba o se opone; Intro, su ficha (cierra la ventana) |
| **Assembly**, **Proposed law** (repúblicas) | votos necesarios, quién aprueba, quién no; la ley propuesta, a cuál sustituye y el tiempo que queda | Intro vota; Ctrl+1 y Ctrl+2, las pestañas del juego |

**Ctrl+Intro cambia o propone la ley elegida desde cualquier línea.** El botón principal del juego respondía a Intro solo: se cede mientras la hoja tiene el foco, para que elegir una ley no la promulgue. Promulgar abre la confirmación del juego, que lee la hoja de diálogos.

En un clan, la ley depende de la unidad de la casa y no se cambia a mano: la ventana lo explica y dice la unidad.

## Detalles

- Módulo `law_change_sheet.py`, protocolo `AACCG1`, prefijo `aac_cg_`. Apertura por latido.
- El motivo de una ley no disponible es el tooltip de su botón, `GetCanEnactDescription` o `GetCanProposeDescription`.
- Los datos de una votación solo se leen si hay votación: sin ella su objeto no existe.
- `MyRealmWindow`: el botón del presupuesto del tesoro sale con `IsRealmTreasuryBudgetController`, la condición de CK3 1.21. Antes, con ser independiente.

## Cierre del juego al salir de la ventana (corregido en 0.31.1)

**Qué pasó.** Sesión `6d602051`: el jugador abrió la ventana tres veces. Las dos primeras, Escape volvió a la pestaña Laws. La tercera, CK3 se cerró un segundo después de Escape.

**Causa.** El volcado `ck3_20270102_091812` señala una lectura en la dirección 0x7 desde `aac_cg_first_law_selected`, con `GetSelectedLaw` en la pila. Al cerrarse, la ventana libera sus leyes y se desvanece; el ciclo de la hoja, de 0,2 s, seguía corriendo y leyó la ley elegida. Al cerrar Gender Laws ese mismo ciclo ya había dejado seis errores en `error.log` («no character», 4294967295): una pasada con datos sin dueño.

**Arreglo.** Tres capas en `law_change_sheet.py`:

1. Ningún ciclo que lata con la hoja quieta lee la ventana. Catorce condiciones pasan a variables (`FACTS`), que mantienen widgets con la condición nativa en su `visible` y un ciclo que solo escribe «yes» o vacío. La generación falla si el ciclo de trabajo vuelve a leer la ventana.
2. La apertura se registra en un widget que solo se ve hasta registrarla (`Sheet.claims_once`).
3. Escape y «Cancel» callan la hoja (`aac_cg_shut`) y el mismo `LawChangeWindow.Close` se pulsa 0,1 s después. Abrir otra ley vacía antes esa petición.

**Deducido, sin sonda**: durante el fundido CK3 no vuelve a evaluar los `visible`. Con una ley cambiada, la ventana se cierra sin pasar por la capa 3; la protegen la 1 y la 2.

## Revisión de 0.31.1 en partida (0.31.2)

Sesión `4d588648`: siete aperturas cerradas con Escape, sin que CK3 se cerrara. Una, con Escape a los 0,14 s de Intro, dejó un error «male_preference_law:requires_approve» en `error.log`: la toma del foco llegó después de Escape, vació `aac_cg_shut` y reanudó la hoja. En 0.31.2 esa variable la vacía la ventana siguiente al crearse. Además, el latido para al pedir el cierre, y la fila del tipo de república solo existe en una república (`GetActiveLawInGroupWithFlag('republican_type_law').IsValid`): sin ello, Abajo desde «Autonomous Vassals» tardaba 1,7 s.

## Sin lectura todavía

- La ventana del presupuesto del tesoro (`window_treasury_budget_change.gui`).
- El tamaño, la agudeza y el propósito de una compañía de mercaderes.
- En un clan, el icono de la etapa de unidad de cada ley. Cada ley lleva en su nombre el de su etapa («Friendly Succession»).
- En una asamblea, el icono de la aspiración de la casa de cada miembro y el botón de sus interacciones. Las interacciones se abren desde su ficha, con Mayús+Intro.

## Comprobado

- Pasan los módulos afectados, con 11 pruebas nuevas: 10 recorren la ventana como el jugador (leyes, motivos, Ctrl+Intro, vasallos, clan, asamblea y votación) y una detecta un nombre de ventana que el juego no conoce.
- `check_engine_api` sobre la generación instalada: 0/0/0 y 0 vistas desconocidas.
- En lo generado, los botones «Change law» y «Propose law» del juego ceden Intro.
- Instalada y lanzada, sesión `6d602051`: llega al menú principal con `error.log` vacío.
- No se pasaron la suite completa ni `tests/test-dev-install.ps1`.

0.31.1: pasan los módulos afectados, con 4 pruebas nuevas (una ejecuta todos los ciclos visibles con la ventana ya liberada), y `check_engine_api` da 0/0/0 y 0 vistas desconocidas. Instalada y lanzada, sesión `4d588648`: llega al menú principal con `error.log` vacío. No se pasaron la suite completa ni `tests/test-dev-install.ps1`.

0.31.2: pasan los módulos afectados, con 2 pruebas nuevas (Escape antes de tomar el foco y la fila de las repúblicas), y `check_engine_api` da 0/0/0 y 0 vistas desconocidas. Instalada y lanzada, sesión `4559d8a6`: pasó el menú principal y el jugador continuó su partida. No se pasaron la suite completa ni `tests/test-dev-install.ps1`.

0.31.2 en partida, misma sesión: 14 aperturas, dos de ellas hasta la ficha de un vasallo, sin cierres ni errores de leyes. Tras Escape, Mi señorío responde en 0,6 s; Abajo desde «Autonomous Vassals», en 0,86 s.

## Sin probar en partida

Ver [pruebas-pendientes.md](pruebas-pendientes.md). Las clases de la ventana (`DECLARABLE`) y que sea compatible con F2 debajo salen de leer la GUI, no de una sonda.
