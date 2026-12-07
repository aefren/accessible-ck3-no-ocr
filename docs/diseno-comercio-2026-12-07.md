# Diseño: ventana Comercio (F5) (7 de diciembre de 2026)

Pedido del jugador (7 de diciembre de 2026, captura de la ventana Comercio en la pestaña Rutas comerciales: «Vamos a
implementar la ventana F5. Evalúa una implementación fiel a lo que se ve en la vista F5»). **Sin código todavía.**
Este documento recoge lo **investigado** (archivos de CK3 1.21.1.1, `ck3.exe` y código del mod); nada está
implementado ni probado en el juego. Lo que no se pudo comprobar se marca «sin verificar».

## 1. Estado actual

- Desde CK3 1.21, F5 abre **Comercio** (`trade_window`, `game/gui/window_trade.gui`, 3.856 líneas) y la Corte pasó a
  F6 (port 0.9.0: «F5 Comercio (sin lectura)»). La hoja de la Corte (`court_sheet.py`, AACK1) sigue a su ventana,
  no a la tecla, y su docstring aún dice «F5».
- **Ningún módulo trata `trade_window`** (sin referencias en `tools/` ni en `companion/`). Al pulsar F5 solo puede
  sonar el aviso genérico de ventana sin lectura; no lo he comprobado en un registro.
- Lo único relacionado que ya existe: Mi señorío (F2) agrupa el dominio por mercados (`TradeMarketGroup`,
  `realm_sheet.py`) pero no lee sus necesidades; la hoja de confirmaciones (`game_dialog_sheet`, tipo `base_dialog`)
  ya lee las confirmaciones de `CreateCommandPopup`; y el detalle de decisión (AACQ1) ya se abre desde
  `OnDecisionClick` en la hoja de la casa.

## 2. Qué hay en pantalla y de dónde sale

La captura es la **perspectiva de gobernante**: duque o superior con tierras (`GetPlayer.IsLandedRuler`) y sin
modo de beneficio (`Not( CanPlayerUseProfitMode )`, que es la perspectiva de mercader). De arriba abajo:

1. **Cabecera** «Trade» (`TRADE`) y la X (`ToggleGameView( 'trade_window' )`).
2. **Pestañas** (atajos nativos Ctrl+1…3): «Trade Routes» (`SetShowTradeRoutes`), «Trade Experience» (solo
   mercader, `CanPlayerUseProfitMode`) y «Client Merchants» (solo con tierras, `IsLandedRuler`). En la captura
   salen la primera y la tercera.
