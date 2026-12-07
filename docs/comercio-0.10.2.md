# Comercio (F5) y sonda del planificador de rutas, 0.10.2

Pedido del jugador (7 de diciembre de 2026): «Vamos a implementar la ventana F5. Evalúa una implementación fiel a lo que se ve en la vista F5», y tras la evaluación ([diseno-comercio-2026-12-07.md](diseno-comercio-2026-12-07.md)), «Empieza con la oja F5 y la prueba de la fase 0». Esta entrega cubre la fase 1 del diseño (la hoja, perspectiva del gobernante) y la fase 0 (sonda de carga de tres funciones del planificador).

## Hoja de Comercio (`tools/trade_sheet.py`, AACTR1, prefijo `aac_tr_`)

Desde CK3 1.21, F5 abre `trade_window` (`window_trade.gui`) y la Corte pasó a F6. La hoja se registra en `campaign_sheets.py` como pestaña principal derecha (`IsGameViewOpen('trade_window')`, `MAIN_TAB_SIDE`) y usa `main_tab_sheet`. Las pestañas son las del juego (Ctrl+1…3, `TradeWindow.IsShowTradeRoutes`, `IsShowTradeExperience`, `IsShowClients`).

Pestaña **Rutas comerciales**, en el orden de la ventana:

1. **Tus rutas** (`YOUR_*_ROUTES_TITLE`, «Tus Rutas de distribución: 1 de 2»): las de distribución o, con el modo de beneficio (`CanPlayerUseProfitMode`), las de beneficio con lo ganado el último mes. Cada ruta dice su nombre, si está suspendida (Mayús+V da el motivo) y cuántos modificadores tiene. Al desplegarla: **Editar ruta** (abre el planificador; no se puede con una ruta por encargo, `CANNOT_EDIT_CONTRACT_TRADE_ROUTE`), **Eliminar ruta** (`CreateCommandPopup` del comando nativo, con su confirmación del juego, que ya lee `game_dialog_sheet`) y los bienes con lo que vende de cada uno (`HasAnyTransactionForGood`). Al final, **Crear ruta** (`PlanNewTradeRoute`, con su motivo si no está disponible) o, sin rutas, el texto del juego.
2. **Rutas por encargo** (si puedes encargarlas o aceptarlas): las que encargaste (fila del mercader, que abre su ficha) o las que te encargaron (fila del patrón) con el tiempo que les queda.
3. **Tus mercados** (`GetPlayer.IsLandedRuler`): cada mercado con su peaje si es tuyo y sus necesidades sin cubrir (Mayús+V: capital del mercado). Al desplegarlo: **Ver el mercado** (abre `trade_market_window`, sin lectura), **Tus posesiones: N, plegadas** (Intro las despliega con `RelevantTradeMarket.ToggleExpanded`, como la flecha del juego) y cada necesidad (bien o categoría) con lo que falta; Mayús+V dice cuántas posesiones tuyas la necesitan y si la explota un monopolio.
4. **Posesiones de los mercados desplegados**, al final de la categoría: «Tus posesiones, Mercado de X» y cada posesión con su prioridad en el mercado, su provincia y el nombre de sus necesidades («Prioridad 1: Praha. Necesidades: Pieles, Comodidades»; bienes o categorías, como los iconos de la ventana). **Desviación del orden visual**: el juego las muestra dentro del mercado, pero `NestedRows` solo tiene dos niveles y el mercado ya usa el segundo para sus necesidades.

Pestaña **Experiencia comercial**: «Lectura pendiente» (`pending`).

Pestaña **Clientes**: las decisiones `invite_merchants_decision` y `gdp_sponsor_merchant_company_decision` si el juego las muestra (Intro abre su detalle), «ordenados por tamaño de la compañía» y cada mercader con el tamaño de su compañía, si tiene carta tuya y el tributo que paga. Intro abre su ficha, Mayús+Intro su menú de interacciones y **Ctrl+Intro** abre «Encargar una ruta comercial» si es válida (si no, dice por qué); su ventana la lee `trade_interaction_sheet` (abajo).

