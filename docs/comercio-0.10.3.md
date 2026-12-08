# Comercio 0.10.3: ventana del mercado y planificador de rutas

Pedido del jugador (8 de diciembre de 2026, tras confirmar la 0.10.2): «hay que continuar con la vista de view market y el
planificador»; diseño en [diseno-mercado-planificador-2026-12-08.md](diseno-mercado-planificador-2026-12-08.md) y, tras
él, «Empieza la implementación».

## Ventana del mercado (`trade_market_sheet`, AACTM1, `aac_tm_`)

`window_trade_market.gui`, raíz `trade_market_window`. Apertura `IsGameViewOpen('trade_market_window')`, capa `maintab`,
lado `any`, antes que el ejército (y que el planificador: el planificador abre mercados encima con `ToggleGameViewData`).
No cambia el modo de la interfaz (sesión 589608d3). Instalador: bloque propio `$script:TradeMarketFiles` con su inventario
`BeforeTradeMarketFiles`, como las interacciones de mercado.

- **El mercado** (Inicio y Fin): dueño (`TRADE_MARKET_OWNER_NAME`, Intro abre su ficha), capital
  (`TRADE_MARKET_CAPITAL_LABEL`, sin condición, como la cabecera nativa: `HasTradeMarketCapital` es de `Title`), prosperidad
  media, peaje (`GetTollLevelForCharacter( GetPlayer )`) e ingresos de peaje si es tuyo; si es tuyo, cada nivel de
  `GetAllTollLevels` con lo que paga el dueño de la ruta, lo que recibe el del mercado (`TOLL_EFFECT_*`) y los ingresos
  previstos (`GetPredictedTollIncome`), «actual» y «elegido» (Intro: `SetSelectedTollIndex`, como las flechas de la
  subventana), y «Cambiar la política de peaje» (Intro: `CreateCommandPopup( ChangeTollLevelCommand )`; el botón nativo
  cede Intro y Alt+C); puestos comerciales, rutas de distribución y de beneficio con su dueño.
- **Los bienes** (Inicio y Fin): una línea por categoría con el modo en línea de la 0.10.2 (`NestedRows(inline=True)` y
  lector `list_text` `aac_tm_gn`): balance de la categoría si es negativo, «Lo necesitan tus posesiones», «Monopolio» y los
  nombres; Derecha e Izquierda por los bienes con su balance (sin balance, «No se comercia en este mercado» en Mayús+V);
  Intro: `SetSelectedTradeGoodType` con su sonido y la animación `market_window_refresh`, como el clic. «Varios» por lado,
  con `available` y no `visible`: un grupo vacío al final de la categoría dejaba a Abajo desde la última línea en «Ninguno».
- **Pestañas** (Ctrl+1…3 nativas): cada una empieza por el bien elegido (flujo de superávit o déficit; precios en
  Mayús+V) o «Elige un bien». Necesidades: «Tus posesiones, activado» (Intro: `ToggleNeedsListScope`) y la lista nativa
  `TradeNeedsList.GetHoldings` por prioridad, saltando las ocultas y con la fila de las agrupadas («3 posesiones sin
  necesidades»). Compran y Venden: los mercaderes de `GetActiveSideMerchants` con la cantidad (Intro abre su ficha).

**Riesgo evitado**: la primera versión de Necesidades usaba `GetPlayerUnmetNeedsForGood( TradeGoodType.Self )`. El
resolutor de la primera fila de la hoja evalúa el tamaño de cada modelo en la raíz, también sin bien elegido, y ahí
`TradeGoodType` es nulo (contexto `GetSelectedTradeGoodType` de la raíz): la prueba lo detectó (`NameError` en
`aac_tm_work`). Ahora todo lo que lee `TradeGoodType` va en la fila del bien, que solo existe con uno elegido, y la lista
de posesiones sale de `TradeNeedsList`, que existe siempre.

**Nombres comprobados**: cada `Tipo.Función` de la salida que no está en la ventana nativa aparece en otra GUI o en la
localización inglesa (`TollLevel.GetRouteOwnerTollRate`, `GetPredictedTollIncome( TollLevel.Self )`, `Holding.GetName`…).

