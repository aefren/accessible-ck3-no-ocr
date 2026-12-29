# Inventario, linaje, conversión y personalizar título: 0.21.0

Pedido del jugador: un lote de cuatro ventanas que reutilizaran piezas de otras, para probarlas de una vez. Son cinco hojas, porque el inventario abre el detalle de cada artefacto. No hay teclas globales nuevas.

## Uso

- **Inventario** (F1, Identidad, «Inventario y artefactos»). Re Pág y Av Pág cambian de categoría: casillas, artefactos, artefactos de la corte, derechos, y orden y encargos.
  - Casillas: Intro filtra la lista por los que caben y pasa a ella; Ctrl+Intro quita el equipado.
  - Artefactos: Intro abre el detalle; Ctrl+Intro equipa o quita. Inicio y Fin, a los extremos.
- **Un artefacto**: dueño, efectos, durabilidad, creador, descripción, acciones, historia y quién tiene derecho sobre él. Intro sobre el dueño abre su ficha y cierra el detalle y el inventario. Intro sobre «Destruir», robar, declarar la guerra o retar abre la ventana del juego para confirmarlo.
- **Linaje** (F1, Identidad, «Linaje»): los personajes que has jugado y el actual. Mayús+V, fama, devoción, guerras y actividades.
- **Convertirse a otra fe** (vista de la fe, Acciones): coste, qué pensará tu antigua fe y qué vasallos te seguirán. **Ctrl+Intro convierte en el acto desde cualquier línea: el juego no pide confirmación.** Si no se puede, dice el motivo.
- **Personalizar un título** (vista de condado o de título): Intro sobre Nombre o Adjetivo empieza a escribir; Intro o Escape terminan. Ctrl+Intro termina y el juego pide confirmación.

## Cómo está hecho

| Ventana | Módulo | Protocolo | Prefijo |
|---|---|---|---|
| Inventario | `inventory_sheet.py` | `AACIN1` | `aac_in_` |
| Artefacto | `artifact_details_sheet.py` | `AACAD1` | `aac_ad_` |
| Linaje | `lineage_sheet.py` | `AACLI1` | `aac_li_` |
| Conversión | `faith_conversion_sheet.py` | `AACFC1` | `aac_fc_` |
| Personalizar título | `title_customization_sheet.py` | `AACTZ1` | `aac_tz_` |

- Son hojas de la capa `dialog`: se leen por encima de F1. En el registro, la ventana abierta va antes que la que la abre (detalle antes que inventario, conversión antes que fe, personalizar antes que título). La interacción, la guerra y la confirmación del juego van antes que todas.
- `artifact_parts.py` reúne los textos comunes al inventario y al detalle. El linaje comparte las filas de la ventana de sucesión.
- Un artefacto, un dueño o una fecha pueden faltar. Solo se leen en filas `lazy`, con su condición nativa.
- Las tres casillas de baratijas se llaman igual en el juego. Se numeran para distinguirlas.
- En Personalizar título, cada campo nativo solo es visible mientras se escribe en él. Así las flechas siguen siendo de la hoja.
- Las clases de estas ventanas están declaradas a partir de `ck3.exe`, sin haberlas visto en la sonda de ventanas.

## Límites

- No se puede: reparar o reforjar un artefacto (se leen el estado y el coste), cambiarle el nombre, consagrarlo, ver sus víctimas, elegir el criterio de orden ni colocarlo en la corte.
- Encargar un artefacto está en Decisiones (F9); el inventario lo recuerda.
- El escudo y el color del mapa de un título se quedan como están.

## Comprobado

Pasan todos los módulos de prueba afectados, con 32 pruebas nuevas, y `check_engine_api` sobre la generación instalada (0 ausentes, 0 de aridad, 0 sin uso nativo). No se pasaron la suite completa ni `tests/test-dev-install.ps1`, que incluye un caso nuevo de actualización desde 0.20.0.

**Corregido después de instalar**: `start.bat` rechazaba la instalación porque dos archivos estaban repetidos en la lista de `tools/dev-common.ps1`.

**Instalada.** Primer arranque correcto (sesión `6e57f9a0`): ningún error del mod en `error.log`. **Confirmado en partida** (sesiones `6e57f9a0` y `b917ea4a`): linaje, inventario propio y ajeno, detalle de un artefacto y lectura de Personalizar título. **Sin probar**: equipar y quitar, acciones sobre un artefacto, conversión, y escribir el nombre o el adjetivo.
