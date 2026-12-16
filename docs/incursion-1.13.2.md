# Alertas sin nombre y ventana de una incursión (1.13.2)

Pedido del jugador (16 de diciembre de 2026, con una captura de Pistas y del mapa de Irlanda): «He encontrado un mensaje que no se lée bien sobre ser raideado. Revisa el log. Mira que otros mensajes pueden ser cubiertos en el arreglo, no solo hay que arreglar esto. Seguro se pueden abarcar varios mensajes similares.» Después, con la captura de «Raid of Ulster»: «También hay que accesibilizar su vista.»

## 1. Diagnóstico (sesión 3fe113f7)

- `reader.jsonl` del perfil: la alerta de Pistas decía **«action_being_raided_label.»** (cuatro veces, revisiones 4, 6 y 8 de la generación 37). Intro sobre ella (`notice: activate`) abrió la ventana nativa de la incursión, que el mod no leía: tras «Activated.» no hay ningún mensaje hasta el Escape.
- Causa: `GUIAlertItem.GetImportantAction.GetLabel` devuelve `<acción>_label`, y `action_being_raided` solo tiene `action_being_raided`, `_desc` y `_click` en la localización (`important_actions_l_english.yml`). Es el mismo fallo que se corrigió en 0.6.9 para los consejos reactivos (`tools/reactive_advice.py`), pero esa lista solo cubría las acciones de `type = tutorial`.
- Alcance: de las 345 acciones importantes de `common/important_actions`, 80 no tienen `_label` en inglés. 69 son consejos (ya cubiertos). Las otras 11 son alertas:
  - con nombre sin datos (8): `action_nominate_successor`, `action_being_raided`, `action_upgrade_dominance`, `action_can_select_house_ambition`, `action_elevate_republic_tier`, `action_merchant_company_purpose`, `action_increase_company_size` y `action_landless_admin_escape_to_realm`;
  - con nombre que lee un gran proyecto, `[great_project.GetName]` (2): `action_targeted_by_mass_rite_conversion` y `action_targeted_by_grand_campaign`;
  - sin ninguna clave (1): `action_laamp_support_expiring_legend`. Su `check_create_action` crea `action_inherit_legend` y no a sí misma, así que no llega a mostrarse.
- Repaso de los 36 `reader.jsonl` guardados (perfil y repositorio): la única clave cruda que se ha dicho es `action_being_raided_label`.
- `ImportantActionItem.GetLabel` y `GetCombinedLabel` solo se usan en Pistas (`suggestions_panel.py`). Las pistas (Tips) y sus hijos no son alertas, y todas las suyas tienen `_label`.

## 2. Alertas sin «_label»

- `reactive_advice.ALERTS` (las 8) se resuelven con `Localize('<acción>')`, como los consejos.
- `reactive_advice.SCOPED` (las 2) leen `GUIAlertItem.GetTooltip`, que el motor resuelve con su contexto. `Localize` no lo recibe (0.6.22) y el nombre del gran proyecto quedaría vacío o con errores.
- `readable(etiqueta, tooltip)` arma la cadena. `ALERT_TEXT` de Pistas le pasa el tooltip de la alerta.
- `game_unlabeled(GAME)` recalcula las dos listas desde el juego: acciones que no son consejos, sin `<acción>_label` en la localización inglesa, con nombre. Un nombre con `[algo.` (datos de un ámbito) va a SCOPED. `test_lesson_sheet` exige que coincidan, así que una alerta nueva sin `_label` tras un parche hará fallar la prueba en vez de leerse como clave.
- La alerta se oye ahora «Raid. Being Raided» (`@raid_icon!` se lee por su nombre, del catálogo de iconos de la compañera).

## 3. Ventana de una incursión (`raid_sheet`, AACRD1)

`raid_window` (`window_raid.gui`): sale con Intro sobre la alerta y al seleccionar un ejército que saquea, tuyo o ajeno. Sus raíces de datos son `RaidWindow.GetRaid`, `Raid.GetArmy` y `Raid.GetProvince`.