## Planificador de rutas (`trade_planner_sheet`, AACTP1, `aac_tp_`)

`window_trade_route_planner.gui`, raíz `trade_route_planner_window`. Cambia el modo de la interfaz (`gui_mode`, todas las
clases) y no tiene `_show`/`_hide`: latido en la ventana y vigilante en el HUD (`beating`, `fresh`), como pretendientes;
apertura `aac_tp_open`. Sustituye a la sonda inerte de la fase 0 (`trade_sheet.adapt_planner`, retirada) y al aviso
«Planificador de rutas, todavía sin lectura». El archivo ya iba en `$script:TradeFiles`.

- **La ruta**: tipo (distribución o beneficio; nueva, editando con o sin cambios), paradas con su máximo
  (`GetTradeMarketsOnRoute`, `GetMaxTradeMarketsOnRoute`, «Faltan mercados» sin `HasEnoughTradeMarketsOnRoute`), cada
  parada (Intro: `RemoveTradeMarketFromRoute`), el mercado de tu capital (Intro: `AddTradeMarketToRoute`; si ya está, el
  motivo), longitud con su máximo (desgloses nativos `GetCurrentRouteLengthBreakdown` y `GetMaxRouteLengthBreakdown`) y, en
  su fila, el aviso del juego si es demasiado larga, capacidad, beneficio actual (ruta existente) y previsto (nueva o en
  edición).
- **Comprobación de añadir y quitar**: el widget `aac_tp_checker` guarda cada 0,1 s el número de paradas mientras no hay
  comprobación pendiente; Intro anota el nombre y la comprobación (`then` de la acción), y 0,3 s después
  (`trigger_when`) se dice «Añadido: X» / «No se ha añadido: X» (o «Quitado» / «No se ha quitado») con las paradas. Así una
  prueba del jugador dice si las tres funciones de la fase 0 tienen efecto.
- **Los bienes**: transportados con «principal» y su beneficio previsto (Intro: `RemoveTradeGoodTypeFromRoute`, el clic
  secundario nativo), «Añadir el bien elegido» (`CanAddSelectedTradeGoodTypeToRoute` / `AddSelectedTradeGoodTypeToRoute`),
  los otros bienes negociables de la ruta sin los que ya lleva (`GetRecommendedTradeGoodTypes`, Intro:
  `AddOrReplaceTradeGoodType`), las necesidades principales (`GetRecommendedNeeds`, Intro:
  `SetSelectedTradeGoodTypeReplacingCarriedGood`) y todos los bienes en líneas por categoría (lector `aac_tp_gn`).
- **Confirmar**: Ctrl+Intro con `ConfirmTradeRoute` según `IsValidCommand( CreateTradeRouteCommand )` o
  `EditTradeRouteCommand` (el motivo con `GetCommandDesc`), o `Close` en una ruta en edición sin cambios. Cada comando se
  evalúa en un guardián solo en su caso (`command_guards`: crear sin editar, editar editando) y Ctrl+Intro lee
  `aac_tp_create_ok` / `aac_tp_edit_ok`. Ceden Intro y
  Alt+C los dos Confirmar y el Cerrar (`CLOSE_LABEL`); el Descartar (solo Escape) no. Ceder el Cerrar apaga también su
  Escape: la hoja pone un botón propio con Escape en ese mismo caso (`aac_tp_escape`). La confirmación emergente del
  planificador es una raíz aparte (`foreign_roots`) y la lee la hoja de diálogos (`base_dialog`).

### Candidatos y sondas (retiradas tras la prueba)

`GetRelevantTradeMarkets` es de `TradeWindow`, no del planificador. Los iconos del mapa no sirven para elegir mercados:
en el planificador el clic en un mercado va por el clic de mapa del motor, no por la GUI, y un widget del mapa no tiene el
`TradeRoutePlanner`. Las sondas, cada una en su fila para que un fallo solo enmudezca la suya (y deje su nombre en
`error.log`, `pdx_data_factory`): `GetDataModelSize(GetTradeMarkets)` (global, en `ck3.exe` sin uso en la GUI),
`GetPlayer.GetTradeMarketDomainItems` y `TradeRoutePlanner.GetRouteNeedsMarkets`. Si `GetTradeMarkets` existe como lista
global de mercados, la siguiente entrega puede listar candidatos con `RouteContainsTradeMarket` y añadir con la
comprobación. El volcado `runtime/probe/logs/data_types/` es anterior a 1.21; `tools/prepare-probe.ps1` lo rehace en un
perfil aparte.

