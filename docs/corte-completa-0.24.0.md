# Ventana de la Corte completa: 0.24.0

Pedido del jugador, con una captura de la pestaña «Your Courtiers» (F6, Ctrl+2): «El mod debe anunciar todo lo que se ve». Quería reclutar al primer invitado, Áed mag Art Ruairc, y la hoja no decía que se podía ni sobre qué título era su derecho.

## Qué faltaba y qué se oye ahora

- **Botón de reclutar**: la primera línea de un invitado termina en «Ctrl+Enter: Recruit to Court», con «not available» si no se puede. **Ctrl+Intro** abre la interacción desde cualquiera de sus tres líneas. Mayús+V en la primera línea añade el tooltip del juego, con el coste o lo que falta. Sobre alguien que no es invitado, Ctrl+Intro dice «Only guests can be recruited».
- **Título reclamado**: la tercera línea dice «Claims: 1. Pressed Claim. Earldom of Breifne». Antes solo decía el número, y el título solo se oía con Mayús+V. También cambia en Cortesanos de F1 y en el buscador, que usan la misma lectura.
- **Plebeyo**: quien no tiene casa dice «Lowborn» en la tercera línea. La tarjeta dibuja un escudo propio.
- **Números de las pestañas**: «Court Positions 0» y «Prisoners 0».
- **Rótulo y recuento**: después de los botones de invitar, «Your Guests and Courtiers: 16». Con filtros, «3 of 16» y el aviso de que hay filtros cambiados.
- **Ordenar por**: en Av Pág, «Sorted by: Hostage» y «Order ascending» o «descending». Antes solo se podía invertir el orden, sin saber cuál era.

Lo demás de la pestaña ya se leía: botones de invitar, nombre, relación, opinión, cinco habilidades, casa, rasgos, rito, cultura y aviso de quien quiere irse. La barra superior de la captura (oro, prestigio, piedad, soldados, dominio y fecha) está en Alt+Z.

## Cómo está hecho

- `courtier_item.py`: `RECRUIT_ACT` va en `ctrl` y `child_ctrl` solo con `guest=True`. F1 quita el botón (`blockoverride "action_buttons" {}`) y la fila del buscador no lo tiene.
- `CharacterListItem.ListTitleItems` da el tipo del derecho y el título. Ya se usaba en Mayús+V: sesión `f50558f5`.
- `character_list_controls.sort_dropdown` sale del buscador y sirve a las dos ventanas. La Corte usa su copia, `aac_court_sort`, con el nombre `court_sort_options` que ya tenía el desplegable.
- El rótulo se arma con sus tres casos. `GetGuestsOrNot` vuelve a pedir `CourtWindow` dentro de la localización, sin ese contexto.

## Límites

- El criterio de «Sorted by» solo se cambia con el ratón: no hay función que lo elija. Con el teclado se ordena por habilidad.
- El espejo del criterio existe en el buscador desde 0.18.0, pero en los registros revisados nadie lo ha oído. Si el juego no lo llena, la fila no aparece.
