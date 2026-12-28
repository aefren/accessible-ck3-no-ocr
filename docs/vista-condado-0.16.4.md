# Vista de condado: cultura y rito en el Resumen, y opinión actual (0.16.4)

28 de diciembre de 2026. Pedido del jugador: «se ve el rito, cultura y eventos, como lo de great banket, al final, después de los recursos de la provincia. Propongo mover esto a la zona de summary y sacarlo de county statistic. […] De paso revisa si se están mostrando todos los tooltips».

Estado: **probado en parte en una partida** (cultura, rito, modificadores y opinión actual). Falta Intro sobre un bien producido.

## Orden

El Resumen queda: condado, titular, **cultura, rito, modificadores del condado**, títulos de iure y el resto. Las estadísticas se quedan con opinión popular, control, prosperidad, producción, necesidades y facción. El rito dice «distinto del tuyo» cuando la fe es la misma y el rito no.

## Fallo encontrado: la opinión popular era la base

La hoja leía `CountyDataBreakdowns.AccessOpinion` como opinión actual. En CK3 1.21 ese desglose es el del **valor base** (Baseline), al que la opinión tiende poco a poco. La actual es `County.GetCurrentOpinion`. En la captura del jugador Leinster marca 11 y la voz había dicho +14; Athlone marcaba 12 y la voz dijo −6. Mi señorío (F2) ya usaba el valor correcto.

## Tooltips comparados con `window_county_view.gui`

| Dato | Antes | 0.16.4 |
|---|---|---|
| Opinión popular | Base como si fuera la actual | Actual, efectos de su nivel, base y cambio mensual con sus desgloses |
| Control | Valor y cambio mensual | Además, efectos del nivel y control base con su desglose |
| Prosperidad | Valor y progreso | Además, sus efectos |
| Modificadores del condado y de la posesión | Efectos | El tooltip de la ventana (`GetSingleModifierTooltipData`), para el tiempo que queda |
| Cultura | Aceptación | Además, herencia e idioma |
| Rito | Nombre y fe | Además, si es el principal y su descripción |
| Producción | Solo la cantidad | Intro despliega de dónde sale cada bien |
| Tamaño del asentamiento | Cambio mensual | Además, desglose del tamaño base y suministro de alimentos |
| Botín | Solo el valor | Desglose |

## Lo que sigue sin leerse

- **Desglose del impuesto** (`Holding.GetTaxBreakdownTooltip`): la navegación evalúa el modelo aunque la baronía no tenga posesión, y no se sabe si la función admite una posesión nula. Un nulo puede cerrar el juego.
- Producción: el balance del mercado de cada bien (se lee en la ventana del mercado) y la ficha de los bienes posibles.
- Cultura y rito: era, fascinación, cabeza cultural, cabeza del rito y divergencia. Están en sus ventanas.
- Los efectos de los demás niveles en las barras de opinión, control y tamaño.

## Sin explicar

En el desglose de la opinión base, «Dubhlinn (County): −8» solo contiene «Dread: −1». Lo mismo pasa en Leinster (+9, con +5) y Athlone (−9, con −1). El mod recorre todo lo que da `GetSubValues`. No se sabe si el tooltip nativo muestra más.

## Qué probar

1. Alt+X dos veces sobre Dubhlinn y bajar en el Resumen: titular, cultura, rito y modificadores.
2. Mayús+V sobre «Great Banquet» en Leinster: efectos y tiempo que queda.
3. En Estadísticas, la opinión popular con su valor actual y hacia cuál tiende; Intro para sus causas.
4. Intro sobre un bien producido.