## Primera prueba del jugador (sesión 2f0a60d4)

«Listo. Revisa el registro. Hay partes en silencio», con una captura del planificador en el mapa (el Mercado de Bohemia en
la ruta y su vecino Moravia). Revisados `reader.jsonl`, `debug.log` y `error.log`; sin `console.cpp:1245`.

**Funciona**: en el mercado, dueño, capital, prosperidad, peaje, los seis niveles («Medium, current, chosen»), cambiar el
peaje, puestos y rutas; las líneas de bienes con Derecha, Izquierda, Intro («Chosen: Iron») y «, chosen»; Necesidades con la
lista por prioridad y las agrupadas («1 Holding with no Need»); Ctrl+1 y Ctrl+3. En el planificador, tipo, paradas, el
mercado de tu capital, capacidad, beneficio, las líneas de bienes y **añadir la capital**: «Added: The Bohemian Market.
Stops: 1» y después «, on the route». Con el primer mercado el juego llenó la ruta con 16 bienes («Carried goods: 16 of 16»).

| Silencio o error | Causa | Corrección |
|---|---|---|
| La fila de la longitud no se emitía (ni en `debug.log`), sin error | `GetCurrentRouteLength` y `GetMaxTradeRouteLength` solo están en la localización nativa (`\|V0`), de tipo desconocido | Desgloses nativos `…LengthBreakdown.GetFixedPointValue` (CFixedPoint); el aviso de demasiado larga en su fila (`too_long`) |
| Dos sondas mudas | `GetTradeMarkets` y `GetPlayer.GetTradeMarketDomainItems` no existen (`pdx_data_factory`) | Sondas retiradas; `GetRouteNeedsMarkets` dio 0 y 1 con la capital: mercados de la ruta con necesidades, no candidatos |
| Ctrl+2 mudo en el mercado (tres veces) | La pestaña Compran está deshabilitada sin excedente del bien (`enabled = HasBuyingSide`; era Hierro, en déficit) | Botones de la hoja con el motivo del tooltip nativo (Compran y Venden) y «Elige un bien» sin bien elegido; `shared_keys` tab_1…3 |
| ~130 «Trying to edit an invalid trade route» por segundo con el planificador abierto | `IsValidCommand( EditTradeRouteCommand )` en el `enabled` de Ctrl+Intro también en una ruta nueva (And no cortocircuita) | `command_guards` |
| «Data error in loc string» `TRADE_NEEDS_NO_NEED_…`, `TRADE_NEEDS_HOLDINGS_WITHOUT_NEED` | Leen `TradeNeedsList` / `TradeNeedsHolding` dentro de la localización: `Localize` no usa el contexto del widget | Textos armados con frases propias |

Al cerrar el planificador quedan seis «Trying to access Trade Markets when no Trade Route or Trade Route Draft exists»
(`trade_route_planner_window.cpp:926`) en el mismo segundo: la hoja aún lee las paradas mientras la ventana se cierra. Sin
efecto audible; no se corrige.

**Mercados candidatos**: el juego no tiene una lista global de mercados. La única lista nativa de pares es `GetBestTrades`
(`RecommendedGood` con `GetBestBuyMarket`, `GetBestSellMarket`, `GetExtraStopMarket` y `GetProfit`) con
`AddRecommendedTradeToRoute( RecommendedGood.Self )`, que añade los mercados de compra y venta. La ventana solo la muestra en
modo depuración (`vbox_best_trades`, «Best trades in range») y en rutas de beneficio; sin depuración, los mismos elementos
solo eligen el bien (`hbox_potential_trade_goods`), pero la lista se calcula igual.