Detalles técnicos:

- **Intro nativo cedido**: `create_profit_route` hereda de `button_primary_big` Intro y Alt+C; la hoja los deshabilita con `ceded` para que no compitan con su Intro.
- Las subventanas del mercader (`trader_character_list_window`, `competitors_leaderboard_window`) llevan su propio cerrar con Intro y quedan como `foreign_roots`: son otras ventanas.
- Marcas nativas: 24 cadenas de `window_trade.gui` y seis de `shared/trade_needs.gui` (la cabecera del mercado no se adapta, solo se comprueba).
- Traducción: 21 frases nuevas en `tools/gui_phrases_english_trade.py` («Toll», «Unmet needs», «Exploited by a monopoly», «with charter», «Tribute»…); `window_trade.gui` entra en `TRANSLATED_OUTPUTS`. Un apóstrofo no cabe en un literal de la GUI: «Last month's profit» queda como «Profit last month».
- Instalador: `gui/window_trade.gui` y `gui/window_trade_route_planner.gui` en `$script:TradeFiles` (`ManagedFiles` y `EventFiles`), con su inventario anterior (`BeforeTradeFiles`) aceptado en `Read-DevReceipt`; `tests/test-dev-install.ps1` los quita en los casos de inventarios antiguos. Las sondas (sin hojas) llevan las dos ventanas nativas sin adaptar, en la lista de copias de `build_mod.generate`, como las demás ventanas con hoja; sin ellas la instalación de la sonda de colecciones fallaba por un archivo ausente.

### Necesidades de cada posesión (tercera parte)

Pedido del jugador (8 de diciembre de 2026): «Agrega esa info que falta en las necesidades de los holdings». `RelevantTradeMarketHolding.GetNeeds` es una lista de `TradeNeed`, cada una un bien (`GetGood`) o una categoría (`GetCategory`, con `IsCategory`). La GUI no puede unir una lista en un texto: un lector secuencial de `list_text` (prefijo `aac_tr_hn`) recorre las necesidades de la posesión enfocada y la fila se publica cuando termina (`list_text.settled`, con «Cargando.» mientras tanto). Dos piezas nuevas del motor:

- `NestedRows.child_unfolded`: widgets que cuelgan del hijo enfocado (hasta ahora solo existía `unfolded`, del padre desplegado). El lector solo existe con una posesión enfocada, no uno por posesión.
- `list_text.Kind`: una lista mixta lleva un contenedor por tipo, visible solo con su condición y con su `datacontext` (`TradeNeed.GetGood` o `TradeNeed.GetCategory`): `Select_CString` no cortocircuita y leer el bien de una categoría daría errores de script. Sin tipos, la salida del lector es idéntica a la anterior.

La condición de cada elemento del lector no puede usar el índice del padre (dentro del modelo, `GetIndexInDataModel` es el del elemento): un estado `aac_tr_hn_mark` escribe en `aac_tr_hn_focus` el propietario de la posesión enfocada, y la puerta del lector lo compara. La condición de la marca es «posesión enfocada y aún no marcada»: con solo «enfocada» (primera versión) era siempre cierta mientras su contenedor se veía, y como `trigger_when` se dispara al pasar a cierto, volver a una posesión ya leída o reabrir F5 la dejaba muda (sesión 11e8fbdf).

## Interacciones de mercado (`tools/trade_interaction_sheet.py`, AACTK1, prefijo `aac_tk_`)

