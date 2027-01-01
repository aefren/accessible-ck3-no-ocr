# Edificios adicionales y casillas libres de cada distrito: 0.26.2

Pedido del jugador (31 de diciembre de 2026), con una captura del condado de Dubhlinn: «lo que se lee debe ser fiel a lo que se ve». Al comparar la captura con lo que lee la vista de condado faltaba una cosa: los cuadritos que cada distrito lleva debajo.

## Qué son

`widget_small_building_slots` (`window_county_view.gui`) dibuja un cuadrito por cada edificio del distrito sin contar el principal (`GUIDistrictItem.GetNumberOfBuildings` − 1) y otro, de distinto color, por cada casilla libre (`GUIDistrictItem.GetNumberOfFreeBuildingSlots`).

## Qué se oye

En la categoría «Districts», tras el nombre: «Resource District: Sheep Rearing District, 1 free slot, a building can be built or upgraded once affordable. Enter: open». Con las dos cosas, «1 additional building, 1 free slot». Lo que vale cero no se dice, porque la pantalla no dibuja nada.

- **Distrito de la posesión** (castillo, ciudad, templo): mientras construye un edificio, la ventana cambia los cuadritos por la barra de la obra; el mod tampoco los dice.
- **Los demás distritos**: los conservan durante la obra, y el mod también.
- **En cola, en construcción o en ruinas**: se dicen si el juego considera que ya hay distrito (`HasDistrict`), que es la condición con que los dibuja.

## Cómo se lee sin riesgo

El juego solo pide los dos contadores donde hay un distrito: con `HasDistrict` en las casillas normales y especiales, y con el distrito de la posesión sin obras. `Select_CString` no cortocircuita, así que una condición dentro del texto no protege. El estado «construido» (ni vacía, ni en cola, ni en construcción, ni en ruinas) ya implica un distrito. Para los demás, dos medidas:

- Los estados en cola, en construcción y en ruinas se parten en dos, con distrito y sin él, y solo el primero lee los contadores (`county_sheet.district_states`).
- La lista de distritos normales pasa a `lazy=True`. Sin él, el productor de cada estado corre una vez al crearse la casilla, también el de «construido» en una casilla vacía. Las casillas fijas ya lo tenían.

La ventana generada crece de 4,1 a 4,6 MB por los estados nuevos. En esta hoja, lo que queda fuera de los contenedores `lazy` crece un 1,5 % en `visible` (de 115.023 a 116.708 caracteres) y un 13 % en `enabled` (de 55.212 a 62.561, con seis botones más). No se ha medido el coste en el juego. En la sesión `79f0457d`, la primera apertura de la vista dejó sin respuesta dos Av Pág y una Flecha abajo tardó 1,3 s, mientras CK3 cargaba modelos del mapa; en las aperturas siguientes no se repitió. Causa desconocida.

## El fondo de color

La captura tenía un distrito con el fondo rojo. Es el color de los distritos urbanos (`Color_Urban_Red`); el verde es el de los rurales (`Color_Rural_Green`). La lista no lo dice; el tipo del distrito se lee con Mayús+V y, tras Intro, junto al nombre.

## Comprobación

- Pasan los módulos afectados, con tres pruebas nuevas: los textos con cero, uno y varios; el distrito de la posesión en obras; y que los contadores solo se lean donde hay distrito.
- Contraste posible sin mirar la pantalla: al entrar en un distrito, «Building slots used: 3 of 3» es la cuenta que la ventana pone junto a sus casillas, sin el edificio principal. En la sesión `09bd106b`, «Villages District» decía 3 de 3 y su lista tenía tres casillas además del principal.
- `check_engine_api` da 0/0/0. Frente a la 0.26.1 instalada solo cambian `window_county_view.gui` y las cuatro frases nuevas de cada idioma.
- **Confirmado en el registro**, sesión `79f0457d` (2 de enero de 2027): en la lista y dentro del distrito cuadran «1 additional building» y «1 of 1» (Grain Growing, Sheep Rearing), «2 additional buildings» y «2 of 2» (Villages, en Ossory), y «1 free slot» y «0 of 1» (castillo de Leinster).
- **No cuadra** el castillo de Dubhlinn: «2 free slots» en la lista; dentro, «0 of 1» y una sola casilla vacía. El mod lee el 2 con la función que dibuja los cuadritos (`GetNumberOfFreeBuildingSlots`); el «de 1» sale de `EstimateTotalNumAvailableBuildSlots`. No se sabe cuál acierta.
- **Sin probar**: el distrito de la posesión con una obra en marcha.
