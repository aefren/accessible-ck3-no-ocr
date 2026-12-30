# Festín y cacería completos: 0.23.0

Pedido del jugador: poder hacer enteras las actividades que más apetecen al empezar. Un festín cuesta desde 25 de oro. Se podía planear, empezar y responder sus eventos, pero no elegir la intención ni leer la ventana de la actividad.

## Uso

**Actividad en curso** (Alt+A, o Intro sobre ella en Mayús+F9). El juego también la abre con cada evento: primero se lee el evento y, al responderlo, la ventana.

- Qué haces ahora, cuánto falta, fases, última acción y días hasta la siguiente.
- **Tu intención**: Intro la cambia.
- **Lugar**: Intro mueve la cámara.
- **Personajes en la escena**: Intro abre su ficha.
- **Lista de invitados** y **Registro**: Intro los abre; Escape vuelve.
- **Cacería**: probabilidad de éxito; Intro despliega de qué depende.

**Conclusión**: se anuncia al llegar. Dice el texto final, los efectos, los artefactos y rasgos ganados y si lograste tu intención. Escape, o Intro sobre «Terminar», la cierra.

**Intención** (desde el planificador o la actividad): Intro elige una; Mayús+V lee qué hace. Si pide un objetivo, Intro sobre «Objetivo» abre la lista, con filtros en Ctrl+2. **Ctrl+Intro confirma**. Escape sale sin cambiar nada.

**Planificador**: cada lugar dice si es tu capital y si estás allí.

## Cómo está hecho

Tres hojas nuevas:

- `activity_ongoing_sheet.py`: `AACAO1`, prefijo `aac_ao_`.
- `activity_intent_sheet.py`: `AACII1`, prefijo `aac_ii_`.
- `activity_log_sheet.py`: `AACLO1`, prefijo `aac_lo_`.

**Evento y hoja comparten ventana.** Un latido copia `ActivityWindow.HasActiveEvent` en `aac_ao_event`. Mientras vale «yes», la hoja se considera cerrada y no toma el foco. `_show` la pone a «yes» hasta el primer latido, para que la hoja no hable antes que el evento.

**Conclusión.** `Activity.IsComplete` forma parte de la identidad de la hoja: al terminar cuenta como otra vista y se anuncia.

**Escape.** Cerraría a la vez la intención, los invitados o el registro y la ventana de debajo. El cierre de la actividad y los dos del planificador ceden mientras hay una de ellas abierta.

**Intro.** Solo se ceden los botones «Terminar» y «Confirmar», que heredan Intro. También las teclas numéricas de las intenciones, que elegirían sin decirlo.

**Desglose de la cacería.** Es un valor de guion que solo existe en una cacería: sus widgets no se crean en otra actividad. El modelo se escribe completo. Dentro de una fila, `ValueBreakdown` es la propia fila, y pedirle el tamaño de la lista hacía saltar filas.

**Orden.** La actividad puede quedarse abierta mucho tiempo, así que va detrás de las ventanas que se abren con una tecla. Actividades (Mayús+F9) baja detrás de ella.

## El lugar donde estás

Se creía que faltaba en la lista (0.7.16). Era un error: en la captura de aquella cacería (sesión `e4ed6c98` de Claude), Ráth Bhoth es la provincia bajo el ratón y no tiene marca. Las seis marcas del mapa se leían.

El juego marca los mejores lugares (`max_province_icons`: cinco en festín y cacería). En aquella captura había seis; no se sabe por qué entra el sexto. Los demás solo se pueden elegir con un clic en el mapa.

## Generación más rápida

Cada hoja volvía a analizar el HUD entero, de varios MB, dos veces. `main_tab_sheet.insert_in_meta_info` analiza solo lo insertado. La salida es idéntica byte a byte a la del método anterior, con la misma sesión. `dev_install.bat` completo tardó 134 s.

## Límites

- Lugares sin marca: solo con ratón.
- Gran cacería nómada: se avisa de que su progreso especial no se lee.
- Piezas propias de otras actividades (torneo, gira, peregrinación…): la ventana común se lee, pero no esas piezas.
- El tipo de estas ventanas en la sonda está declarado sin haberlo visto en el juego.

## Comprobado

Pasan los 23 módulos de prueba afectados, con uno nuevo de 20 pruebas (`test_ongoing_activity_sheets`). `check_engine_api`: 0 ausentes, 0 de aridad y 0 sin uso nativo. No se pasaron la suite completa ni `tests/test-dev-install.ps1`, que tiene un caso nuevo para actualizar desde 0.22.0.

**Instalada y lanzada**, sesión `f50558f5`: CK3 llegó al menú sin errores del mod en `error.log`.

**Sin confirmar en partida**: todo lo anterior. Los pasos están en [pruebas-pendientes.md](pruebas-pendientes.md). Tras el primer festín, buscar en `error.log` si leer las listas de recompensas o el desglose de la cacería da errores.