Pedido del jugador (8 de diciembre de 2026, con la captura de «Commission Trade Route»): «la vista para proponer una comisión no es accesible. El mod no dijo nada». **Investigado** (sesión fc6c6dde, 16:11–16:12 UTC): tras Intro sobre «Commission Trade Route» en el menú de interacciones, ninguna tecla produjo voz durante un minuto, ni siquiera del menú de debajo, hasta Escape. Es el patrón de `gui_mode`: la ventana saca a la interfaz de su modo normal y `meta_info`, con el emisor único, se oculta. La hoja se registra con `gui_mode=True` y todas las clases de ventana, sin sonda, como transferir vasallo.

`interaction_trade_market.gui` (raíz `trade_market_interaction_window`, contexto `TradeMarketInteractionWindow.GetCharacterInteractionConfirmationWindow`) sirve a varias interacciones: encargar una ruta (mercado y bien comercial), pedir un monopolio (categoría y dos casillas) y conceder o pedir una exención de peaje (mercado y nivel). La hoja usa las piezas de `interaction_parts` y sigue el orden de la ventana:

1. La interacción y a quién (Mayús+V: su descripción).
2. «Elige un mercado» (`CHARACTER_INTERACTION_SELECT_TRADE_MARKET_LABEL`) y cada mercado elegible, «, elegido» el actual; Intro llama a `SelectTradeMarket`. Sin mercados, el texto del juego.
3. Con un mercado elegido, los bienes (`vbox_list_interaction_trade_good_selection_small`): las categorías de necesidades básicas y después las demás, cada una con lo que le falta al mercado («Cereales: faltan 2,3» o «Necesidad cubierta»), y en cada categoría sus bienes (tras la prueba del jugador, en la misma línea: ver «Una línea por categoría») con su balance en el mercado («Grano: -2,5», «Arroz. Cubierto», con el formato `|+=1` del juego) y «, elegido» o «No disponible». Intro llama a `SetSelectedTradeGoodType` y al `Toggle` de `character_interaction_change_trade_good`, como el botón nativo, o dice el motivo (`GetTradeGoodTypePickBlockers`). Las categorías de un solo bien no se listan: sus bienes van en «Varios» (`TRADE_MARKET_MISC_CATEGORY`). **Desviación del orden visual**: la ventana reparte las categorías en dos columnas (`DataModelFirst` y `DataModelSkipFirst` de cada modelo); la hoja lee cada modelo entero.
4. El bien elegido («Bien comercial: Seda») o, sin él, «Elige un bien para ver los efectos» del juego.
5. Las opciones (usar un anzuelo fuerte), los efectos (con sus pestañas nativas Ctrl+1…3, visibles con los mismos casos que la ventana), la respuesta, el coste y «Encargar una ruta comercial: Ctrl+Intro» o su motivo. Ctrl+Intro llama a `TradeMarketInteractionWindow.Send` (no al `Send` de la confirmación genérica) con `CanSendOffer` y `GetCanSendDescription`; Intro y Alt+C del botón nativo se ceden.

**Sin leer todavía**: las casillas y la categoría del monopolio y el nivel de peaje dicen «Monopolio: lectura pendiente» y «Nivel de peaje: lectura pendiente». La ventana nativa usa `IsRevokeTollInteraction` sin prefijo y `ck3.exe` no lo contiene (siempre falso): la hoja no lo usa.

Detalles técnicos:

- Cada bien tiene tres variantes (con balance sin cubrir, cubierto o sin balance), cada una con su productor: el balance solo se lee con balance en el mercado. El bien elegido se lee en su propio `datacontext` (`lazy`), nunca sobre un objeto nulo.
- `check_templates` comprueba en `interaction_templates.gui` (no adaptado) los modelos, la visibilidad de las categorías y los `onclick`, `enabled` y motivo del botón de cada bien.
- Instalador: `gui/interaction_trade_market.gui` va en un bloque propio, `$script:TradeInteractionFiles`, con su inventario anterior (`BeforeTradeInteractionFiles`) aceptado en `Read-DevReceipt`: el perfil del jugador ya tenía la primera parte de Comercio instalada y, con el archivo dentro de `TradeFiles`, la instalación se negó («Incompatible installation inventory»). `tests/test-dev-install.ps1` lo quita en los casos de inventarios antiguos. Las sondas copian la ventana nativa sin adaptar (`build_mod.generate`).
- El arnés de pruebas (`sheet_harness.number`) acepta literales `CFixedPoint` con decimales y suma `LessThan_CFixedPoint` y `NotEqualTo_int32`.
- Traducción: cinco frases nuevas en `gui_phrases_english_trade.py`; `interaction_trade_market.gui` entra en `TRANSLATED_OUTPUTS`.

