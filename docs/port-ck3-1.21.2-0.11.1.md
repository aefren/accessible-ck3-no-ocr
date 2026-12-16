# 0.11.1: el mod pasa a CK3 1.21.2

Pedido del jugador (16 de diciembre de 2026): «Paradox acaba de sacar la 1.21.2. Hay que trabajar en accesibilizar esa versión. El mod no trabaja con la nueva actualización.» El generador exigía 1.21.1.1 y se negaba a generar. Esta entrega devuelve el mod a la 1.21.2, sigue los cambios del parche en las ventanas que el mod ya leía y añade la lectura de lo nuevo en esas ventanas.

## Cómo se portó

Mismo método que en 0.9.0 ([port-ck3-1.21-0.9.0.md](port-ck3-1.21-0.9.0.md)):

1. **Contrato.** `python -B tools/update_game_contract.py --list`: 24 de los 197 archivos contratados cambiaron; sin `--list` se reescribió el contrato (`GAME_VERSION = '1.21.2'` y hashes en `build_mod.py`, `province_navigation.py`, `probe_bookmark_collections.py`, `event_contract.json`; `geography_contract.json` con 2 archivos cambiados y ninguno nuevo). El parche cambia además archivos que el mod adapta sin contrato: `window_army_automation_options`, `window_hired_troops_detail`, `window_trade`, `window_trade_market`, `window_trade_route_planner`, `map_icon_layer`, `buttons_icons`, `colors`, `trade_needs` y ventanas de depuración.
2. **Comparación.** Generación con la sesión del paquete 0.11.0 (`e6b6a894…`) y `git diff --no-index` contra su `app/payload`: las inserciones del mod se anulan y queda el cambio del juego.
3. **Funciones del motor.** `check_engine_api` sobre la primera generación: 5 funciones del mod ausentes en `ck3.exe` (abajo). La herramienta no veía dos de ellas y se mejoró (abajo). Tras los cambios, **0 ausentes y 0 aridades distintas**.
4. **Localización.** Ninguna clave de `Localize` o `Custom` que use el mod desaparece en 1.21.2 (las ausentes son las mismas que en 1.21.1.1: depuración, multijugador y claves propias). Las 21 frases nuevas del mod tienen traducción inglesa; se retira la de «, se puede mejorar un edificio», que ya no se usa.
5. **Tabla de enlaces de la compañera** (`collection_model.py`): sin cambios en el ejecutable de 1.21.2.

### Mejora de `check_engine_api`

En la primera pasada solo detectó 3 de las 5 funciones rotas:

- `GetToggleCompanionAICommand` se usa como global sin argumentos ni punto (`PostCommand( GetToggleCompanionAICommand )`), y la herramienta solo buscaba nombres seguidos de `(` o tras un punto. Ahora también recoge los nombres sueltos en mayúscula (`BARE`).
- `HasCompanionAI` se buscaba como texto y aparecía dentro de `HasCompanionAIModule`. Con los nombres sueltos se señala igual, porque la comprobación de nombres exige el nombre completo.
- `GetAllGeographicalRegions` salía como falso positivo: se acepta `GetAll<X>s` cuando el ejecutable tiene `<X>Database`.

## Funciones retiradas en 1.21.2

Cada una enmudecía en el juego toda la publicación que la contenía:

| Función de 1.21.1.1 | Qué enmudecía | 1.21.2 |
|---|---|---|
| `HasCompanionAI`, `GetToggleCompanionAICommand` | Ejércitos automáticos (opciones de automatización, Ctrl+A en F3): toda la hoja | La IA acompañante se divide en módulos: `HasCompanionAIModule('warfare')` y `GetToggleCompanionAIModuleCommand('warfare')` |
| `HasActiveCompanionAISetting` | Resumen de F3 Ejército (la fila de reclutar con la automación activa estaba en todas las variantes) | `HasActiveWarfareAutomationSetting` |
| `GetRandomAvailableAncestorName` | Ventana de nombrar a un hijo: todas sus filas | `SetCurrentNameFromRandomAncestor` |
| `HasImmediatelyUpgradableBuilding` | Distritos de la vista de condado | Un solo martillo: `HasImmediatelyConstructableBuilding` («se puede construir o mejorar»), más `HasConstructableBuildingOnceAffordable` |