- **Apertura**: ningún `.gui` consulta su vista. En `ck3.exe` solo aparecen las cadenas `raid_window` y `RaidWindow`; el `raid` suelto está entre los ámbitos de script. Una consulta inventada coincidió con un fallo de CK3 (run 40fddfa9). Por eso la hoja usa `main_tab_sheet.adapt_dialog`: añade `aac_rd_open` a los `_show` y `_hide` nativos, que ya fijan y borran `hide_bottom_left_HUD`.
- **Registro**: capa `maintab`, tras el combate: la vista de condado (Intro sobre la posesión) y el ejército (Intro sobre tus ejércitos) van antes y toman el foco si se abren encima. `yields=True`, `side='any'`, sin clases declaradas: la sonda AACZ1 de la primera prueba confirma que no activa ninguna. Riesgo sin comprobar: si al seleccionar tu ejército que saquea el juego abre a la vez la ventana del ejército y la de la incursión, la del ejército se quedará el foco (AACZ1 diría `army=1 … raid=1`).
- **Lectura**, en el orden de la ventana:
  1. nombre y tiempo restante (`Raid.GetEta.GetTimeDiffFromNow`, RW_TIME_LEFT) o, con el ejército en combate, RAID_BLOCKED_BY_COMBAT. Mayús+V: la fecha de final (RW_TIME_LEFT_TT);
  2. progreso, X de Y, y progreso diario en porcentaje (RAID_PROGRESS_TOOLTIP, RAID_TROOPS_TOOLTIP). Mayús+V: el desglose nativo (`GetRaidProgressTooltip`);
  3. incursor (`Army.GetOwner`) y defensor (titular de la baronía): título principal, nombre y «(tú)». Intro abre su ficha. Se leen con `lazy` y su `IsValid`;
  4. soldados incursores y guarnición;
  5. posesión, tipo y capital del condado. Intro: `RaidWindow.OpenHoldingView` (seleccionar la posesión, SW_TT_SHOW_HOLDING);
  6. botín (Intro despliega su desglose, `Province.GetLootBreakdownTooltip`, un `ValueBreakdown` como los de la vista de condado; `breakdown_parts.Breakdowns`, variable `aac_rd_ex_loot`), nivel de fuerte (Mayús+V: `GetFortLevelTooltip`) y terreno (Mayús+V: sus efectos, `Terrain.GetEffects`, de HOLDING_TERRAIN_TOOLTIP);
  7. «Tus ejércitos incursores», solo si la incursión es tuya. Intro: `RaidWindow.OpenArmyWindow`;
  8. Ir allí (el botón nativo, `DefaultOnCoatOfArmsRightClick` del condado) y Cerrar (`RaidWindow.Close`). Escape cierra (nativo).
- Los textos se arman con las funciones de `Raid` y `Province`: `Localize` no recibe el contexto de la ventana.
- Archivo nuevo `gui/window_raid.gui` (grupo `$script:RaidFiles` en `dev-common.ps1`, con su comprobación de inventario anterior). Frases inglesas en `gui_phrases_english_sheets.py` («Raider», «Defender», «Garrison» y «Fort Level», como el juego).

## 4. Verificación