3. **Pestaña Rutas comerciales** (`IsShowTradeRoutes`), dentro de un desplazamiento:
   - «Your Distribution Routes (0/1)» (`YOUR_DISTRIBUTION_ROUTES_TITLE`, con el número actual y el máximo); su
     tooltip es el desglose del máximo (`TradeWindow.GetCharacterMaxTradeRoutesTooltip`).
   - Lista de rutas de distribución (`TradeWindow.GetDistributionRoutes`, `widget_distribution_trade_route_item`):
     nombre (`TradeRoute.GetNameNoTooltip`), cada bien con su cantidad vendida (`TradeRoute.GetTradeGoods`,
     `GetSellAmountForGood|V1^`, solo los que tienen transacciones), modificadores temporales
     (`TradeRouteItem.GetTimedModifiers`, iconos con tooltip), «Edit Route» (`TradeWindow.EditTradeRoute`, abre el
     planificador; desactivado en rutas por encargo) y «Remove Route» (`CreateCommandPopup(
     TradeRoute.DestroyTradeRouteCommand )`, visible si el comando es válido).
   - Vacía: «No Distribution Routes» (`NO_DISTRIBUTION_ROUTES`).
   - **«Create Route»** (`create_profit_route`, `button_primary_big`): `TradeWindow.PlanNewTradeRoute`, activo con
     `CanPlanNewTradeRoute`, motivo en `GetPlanNewTradeRouteDisabledTooltip` y tooltip
     `TRADE_WINDOW_CREATE_ROUTE_BUTTON_TT`.
   - «Your Commissioned Routes (0)» (`YOUR_ISSUED_COMMISSION_ROUTES_TITLE`, si `CanIssueCommissionRoutes`) y su lista
     (`GetIssuedCommissionRoutes`, `widget_commission_trade_route_item`): nombre, bienes, «N unidades de …»
     (`COMMISSION_ROUTE_TRADE_GOOD_FLAVOR_TEXT`), modificadores, el mercader que la lleva (`TradeRoute.GetOwner`),
     «Ends in …» (`TRADE_ROUTE_COMMISSION_ENDS_IN`) y «Remove Route». Vacía: «Commission a Route from one of your
     Client Merchants…» (`NO_COMMISSION_ROUTES_RULER_PERSPECTIVE`).
   - «Your Trade Markets» (`YOUR_TRADE_MARKETS_TITLE`) y cada mercado (`TradeWindow.GetRelevantTradeMarkets`,
     `vbox_relevant_trade_market_item`):
     - cabecera (`button_trade_market_group_header`, `shared/trade_needs.gui`): nombre del mercado; icono de peaje
       si el mercado es tuyo (`TradeMarket.GetTollLevelForCharacter( GetPlayer )`, la Meathian Market de la
       captura); «Unmet Needs:» con hasta 5 iconos de bien o categoría (`TradeMarket.GetRealmNeeds`) y «+» si hay
       más. Cada icono tiene un tooltip con lo que falta (`TradeMarketRealmNeed.GetTotalUnmet`), las posesiones que
       lo necesitan y si un monopolio lo explota (`widget_market_need_holdings_tooltip`). El clic abre la ventana del
       mercado (`ToggleGameViewData( 'trade_market_window', TradeMarket.Self )`);
     - «Your Holdings», plegable (`RelevantTradeMarket.ToggleExpanded`): cada posesión con su prioridad en el mercado
       (`GetMarketPriority|O`, «1st»), el nombre de la provincia y hasta 8 necesidades
       (`RelevantTradeMarketHolding.GetNeeds`) con tooltip de necesidad total, ya cubierta y pendiente
       (`trade_needs_column_tooltip`).
   - Sin mercados: `TRADE_WINDOW_NO_RELEVANT_TRADE_MARKETS`.
4. **Pestaña Mercaderes clientes** (`IsShowClients`, contexto `TradeWindow.GetClientCharacterList`):
   - botones de decisión «Invite Merchants» y «Sponsor Merchant Company» (si se muestran;
     `TradeWindow.OnDecisionClick`);
   - «Client Merchants», «Sorted by company size»;
   - cada cliente (`hbox_trade_client_list_item`): nombre, tamaño de la compañía (ley con la marca `company_size`),
     tributo que paga (`ClientCharacterList.GetTaxContribution`, con desglose) y las interacciones por nombre:
     `suzerain_modify_tributary_contract_interaction`, `grant_merchant_charter_interaction` /
     `revoke_merchant_charter_interaction` y el botón «Commission Trade Route»
     (`commission_trade_route_interaction`);
   - vacía: `TRADE_WINDOW_CLIENTS_EMPTY` (invitar mediante la decisión).

Los iconos de bienes son texturas (`TradeGoodType.GetSmallIcon`), no iconos de texto: la hoja dice su nombre
(`TradeGoodType.GetName`, `TradeGoodCategory.GetName`). El mapa cambia al modo «Trade Markets» y su tooltip (la
captura) es del mapa, no de la ventana.

**Perspectiva de mercader** (fuera de la primera fase, dicho expresamente): barra de estadísticas (bienes y mercados
por ruta, competitividad, presión competitiva, longitud máxima, puestos comerciales), botón y ventana de
competidores, rutas de beneficio con gráfico de beneficios e historial, lista de comerciantes y pestaña Experiencia
comercial.

## 3. Lo que se abre desde F5

| Acción | Destino | Lectura hoy |
|---|---|---|
| Create Route / Edit Route | Planificador (`trade_route_planner_window`, 2.986 líneas) | **Ninguna** |
| Clic en un mercado | Ventana del mercado (`trade_market_window`, 4.316 líneas: necesidades, compradores, vendedores, peajes, rutas, títulos) | **Ninguna** |
| Remove Route | Confirmación del juego (`CreateCommandPopup`) | Sí (`game_dialog_sheet`) |
| Invite Merchants / Sponsor | Detalle de la decisión | Sí (AACQ1) |
| Commission Trade Route | Interacción con elección de mercado y bien (`interaction_trade_market.gui`) | **Ninguna** (`interaction_sheet` no lee sus listas) |
| Contrato tributario, carta | Interacciones de personaje | Interacción genérica (sin comprobar estas dos) |
| Persona | Ficha F1 | Sí |