## Fase 0: sonda de carga del planificador (`window_trade_route_planner.gui`)

La GUI del planificador no tiene función para añadir un mercado: se añaden con clics en el mapa. `ck3.exe` contiene `AddTradeMarketToRoute`, `RemoveTradeMarketFromRoute` y `RouteContainsTradeMarket` junto a las funciones de `TradeRoutePlanner`, pero no se sabe si la GUI puede llamarlas ni con qué argumentos. `adapt_planner` añade al final de `trade_route_planner_window` un widget `aac_trade_probe` siempre invisible con dos botones deshabilitados y un widget cuya visibilidad usa la tercera función, todos con el mercado de tu capital (`GetPlayer.GetCapitalLocation.GetTradeMarket`):

```
TradeRoutePlanner.AddTradeMarketToRoute( GetPlayer.GetCapitalLocation.GetTradeMarket )
TradeRoutePlanner.RemoveTradeMarketFromRoute( GetPlayer.GetCapitalLocation.GetTradeMarket )
TradeRoutePlanner.RouteContainsTradeMarket( GetPlayer.GetCapitalLocation.GetTradeMarket )
```

Nada de esto se ejecuta: CK3 compila las expresiones al cargar la GUI en el menú y escribe en `error.log` las que no reconoce (función inexistente o aridad distinta). **Cómo leer el resultado**: instalar, arrancar hasta el menú y buscar las tres funciones en `error.log`. Sin líneas, existen con un argumento de tipo mercado y la fase 2 (añadir mercados sin ratón) es viable por la GUI; con error, habrá que buscar otro camino (clic de mapa verificado por la compañera, como el acantonamiento). El contrato del manifiesto las lista en `phase0_probe`.

## Verificación

- `tests/test_trade_sheet.py`: rutas con sus acciones (Editar, Eliminar con su ventana del juego) y bienes, Crear ruta, mercado con Ver el mercado, plegar y desplegar posesiones, necesidades con su detalle y posesiones del mercado desplegado, pestaña Clientes con carta, tributo, ficha y Ctrl+Intro, una decisión de Clientes con su detalle e Intro; y la sonda inerte con las tres funciones.
- `check_engine_api`: ninguna función del mod falta en `ck3.exe` ni cambia de aridad respecto a la GUI nativa (no ve la aridad de las tres funciones de la sonda, que no usa ninguna GUI nativa).
- El argumento de la sonda, `GetPlayer.GetCapitalLocation.GetTradeMarket`, aparece 27 veces en la GUI nativa: un error en `error.log` hablará de las tres funciones, no del argumento. El volcado `runtime/probe/logs/data_types/` es anterior a 1.21 y no las lista.
- El planificador (`layer = royal_court`, 100 % de la pantalla) se cierra con Escape: sus botones Descartar y Cerrar llevan `close_window`. Si cambia el modo de la GUI, `meta_info` se oculta y el aviso «Planificador de rutas, todavía sin lectura» llegaría al cerrarlo; comprobarlo en `reader.jsonl` tras la prueba del jugador (lo mismo con Ver el mercado).
- **Resultado de la sonda** (sesión fc6c6dde, 8 de diciembre de 2026): CK3 cargó en el menú `gui/window_trade.gui` y `gui/window_trade_route_planner.gui` del mod (con la hoja y la sonda) y `error.log` quedó vacío, sin `pdx_data_factory` ni `jomini_eventtarget`. Las tres funciones existen y aceptan un argumento de tipo mercado: la fase 2 puede añadir y quitar mercados desde la GUI. Falta comprobar el efecto real con el planificador abierto (que el mercado entre en el borrador y la ruta se recalcule).
- Pendiente: la prueba del jugador con F5 en una partida.