- Generación completa (sesión 2227fab8): `window_raid.gui` adaptada, sin español en la GUI generada, manifiesto 1.13.2 con `AACRD1`. `check_engine_api`: 0 funciones ausentes y 0 aridades distintas.
- Pruebas, primera pasada (11 módulos, 168 pruebas: `test_raid_sheet`, `test_lesson_sheet`, `test_suggestions_panel`, `test_translation`, `test_expression_budget`, `test_sheet_engine`, `test_army_sheet` y las cuatro de versión): un fallo, la guarda de textos en español (`test_spanish_texts_outside_the_catalogs_only_shrink`) por las dos descripciones de atajos del contrato de `raid_sheet.py`, como en la cola de construcción; corregido regenerando `tests/translation_pending.json` (`python tests/test_translation.py --pending`, +2).
- `tests/test-dev-install.ps1`: 45 correctas (incluye el grupo nuevo `$script:RaidFiles`). Tras el desglose del botín, segunda pasada de `test_raid_sheet`, `test_translation`, `test_expression_budget`, `test_sheet_engine`, `test_lesson_sheet` y `test_suggestions_panel`: 98 correctas; nueva generación (sesión 2cf39555) sin funciones ausentes ni español. Sin ejecutar: la suite completa.
- `test_raid_sheet`: lectura en orden, aviso de combate, Intro sobre la posesión y tus ejércitos, desglose del botín, efectos del terreno, incursor nulo omitido y adaptación de `_show`/`_hide`. `test_lesson_sheet`: las tres listas contra el juego, la resolución y el tooltip de SCOPED.

### Primera prueba (sesión 0ad8b051, vista en el registro)

Instalado y arrancado con `start.bat` fuera del árbol de procesos de Claude. El jugador cargó la partida y probó sin esperar al informe; lo que sigue sale de `reader.jsonl` y `debug.log`, no de un comentario suyo:

- Pistas, categoría Alertas: «Alerts, 2. Raid. Being Raided.». Mayús+V: el tooltip entero («Raiders from High Chieftain Áed are in your territory…»).
- Intro sobre la alerta: «Activated.» y, en el mismo segundo, «Raid of Ulster. Time remaining: 14 days.».
- Abajo y Arriba recorren toda la ventana en orden: «Progress: 684 of 1050. Daily progress: 2.5%.», «Raider: High Chiefdom of Meath, High Chieftain Áed of Meath.», «Defender: Earldom of Ulster, Chieftain Cathalán of Ulster (you).», «Raiding soldiers: 629. Garrison: 250.», «Holding: Ulster, Tribe, county capital. Enter: select the holding.», «Loot: 5.», «Fort Level: 2.», «Terrain: Plains.», «Go there.» y «Close: Escape.». En los bordes se repite el último dato. «Your raiding armies» no aparece (la incursión no es suya), como se esperaba. 2,5 % diario cuadra con 366 de progreso que faltan en 14 días sobre 1050.
- Escape cierra la ventana y Pistas vuelve a tomar el foco («Raid. Being Raided.»).
- AACZ1 con la ventana abierta: `C0 I0 M0 R0 S0 N0 F0 L0`, `raid=1`. No activa ninguna clase de ventana, así que la hoja no necesita declarar ninguna.
- `error.log`: solo errores del script del juego (`slander_scheme.txt`, «Owner not defined»), ninguno de `Raid` ni del mod. Sin `console.cpp:1245`.
- Mayús+V sobre el botín dice «No additional information.»: la hoja no leía el desglose nativo del botín. **Corregido después** (comprobado con el evaluador, sin instalar porque CK3 estaba abierto): Intro sobre el botín despliega el desglose y Mayús+V sobre el terreno da sus efectos.

**Pendiente de la prueba del jugador**, pospuesta por él («Agrega esto a pendientes y has commit», 17 de diciembre de 2026). La corrección del botín y del terreno ya está instalada (sesión `ec9e1d91`); basta arrancar con `dev_start.bat`:

1. Intro sobre «Loot»: se despliega el desglose del botín; Abajo lo recorre.
2. Mayús+V sobre «Terrain»: sus efectos.
3. Intro sobre «Holding»: debe abrirse y leerse la vista de condado; al cerrarla, ¿vuelve la incursión?
4. Intro sobre el incursor y sobre el defensor (su ficha), «Go there» y «Close».
5. Con una incursión propia: seleccionar tu ejército que saquea desde la barra lateral. Debe leerse esta ventana, no la del ejército, y «Your raiding armies» debe seleccionarlo.

En el registro se mirará: la línea AACZ1 con la ventana abierta (`army=` y `raid=`), `error.log` sin errores de `RaidWindow` ni de `Raid.`, y que no haya `console.cpp:1245`.
