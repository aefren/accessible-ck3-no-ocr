"""Índices transitorios de navegación sobre identidades vivas verificadas."""
from __future__ import annotations

from rules_fast_inventory import inventory
from setup_identities import IdentityFamily
from shortcut_diagnostics import get, set_value

MODEL = 'JominiGameRules.GetVisibleSettings'
CATEGORY = 'GetString_CVector2i(JominiGameRules.GetSelectedCategoryIndex)'
INDEX = 'IntToString(PdxGuiWidget.GetIndexInDataModel)'
SLOT = f"Concatenate('aac_rules_slot_', {INDEX})"
KEY = f'GetVariableSystem.Get({SLOT})'
SETTING = 'GuiGameRule.GetSetting.GetKey'
# Condición nativa de las flechas, Aplicar, Restablecer y los preajustes: con la partida empezada las reglas son de solo lectura.
EDITABLE = 'And(IsHost, Not(HasGameStartedForTheFirstTime))'


def variable(prefix: str, key: str = KEY) -> str:
    return f"Concatenate('aac_rules_{prefix}_', {key})"


def value(prefix: str, key: str = KEY) -> str:
    return f'GetVariableSystem.Get({variable(prefix, key)})'


def known_setting() -> str:
    return f"GetVariableSystem.HasValue(Concatenate('aac_rules_setting_', Concatenate({KEY}, Concatenate('_', {SETTING}))), 'yes')"


def known_key() -> str:
    return f"GetVariableSystem.HasValue(Concatenate('aac_rules_key_', {KEY}), 'yes')"


def named_rule() -> str:
    return f"JominiGameRules.AccessNamedGameRule(Select_CString({known_key()}, {KEY}, 'difficulty')).GetRule.Self"


def assign(name: str, expression: str, event: str = 'on_finish') -> str:
    return f'{event} = "[GetVariableSystem.Set({name}, {expression})]"'


def ready() -> str:
    return (f"And(And(GetVariableSystem.HasValue('aac_rules_ready', 'yes'), EqualTo_string({get('aac_rules_map_generation')}, {get('aac_generation')})), "
            f"And(EqualTo_string({get('aac_identity_generation')}, {get('aac_generation')}), "
            f"And(EqualTo_string({CATEGORY}, {get('aac_identity_context')}), "
            f"EqualTo_string(IntToString(GetDataModelSize({MODEL})), {get('aac_identity_count')}))))")


def initialization(family: IdentityFamily) -> str:
    """Se ejecuta al entrar en Nueva partida, nunca al reabrir Reglas."""
    names = ['aac_rules_saved', 'aac_rules_ready', 'aac_rules_apply_generation',
             'aac_rules_adjusting', 'aac_rules_request', 'aac_rules_before', 'aac_rules_valid', 'aac_rules_nav',
             'aac_rules_map_generation', 'aac_rules_invalid_reason', 'aac_rules_invalid_row', 'aac_rules_timed_out']
    names += [f'aac_rules_{kind}_{key}' for key, _ in family.candidates
              for kind in ('edit', 'expected', 'before', 'request')]
    return '\n'.join(set_value(name, "''", 'on_start') for name in names)


def tables(contracts: dict[str, dict]) -> str:
    """Claves y ajustes admitidos. Los rellena la propia ventana al preparar su lista: hasta 0.25.1 los rellenaba Nueva partida, y
    con «Continuar» la primera regla era desconocida y anulaba las 86 (sesión 3c576bff)."""
    names = []
    for identity, spec in contracts.items():
        key = identity.removeprefix('aac_rule_')
        names += [f'aac_rules_key_{key}', *(f'aac_rules_setting_{key}_{setting}' for setting in spec['settings'])]
    return '\n'.join(set_value(name, "'yes'") for name in names)