Cada Intro que lleve a una ventana sin lectura debe decirlo, no dejar al jugador ante una ventana muda.

## 4. Hallazgos técnicos

1. **Intro y Alt+C nativos en «Create Route»**: `button_primary_big` los hereda y llama a `PlanNewTradeRoute`. Sin
   cederlos con `enabled` mientras la hoja tiene el foco, Intro abriría el planificador sin anunciarse. Las teclas
   Ctrl+1…3 se conservan (cambian de pestaña, como en la Corte). Las dos subventanas de mercader también heredan
   Intro en su botón de cerrar.
2. **El planificador no tiene en su GUI ninguna función para añadir un mercado**: tiene `ClearTradeMarkets`, pero las
   paradas se ponen con clics en el mapa (`TRADE_ROUTE_PLANNER_MARKET_STOP_HINT`). En `ck3.exe` aparecen
   `AddTradeMarketToRoute`, `RemoveTradeMarketFromRoute` y `RouteContainsTradeMarket` **junto a** funciones de GUI
   del planificador (`HasCurrentNeedsMarket`, `HasEnoughTradeMarketsOnRoute`, `GetCurrentNeedsMarket`); por eso es
   probable que sean funciones de `TradeRoutePlanner` utilizables desde la GUI. **Sin verificar**: ninguna GUI del
   juego las usa, así que `check_engine_api` no puede comprobar su tipo ni su aridad, y el volcado de `data_types`
   (septiembre de 2026) es anterior al comercio.
   - Si funcionan, crear una ruta no necesita el mapa.
   - Si no, la única vía es la excepción autorizada del **clic de mapa sintético** (AGENTS.md, 0.4.4): pedido por
     una tecla, posición fijada por el juego (`PanCameraTo` sobre el mercado), solo sobre mercados permitidos y
     comprobado después (`GetTradeMarketsOnRoute`). Esa excepción solo vale si no hay función de interfaz, así que la
     sonda va primero.
3. **Rutas de distribución** (el caso del jugador): unen exactamente 2 mercados (`MAX_TRADE_MARKETS_ON_DISTRIBUTION_ROUTE
   = 2`) tuyos o de tus vasallos, solo con bienes básicos, y las crea un duque o superior. Los candidatos naturales
   salen de `GetRelevantTradeMarkets`, pero esa lista **solo trae mercados donde tienes posesiones**, no los de
   vasallos. Para estos quedan los iconos del mapa (`TradeMarketIcon` en `map_icon_layer.gui`, por casillas, como
   los lugares del planificador de actividades) o el clic de mapa.
4. **Planificador fuera del modo normal (probable)**: ocupa el 100 % en la capa `royal_court`, como la corte real,
   que necesitó `gui_mode=True`. Se confirma con `modo=` en la sonda AACZ1. Su confirmación
   (`confirm_trade_route_confirmation_popup`) es un `confirmation_popup`, que deriva de `base_dialog`: probablemente
   la lea ya `game_dialog_sheet` (sin verificar), igual que el diálogo de cerrar el plan
   (`CLOSE_TRADE_ROUTE_PLANNER_DIALOG_*`).
5. **Límite de expresiones**: el anidamiento natural (mercado → necesidades → posesiones → necesidades) haría crecer el
   cursor con el cuadrado de las filas, como la vista de condado (unos 478.000 caracteres). Propuesta: pocos niveles
   con `NestedRows` y el plegado nativo, y las necesidades completas en Mayús+V en vez de filas hijas.
6. **Traducción desde el primer día**: el jugador juega en inglés; las frases van a un catálogo `gui_phrases_english_*`
   y la superficie entra en `TRANSLATED_OUTPUTS` (`test_translated_surfaces_have_no_spanish_left`).

## 5. Propuesta de hoja F5 (perspectiva de gobernante)

Hoja de pestaña principal (`main_tab_sheet.adapt_root`, como la Corte), categorías ligadas a las pestañas nativas.
Ejemplos en inglés, que es como sonaría con el juego en inglés.