## Qué cambió en el juego y qué se hizo

| Superficie | Cambio de CK3 1.21.2 | Estado en 0.11.1 |
|---|---|---|
| Ejércitos automáticos (F3) | Módulos de la IA acompañante; botón nuevo `button_toggle_automation` | Portado: la hoja lee y cambia el módulo de guerra |
| Ejército (F3) | Ajuste renombrado | Portado |
| Nombrar a un hijo (evento) | Los botones de padre, madre y abuelos llaman a `SetCurrentNameFromCharacter( familiar )`; el antepasado al azar, a `SetCurrentNameFromRandomAncestor` | Portado como el botón nativo. Un personaje no se elige con `Select_CString`, así que cada familiar tiene una acción para el niño y otra para la niña, habilitadas por el sexo del hijo (9 botones en lugar de 6) |
| Vista de condado, distritos | Un martillo para construir o mejorar ya y otro para cuando se pueda pagar; casilla vacía con «se podrá construir un distrito cuando puedas pagarlo» | Portado: «, se puede construir o mejorar un edificio», «, se podrá construir o mejorar un edificio cuando puedas pagarlo», «, se podrá construir un distrito cuando puedas pagarlo» |
| Construcción (`district_view`) | Tipo del distrito bajo su nombre (`GetDistrictTypeText`); martillos «cuando se pueda pagar» en casillas y edificios; aviso de impedimentos que no son de dinero (`IsHinderedFromConstruction`, `GetConstructionHindranceTooltip`) | Portado: el distrito dice su tipo tras el nombre; los distritos posibles dicen su tipo y, si hay impedimentos, «Hay impedimentos: Mayús+V» (Mayús+V lee el tooltip); en el edificio, la fila de construir añade «Hay impedimentos: Mayús+V» y Mayús+V lee el tooltip delante del suyo (no es una fila propia: cada fila suma su condición al cursor de la hoja, que habría pasado de 128 KB); casillas y edificios dicen «se podrá construir/mejorar cuando puedas pagarlo» |
| Vista de condado, necesidades del mercado | `HoldingView.GetMarketNeeds` | **Sin leer** (el mod no leía esa sección) |
| Tropas contratadas | En los ejércitos de administración de una república se ocultan el gobernador y el coste de reasignar | Portado: esas dos filas no se leen en ese caso |
| Comercio (F5) | Botón para automatizar las rutas de distribución (módulo `distribution_routes`); crear, editar y eliminar dependen de `CanPlayerPlanTradeRoutes`; la fecha de fin del encargo solo se enseña en el periodo de penalización | Portado: primera fila de Rutas comerciales, «Rutas automáticas: activadas» o «desactivadas», con «Intro: cambiar» (o el motivo del juego si no está disponible), con el tooltip en Mayús+V; Crear, Editar y Eliminar ruta solo si el juego deja planificar; «Termina en …» solo en el periodo de penalización |
| Planificador de rutas | El resumen de necesidades se rehace: por cada mercado de la ruta, los efectos (tus posesiones, condados, personajes y posesiones de otros, todo el mercado) o las necesidades que cubre, con un botón de modo y una casilla «Tus posesiones» | Nueva categoría **Resultados de la ruta** (solo rutas de distribución, tras Mejores comercios): menos de dos mercados o sin cambios, el modo (Intro cambia entre Resultados y Necesidades), la casilla de tus posesiones (Intro), y cada mercado con sus apartados; cada efecto con su descripción, cada necesidad con «cubre X de Y», «cubierta» o «la ruta la pierde» |
| Ventana de una interacción | Selector de monopolio comercial (romper un monopolio, república) | Portado: «Monopolio elegido: » con su nombre y su mercado, o «ningún objetivo», y la lista de monopolios que se pueden elegir (completo o la categoría que cubre, el mercado y el dueño; el elegido dice «, elegido»; Intro elige). La fila del elegido no dice la cobertura ni el dueño: su condición se evalúa en todas las interacciones, también sin monopolio elegido (objeto nulo), y solo puede leer `HasSelectedTradeMonopoly`; el texto, `lazy`, solo lee lo que todo monopolio tiene |
| Eventos | Telemetría de la elección, solo en depuración | Ignorada |
| Residencia y contrato de tareas | Cambios de aspecto | Sin cambios necesarios |