**Mejores comercios** (decisión del jugador, «Si. Adelante.»): categoría `trades` entre la ruta y los bienes (Inicio y
Fin). «Comercios propuestos por el juego: N» (y `TRADE_ROUTE_PLANNER_NO_MARKETS_FOR_RECOMMENDATIONS` sin mercado de
partida) y una fila por comercio: bien, «Compra en A, vende en B» (con la parada extra según `IsExtraStopSell`, en
variantes: el mercado extra solo se lee si existe) y el beneficio previsto. Intro: `AddRecommendedTradeToRoute(
RecommendedGood.Self )` con la comprobación de paradas («Añadido: Seda. Paradas: 2»).

**Segunda prueba (sesión 83b69be9)**: en una ruta de distribución, «Trades suggested by the game: 0» antes y después de
añadir la capital, y `HasStartMarket` siguió falso con ella en la ruta (es el mercado de partida de las rutas de
beneficio). La lista es solo de rutas de beneficio: la categoría lleva ahora `available = IsInProfitMode`, como el panel
nativo. En la misma prueba se oyeron por fin la longitud («Route length: 0 of 10») y la fila de la parada («The Bohemian
Market, your capital»). Para un segundo mercado en una ruta de distribución no queda vía en la GUI: los iconos de mercado
del mapa (`TradeMarketIcon`) no tienen función de añadir, y el clic que añade es el del mapa del motor.

## Mercados del mapa

El jugador autorizó un clic de mapa sintético (8 de diciembre de 2026, «eSi. Autorizo.»), como ampliación de la excepción
del acantonamiento. En el modo de mapa de mercados el clic izquierdo en una provincia añade su mercado
(`TRADE_MARKETS_MAPMODE_TT_PLANNER_ADD`, de `PROVINCE.GetTradeMarket.GetMapModeClickTooltip`).

**Lista** (`trade_planner_sheet.icon_widgets`, dentro de la raíz `trade_market_map_icon` de `map_icon_layer.gui`): con el
planificador abierto (`IsGameViewOpen('trade_route_planner')`), un pulso de 0,3 s apunta el mercado en la primera de 12
casillas libres si no está ya: clave del título de su sede (`aac_tp_mk_kN`) y nombre (`aac_tp_mk_nN`), con variables
temporales para calcular una sola vez si ya está. Un único widget de tamaño 0: la raíz es un `flowcontainer` vertical
anclado por abajo. Diagnóstico sin mercados: iconos vivos y con estandarte. `tools/map_icons.py` aplica esta adaptación y
la de los lugares del planificador de actividades (las dos hojas escriben el archivo entero).

**Primera versión, con clic (sesión ef742488)**: Intro aparcaba el puntero, centraba la cámara en la sede
(`PanCameraTo`) y la compañera hacía el clic un 3 % del alto bajo el centro. La lista se llenó con nueve mercados vecinos,
la cámara se movió (sonidos de río en `debug.log`) y los dos clics se enviaron y devolvieron el cursor, pero el juego no
añadió ninguno (paradas: 1; no se abrió la ventana del mercado). Mayús+V dijo solo «Right-click to open the Trade Market
window», sin «Left-click to add».

**Ahora, sin ratón**: el clic sobraba. Con la clave guardada, el mercado es `GetTitleByKey(clave).GetProvince.
GetTradeMarket` (con la clave de la capital si la casilla está vacía, porque `Select_CString` no cortocircuita) e Intro
llama a `AddTradeMarketToRoute` con él, como con la capital, con la comprobación de paradas de 0,3 s. Cada fila dice «, tu
capital» y «, en la ruta»; Mayús+V lee `GetMarketTooltip` (ver abajo). Se retiraron el flujo del clic, `AACTC1` y
`station_model.MarketClick`.

**Prueba sin ratón (sesión 8a1fd8aa)**: la función responde («Already on the route» en la capital, «Not added» en los
demás), pero la lista se llenó con once mercados que la ruta no puede tomar y Moravia, el único válido, no entró. En la
captura del jugador solo Bohemia (en la ruta) y Moravia tenían estandarte y el color del modo de mapa. **Corregido sin
probar**: un icono solo ocupa casilla con `ShouldShowBanner` o `IsOnDraftRoute`, y la deja al perderlos (la lista sigue a
la ruta al añadir paradas). Sin ninguno: «Ningún mercado del mapa que la ruta pueda tomar», con el diagnóstico.

