# Capital de otros gobernantes: 0.19.2

En la sesión `9e8092ff` (30/12/2026), la vista de condado dijo «capital of your realm» en Oriel, Breifne, Ossory y Athlone. La capital del jugador era Dubhlinn.

**Causa**: `Province.IsRealmCapital` es cierto en la capital de cualquier gobernante. El juego muestra un icono con el texto «Realm Capital», sin decir de quién. El «tu» lo añadía el mod.

**Cambio** (`county_sheet.py`, `REALM_CAPITAL_NAME`): si el titular de la baronía es el jugador, «capital de tu reino». Si no, «capital del señorío» («realm capital»), el nombre del juego. El detalle de Mayús+V no cambia.

**Comprobado técnicamente**: `test_only_the_players_realm_capital_is_yours`, en `test_county_sheet`. **Confirmado en partida** (sesión `b917ea4a`): Gabhrán, en Ossory, dice «realm capital».