**Rutas comerciales**
- «Your Distribution Routes: 0 of 1». Mayús+V: el desglose del máximo.
- Cada ruta: «Wine route. Goods: Wine 3.5, Salt 2. Modifiers: 2». Mayús+V: los modificadores con su descripción.
  Acciones (como los puestos de la Corte): «Edit Route» (Intro abre el planificador; «not available» y motivo en
  rutas por encargo) y «Remove Route» (Intro abre la confirmación del juego, ya leída). Vacía: «No Distribution
  Routes».
- «Create Route», o «Create Route, not available» con el motivo en Mayús+V. Intro llama a `PlanNewTradeRoute`.
- «Your Commissioned Routes: 0» y cada ruta: nombre, bienes, unidades, mercader, «Ends in …»; acción «Remove Route».
  Vacía: el texto nativo.
- «Your Trade Markets». Cada mercado: «The Meathian Market. Toll: Low. Unmet needs: Wine, Cloth, Wood, Jewelry, Dyes
  and 2 more». Mayús+V: cada necesidad con lo que falta y si la explota un monopolio. Intro abre la ventana del
  mercado (anunciada como sin lectura hasta la fase 3). Debajo, la acción «Your Holdings: 3, collapsed» (Intro
  pliega o despliega con `RelevantTradeMarket.ToggleExpanded`) y, desplegadas, «1st. Dubhlinn. Needs: Wine,
  Salt». Mayús+V en una posesión: necesidad total, cubierta y pendiente de cada bien.

**Mercaderes clientes** (solo con tierras)
- Las dos decisiones, si se muestran: título y «not available»; Intro abre su detalle.
- «Client Merchants, sorted by company size».
- Cada cliente: «Name. Company size: Small. Tribute: 1.2». Mayús+V: la ley y el desglose del tributo. Intro abre su
  ficha; acciones: modificar contrato, conceder o revocar la carta, «Commission Trade Route» (con su motivo si no es
  válida; la interacción que abre aún no se lee). Vacía: el texto nativo.

## 6. Fases propuestas

0. **Sonda de carga** (antes de diseñar el planificador): un widget inerte dentro del planificador con
   `TradeRoutePlanner.AddTradeMarketToRoute( GetPlayer.GetCapitalLocation.GetTradeMarket )` (esa expresión ya da un
   `TradeMarket` en `map_icon_layer.gui`), instalar y arrancar hasta el menú y buscarlo en `error.log` (CK3 carga ahí
   toda la GUI). Repetir con `RemoveTradeMarketFromRoute` y `RouteContainsTradeMarket`. Decide si hace falta el clic
   de mapa.
1. **Hoja F5** (sección 5): lectura fiel y acciones de la perspectiva de gobernante. Por sí sola no deja crear rutas:
   «Create Route» llevaría a un planificador mudo.
2. **Planificador para rutas de distribución**: paradas (2 mercados de `GetRelevantTradeMarkets`, más los de vasallos
   por iconos o clic de mapa), bienes básicos (`GetBasicNeedTradeGoodCategories`, necesidades recomendadas
   `GetRecommendedNeeds`), necesidades que cubre la ruta (`GetRouteNeeds`), longitud, mercados y capacidad,
   «Confirm» (`ConfirmTradeRoute`) y «Cancel» (`Close`). Es el mínimo con sentido para el jugador de la captura
   (duque, 0 de 1 rutas, dos mercados).
3. **Ventana del mercado**: pestañas de necesidades, compradores y vendedores, peajes (cambiar el peaje si el mercado
   es tuyo: `ChangeTollLevelCommand`), rutas y títulos.
4. **Interacción de encargar ruta** (`interaction_trade_market.gui`: mercados disponibles, bien, monopolio y peaje) y
   la perspectiva de mercader.

## 7. Sin verificar

- Tipo y aridad de `AddTradeMarketToRoute` y compañía (fase 0).
- Que el planificador cambie el modo de la interfaz y que su confirmación la lea `game_dialog_sheet`.
- Que los iconos `TradeMarketIcon` existan fuera de la vista (no se confirmó tampoco con las actividades).
- Qué anuncia hoy F5 (sin registro).
- Si `TradeWindow.OnDecisionClick` abre el detalle de decisión como `DynastyHouseView.OnDecisionClick` en la hoja de la
  casa (mismo patrón, probable).
- Las dos interacciones de clientes con la interacción genérica.