## Lo que queda (fases siguientes del diseño)

- Fase 2: el planificador de rutas (lectura y, si la sonda lo permite, añadir y quitar mercados).
- Fase 3: la ventana del mercado (`trade_market_window`).
- Fase 4: la perspectiva del mercader (modo de beneficio) con sus subventanas y la pestaña de experiencia comercial.

## Prueba del jugador (sesión fc6c6dde, 8 de diciembre de 2026)

- Conde irlandés: F5 abre la hoja; «Create Route, not available» e Intro lee el motivo del juego: sin rutas de beneficio en su gobierno y solo un duque o superior crea rutas de distribución.
- Personaje chino (sin tierras, de una familia noble celestial): F5 no abre nada. Es el juego: `tab_trade` (`hud.gui`) solo es visible con `Or(GetPlayer.GetGovernment.HasRule('profit_trade_routes'), GetPlayer.IsLandedRuler)`, y sin el botón no hay atajo.
- Duque de Bohemia: rutas, Crear ruta, rutas por encargo, el mercado con peaje y necesidades, Ver el mercado («Market window, not read yet») y «Your Holdings: 5, collapsed» se leen. Crear ruta deja el mod mudo hasta Escape, y el aviso del planificador llega al cerrarlo: el planificador cambia el modo de la GUI (`meta_info` oculto).
- Ctrl+2 no hace nada con un gobernante: es Experiencia comercial (`tab_2`, solo `CanPlayerUseProfitMode`); Mercaderes clientes es Ctrl+3 (`tab_3`). KEYS y ATAJOS lo dicen ahora.
- Segunda parte: Ctrl+3 abre Mercaderes clientes con sus decisiones, el orden y el mercader («Aspiring Business, without charter. Tribute: +0.0»); Intro despliega las posesiones («expanded») y se leen al final de Tus mercados por prioridad («Priority 1: Praha. Needs: 1»). Una posesión decía cuántas necesidades tenía pero no cuáles: ahora dice sus nombres (tercera parte, arriba).

## Prueba del jugador de la tercera parte (sesión 11e8fbdf, 8 de diciembre de 2026)

- Encargar una ruta comercial funciona de principio a fin: mercado elegido, categorías y bienes con su balance y si se pueden elegir, «Misc.», el bien elegido («Chosen: Wine»), efectos, respuesta («Will accept, score +34»), coste y Ctrl+Intro («Sending: Commission Trade Route» y la notificación del juego «Trade Commission Signed»). La ruta aparece después en «Your Commissioned Routes».
- Las posesiones dicen sus necesidades en la primera visita. Volver a una ya leída o reabrir F5 las dejaba mudas: corregido con la condición de la marca (arriba).
- Pedido del jugador tras la prueba: «Es importante que coloques los elementos secundarios y el principal en una sola fila, ya que la lista de bienes a elegir es enorme. Alcohol -25, beer, wine, en una sola línea. También las teclas home y end deben saltar al inicio y final». Ver «Una línea por categoría» abajo.

## Una línea por categoría (`NestedRows.inline`)

