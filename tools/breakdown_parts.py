"""Desgloses de valores (ValueBreakdown) que se despliegan con Intro en su dato (0.5.2).

El tooltip de un valor del juego (control, desarrollo, costes de un edificio…) es la lista de
`ValueBreakdown.GetSubValues` con un segundo nivel. Una hoja lo ofrece con un dato que dice «Intro: desplegar el
desglose» y una lista que solo existe con el desglose desplegado (variable `<prefijo><clave>`).

0.26.1 (sesión 4cd28763, volcado ck3_20261231_101304): solo se lee el primer nivel. Cada llamada a `AccessControl` y
semejantes vacía el desglose y lo rehace; la lista exterior reutiliza su memoria, pero las interiores se liberan. Una
fila de segundo nivel guarda la dirección de un subvalor que ya no existe y leerla en un `on_finish` cierra CK3.
"""
from __future__ import annotations

from sheet_engine import Act, NestedRows
from shortcut_diagnostics import join

TEXT = join(['ValueBreakdown.GetName', "Select_CString(ValueBreakdown.ShouldShowValue, "
                                       "Concatenate(': ', ValueBreakdown.GetValue), '')"])


class Breakdowns:
    """Los desgloses de una hoja: una variable por dato, con el prefijo propio de la hoja."""

    def __init__(self, prefix: str, keys: tuple[str, ...]) -> None:
        self.flags = {key: f'{prefix}{key}' for key in keys}

    @property
    def variables(self) -> tuple[str, ...]:
        return tuple(self.flags.values())

    def open(self, key: str) -> str:
        return f"GetVariableSystem.Exists('{self.flags[key]}')"

    def hint(self, key: str) -> str:
        """Final del texto de un dato con desglose: la acción de Intro según su estado."""
        return f"Select_CString({self.open(key)}, '. Intro: plegar el desglose', '. Intro: desplegar el desglose')"

    def act(self, key: str) -> Act:
        return Act(f"GetVariableSystem.Toggle('{self.flags[key]}')", reread=False,
                   said=f"Select_CString({self.open(key)}, 'Desglose plegado', 'Desglose desplegado')")

    def rows(self, key: str, source: str, available: str = "'(bool)yes'", name: str | None = None) -> NestedRows:
        """Primer nivel de `source` (un ValueBreakdown), visible con el desglose desplegado.

        0.16.4: `name` distingue varias listas que se despliegan con el mismo dato (el valor base y el cambio mensual).
        """
        shown = self.open(key) if available == "'(bool)yes'" else f'And({available}, {self.open(key)})'
        return NestedRows(f'{name or key}_breakdown', f'{source}.GetSubValues', TEXT, None, available=shown, numbered=False)
