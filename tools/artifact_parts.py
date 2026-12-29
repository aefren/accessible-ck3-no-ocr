"""Textos de un artefacto compartidos por el inventario y su detalle (0.21.0), con Artifact en contexto.

Son los del tooltip del juego (artifact_tooltip, shared/cooltip.gui). Los objetos que pueden faltar (dueño, creador, título
asociado, lugar sagrado) no se leen aquí: cada hoja los pone en filas que solo existen con ellos.
"""
from __future__ import annotations

from gui_expr import num, whole
from interaction_parts import optional
from shortcut_diagnostics import join

A = 'Artifact'
NAME = f'{A}.GetNameNoTooltip'
# ARTIFACT_YEARS_UNTIL_DECAY, con la condición de la barra de durabilidad.
DECAYS = f"And({A}.ShouldDecay, GreaterThanOrEqualTo_int32({A}.GetYearsUntilDecay, '(int32)0'))"
DURABILITY = join(["'Durabilidad: '", whole(f'{A}.GetDurability'), "' de '", whole(f'{A}.GetMaxDurability'),
                   optional(DECAYS, join(["', se rompe en '", num(f'{A}.GetYearsUntilDecay'), "' años'"])),
                   optional(f'Not({A}.ShouldDecay)', "', no se deteriora'")])
# ARTIFACT_EFFECT y ARTIFACT_FALLBACK_EFFECT.
EFFECTS = join([optional(f'{A}.HasCanBenefit', "'Si cumples los requisitos: '"), f'{A}.GetModifierEffects'])
FALLBACK = join(["'Si no cumples los requisitos: '", f'{A}.GetFallbackEffects'])
REQUIREMENTS = join(["'Requisitos: '", f'{A}.GetCanBenefitPlayerDesc'])
CANNOT_EQUIP = f'{A}.GetCanPlayerEquipDesc'
DETAIL = join([
    EFFECTS, optional(f'{A}.HasCanBenefit', join(["'. '", REQUIREMENTS])),
    optional(f'Not({A}.CanBenefitPlayer)', join(["'. '", FALLBACK])),
    optional(f'Not({A}.CanPlayerEquip)', join(["'. '", CANNOT_EQUIP])), "'. '", DURABILITY])
WORN = optional(f'{A}.IsDurabilityLow', "', durabilidad baja'")
OWNER = f'{A}.GetOwner'