**Sin leer todavía**, todos nuevos de 1.21.2 o anteriores al parche: las secciones de efecto en el mercado de un edificio, las necesidades del edificio principal de un distrito nuevo, el tooltip de construcción recomendada y las necesidades del mercado en la vista de condado.

## Verificación

**Comprobado técnicamente**: generación completa (1 min 44 s), `check_engine_api` 0 ausentes y 0 aridades distintas, `translate_gui` sin frases nuevas sin traducir (quedan las de antes: depuración, reglas y editor de escena), claves de localización sin bajas. Módulos de prueba afectados, actualizados a los nombres de 1.21.2 y con la versión `0.11.1-experimental`:

- `test_army_automation_sheet`, `test_main_tab_sheets`, `test_county_sheet` y `test_county_building_sheet` (83, correctas).
- `test_events`, `test_front_menus`, `test_interaction_menu_outliner`, `test_neighbors_sheet`, `test_station_probe`, `test_geography` y `test_province_navigation` (179): falla solo `CampaignCycleResumeTests.test_campaign_cycles_resume_on_show`, que ya fallaba en HEAD antes del port.
- `test_trade_sheet` (la fila de rutas automáticas y su Intro), `test_trade_planner_sheet` (prueba nueva de Resultados de la ruta en los dos modos), `test_trade_market_sheet`, `test_interaction_sheets`, `test_army_sheet`, `test_game_contract`, `test_hired_troop_levy_sheets`, `test_survey_window` y `test_translation`: correctas.
- `test_expression_budget`: falla como antes del port, con los dos `onclick` del cursor de la vista de condado (447.619 y 478.066 caracteres). El cursor de la hoja de construcción creció con el parche hasta 136.875 caracteres por una fila de impedimentos propia; el aviso pasó a la fila de construir y queda por debajo de 128 KB.

- Módulos que leen los otros archivos del juego que cambió el parche (`hud.gui`, `interaction_declare_war.gui`, `window_domicile.gui`, `cooltip.gui`, ventanas de eventos): `test_war_sheets`, `test_war_choice_sheet`, `test_domicile_sheet`, `test_activity_sheets`, `test_battle_summary_sheet`, `test_campaign_clock`, `test_campaign_summary`, `test_character_sheet`, `test_regiment_sheet` (156) y `test_epidemics_sheet`, `test_lifestyle_sheets`, `test_notifications`, `test_pause_exit`, `test_pause_menu_sheet`, `test_pause_save_load`, `test_proposals_memories`, `test_realm_sheet`, `test_settings_sheet`, `test_suggestions_panel` (186): correctas.

Sin ejecutar: la suite completa y `tests/test-dev-install.ps1`.

**Primer arranque** (16 de diciembre de 2026, sesión `1ffed69b`, instalado con `dev-install.ps1` y arrancado con `start.bat`): el menú principal publica sus controles a los 70 s; `error.log` vacío (ni `pdx_data_factory` ni `jomini_eventtarget`), sin `console.cpp:1245` y la compañera habla, sin `protocol_error`.

**Pendiente**: la prueba del jugador en una partida de las superficies de la tabla.
