"""map_icon_layer.gui con todas las adaptaciones de las hojas (0.10.3).

Dos hojas leen iconos del mapa: el planificador de actividades (lugares, activity_planner_sheet) y el de rutas
comerciales (mercados, trade_planner_sheet). Cada hoja escribe sus ventanas en orden (build_mod) y la última sobrescribiría
a la otra: las dos escriben este mismo texto, con las dos adaptaciones. La sonda de acantonamiento lo copia después sin
cambios (station_probe.adapt_icons).
"""
from __future__ import annotations

from pathlib import Path

RELATIVE = 'gui/map_icon_layer.gui'
SOURCE = 'game/' + RELATIVE


def adapt_text(source: str) -> str:
    import activity_planner_sheet
    import trade_planner_sheet
    return trade_planner_sheet.adapt_icons(activity_planner_sheet.adapt_icons(source))


def adapt(game: Path) -> str:
    return adapt_text((game / SOURCE).read_text(encoding='utf-8-sig'))
