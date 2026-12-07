"""Frases de la hoja de Comercio (F5 desde CK3 1.21) y de las interacciones de mercado, con su traducción inglesa (0.10.2, docs/comercio-0.10.2.md).

Mismas reglas que `gui_phrases_english.py`, que fusiona este diccionario con los demás y rechaza claves repetidas.
Cubre `trade_sheet` (AACTR1, `window_trade.gui`) y `trade_interaction_sheet` (AACTK1, `interaction_trade_market.gui`). Los términos del juego salen de su localización
inglesa: Trade Route, Modifiers, Toll, Market, Needs, Monopoly, Merchant, Patron, Charter, Route Planner.
"""

PHRASES = {
    # --- Rutas y comisiones ---
    '. Suspendida': '. Suspended',
    '. Modificadores: ': '. Modifiers: ',
    '. Beneficio del último mes: ': '. Profit last month: ',
    '. Termina en ': '. Ends in ',
    'Mercader: ': 'Merchant: ',
    'Patrón: ': 'Patron: ',
    'Planificador de rutas, todavía sin lectura.': 'Route planner, not read yet.',

    # --- Mercados ---
    '. Peaje: ': '. Toll: ',
    '. Necesidades sin cubrir: ': '. Unmet needs: ',
    '. Sin necesidades sin cubrir': '. No unmet needs',
    'Capital del mercado: ': 'Market capital: ',
    ': faltan ': ': missing ',
    'Posesiones tuyas que lo necesitan: ': 'Your holdings that need it: ',
    '. Lo explota un monopolio': '. Exploited by a monopoly',
    'Ver el mercado': 'View the market',
    'Ventana del mercado, todavía sin lectura.': 'Market window, not read yet.',
    'Prioridad ': 'Priority ',
    '. Necesidades: ': '. Needs: ',

    # --- Clientes ---
    ', con carta': ', with charter',
    ', sin carta': ', without charter',
    '. Tributo: ': '. Tribute: ',

    # --- Interacciones de mercado (trade_interaction_sheet, interaction_trade_market.gui) ---
    '. Cubierto': '. Fulfilled',
    '. Necesidad cubierta': '. Need fulfilled',
    'Bien comercial: ': 'Trade Good: ',
    'Bienes sin leer': 'Goods not read',
    'Monopolio: lectura pendiente': 'Monopoly: not read yet',
    'Nivel de peaje: lectura pendiente': 'Toll level: not read yet',
}