**Prueba siguiente (captura del jugador, 22:29)**: Moravia se añadió y se creó la ruta Bohemia–Moravia, pero la lista
seguía teniendo Nyitran, Lesser Polish, Silesian, Upper Silesian, Greater Polish, Kuyavian y Austrian: tienen estandarte y
el juego los rechaza. **Corregido y confirmado por el jugador** (sesión dd376a37, run 2f2e8c11, «Fue muy bien»: la lista solo tuvo Moravia y Bohemia, Intro añadió Moravia, «Paradas: 2», se creó la ruta Bohemia–Moravia y Mayús+V leyó el excedente de grano, el dueño y la capital; en `error.log`, solo los «Trying to access Trade Markets» del cierre y dos «Trying to edit an invalid trade route» al salir con Escape de la edición de la ruta, sin efecto audible): los distingue la indicación del clic del modo de mapa
(`GetMapModeClickTooltip`): en los que la ruta no puede tomar es solo `TRADE_MARKETS_MAPMODE_TT_PLANNER_RIGHT_CLICK`; en
los que sí, lleva además `…_PLANNER_ADD`, y en los de la ruta, `…_PLANNER_REMOVE`. Un mercado ocupa casilla si está en la
ruta o si su indicación no es solo la del clic derecho, comparada con `Localize` de esa clave. Dos widgets: el primero deja
la casilla al perder el estandarte; el segundo (`domicile_guard`) solo existe con estandarte o en la ruta, calcula la
indicación una vez en `aac_tp_mk_tip` y decide. Si el texto no coincidiera nunca, la lista quedaría como con el
estandarte solo.

**Mayús+V** (petición del jugador: la indicación «Left-click to add… Right-click…» es una mala indicación sin ratón): lee
`TradeMarket.GetMarketTooltip`, la ficha que el modo de mapa enseña bajo el nombre (`TRADE_GOODS_MAPMODE_TOOLTIP`:
excedentes, dueño, capital), sin la línea de los clics.

## Pruebas

`tests/test_trade_market_sheet.py` (7) y `tests/test_trade_planner_sheet.py` (6): auditoría y generación, filas del mercado
y elección de peaje, mercado ajeno sin peajes, líneas de bienes con Inicio, Fin y el borde final, pestañas con la lista
nativa, compradores; filas de la ruta con la comprobación de añadir y de quitar, el rechazo del juego, bienes y
confirmación con Ctrl+Intro, Escape sin cambios. `test_trade_sheet` pierde la prueba de la sonda; `test_sheet_engine`
registra `trade_market` y `trade_planner` antes del ejército y sus categorías con bordes en `FILTER_VIEWS`.

Tras la prueba: `test_trade_planner_sheet` (7: la longitud demasiado larga y el comando de editar nunca evaluado en una
ruta nueva) y `test_trade_market_sheet` (9: los motivos de las pestañas y los mensajes de necesidades).

Mercados del mapa: `test_trade_planner_sheet` (13: casillas de los iconos sin repetir y nada con el planificador cerrado;
Intro añade con la comprobación y dice si ya está en la ruta; el rechazo del juego) y `test_station_probe` (el
`map_icon_layer.gui` generado con las dos adaptaciones). Las pruebas de versión esperan `0.10.3-experimental`.

## Sin comprobar

- Las correcciones de la prueba: la longitud, los motivos de Ctrl+2 y Ctrl+3, el error de cada fotograma.
- Las paradas (el jugador no bajó a ellas; el tipo de los elementos de `GetTradeMarketsOnRoute` se supone `TradeMarket`) y
  `RemoveTradeMarketFromRoute`.
- La lista de compradores, los bienes recomendados, Ctrl+Intro y si la hoja de diálogos lee la confirmación emergente.
- `test_expression_budget` sigue con el fallo previo de la vista de condado (447.619 y 478.066 caracteres, igual en HEAD).