- **Implementado**: cada categoría es una sola línea con lo que le falta al mercado y los nombres de sus bienes («Cereales: faltan 2,3. Trigo, Arroz»). Arriba y Abajo cambian de línea, también desde un bien; Derecha entra en los bienes y los recorre (en el último lo repite), Izquierda retrocede y desde el primero vuelve a la línea. Los «Varios» son una línea por lado (bienes básicos solos en su categoría y los demás), cada una con un padre de un solo elemento (`DataModelFirst(GetBasicNeedTradeGoodCategories, 1)`) y, si el lado no tiene bienes, oculta.
- Motor: `NestedRows(inline=True)` (hijos obligatorios, sin acciones fijas ni despliegue). El padre no despliega con Abajo; `{clave}_right`, `{clave}_left` y el resolutor `/prev` (destino de Arriba desde un hijo, resuelto donde INDEX es el padre) van en el padre; los hijos llevan Arriba/Abajo hacia `/prev` y `/next` y Derecha/Izquierda entre ellos. `focused_unfolded` cuelga widgets del padre enfocado (el lector) y `ready` retrasa la publicación de la línea hasta que el lector termina.
- Los nombres se leen con `list_text` (prefijo `aac_tk_gn`, común a todas las líneas) como las necesidades de las posesiones: la marca escribe el dueño enfocado (generación y nombre de la categoría, o la clave de los «Varios») con la condición «aún no marcado», y la puerta del lector compara ese dueño, sin el INDEX del padre. La línea no se dice hasta tener los nombres; si el lector agota su tiempo, «Bienes sin leer». Volver a la última línea leída la dice al momento.
- Inicio y Fin (`Category(edges=True)`): principio y final de la ventana desde un dato fijo, una línea, un bien o una fila de mercado. Para lo último, `Sheet.row_widgets` añade Inicio y Fin a las filas de `Rows` en categorías con `edges` (ninguna otra hoja las tenía). La categoría entra en `campaign_sheets.FILTER_VIEWS`: mientras la ventana tiene el foco se cede el receptor nativo de Inicio (`go_to_capital`, en `timeline_widget`) y el de X; la prueba de `FILTER_VIEWS` acepta ahora bordes sin restablecer.
- Arnés: `MARKERS` reconoce `_prev`. `test_choose_market_and_good_then_commission` recorre las líneas, los bienes con Derecha e Izquierda, Arriba desde un bien, Inicio y Fin desde cada tipo de fila y la relectura inmediata.
- Traducción: «Bienes sin leer» → «Goods not read».

### Prueba del jugador (sesión 589608d3)

**Prueba del jugador** (sesión 589608d3, 8 de diciembre de 2026, 17:54–18:03 UTC: «Revisa, lo probé»). **Confirmado por el jugador**: las líneas por categoría («Alcohol: missing 25.0. Beer, Wine.», «Cereals. Need fulfilled. Grain, Millet, Rice.», «Comforts: missing 40.0. Cheese, Fruit, Olive Oil, Honey, Tea.», «Luxury Items. Ceramics, Glass, Jewelry, Lacquerware, Silk.», «Misc.: Stone.» y «Misc.: Salt, Dyes, Alum, Medicaments, Incense, Books & Paper.»), Derecha e Izquierda por los bienes (con balance y «Not available»; Mayús+V dice el motivo), la repetición en el último bien y en la línea, Izquierda desde el primer bien a la línea, Abajo desde un bien a la línea siguiente, Intro sobre Wine («Chosen: Wine.», después «Wine, chosen.») y el encargo completo («Sending…», «Trade Commission Signed», «Your Commissioned Routes: 1. The Bohemian Wine Route»). Ninguna línea tardó en decirse ni apareció «Goods not read». Las posesiones de F5 se leen también al volver a ellas (Doudleby, Plzeň, Boleslav y Praha, 17:56:18–17:56:33): **corrección confirmada**. Dos revisiones no llegaron a `debug.log` (10 y 28): el jugador pulsó otra vez antes de que el emisor sacara la anterior y la nueva la sustituyó en el buzón (en la 10, el emisor acababa de sacar una sonda AACZ1); es el comportamiento previsto. Sin `console.cpp:1245`; `error.log` solo con `00_debug_interactions.txt` del juego al abrir el menú de interacciones. **Sin probar**: Inicio y Fin, y Arriba desde un bien sin pulsar otra tecla enseguida.
