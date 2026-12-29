# Buscar título (V): 0.20.0

Pedido del jugador: empezar por la ventana principal sin leer que más piezas reutiliza.

## Uso

- **V** abre el buscador en «Buscar por nombre». **Intro** empieza a escribir; Intro o Escape terminan y se oye cuántos títulos hay.
- **Abajo**: el recuento y los títulos, cada uno con su titular. Inicio y Fin, a los extremos. Mayús+V, el tooltip del juego.
- **Intro** abre el título; Escape vuelve a la lista. **Ctrl+Intro** mueve la cámara a su condado y cierra el buscador: se oye «Cámara en …» y Alt+X parte de allí. Desde ducado, va a la capital de iure.
- **Escape o V** cierran.

## Cómo está hecho

`tools/find_title_sheet.py`, protocolo `AACFT1`, prefijo `aac_ft_`, una categoría. Intro es el callback nativo de la fila (`ToggleOnCoatOfArmsClick`). Ctrl+Intro usa la petición «locate» de la ubicación de F1, porque el clic secundario nativo mueve la cámara sin que se oiga nada.

**Campo de texto.** `FindTitleView` solo tiene `Close`, `GetTitles`, `OnDone` y `OnEdit`. No hay función para vaciar el campo ni para saber si tiene texto. En `ck3.exe` 1.21.2 se ve que:

- Al abrir, el juego busca el campo por su nombre, `input`, selecciona su texto y pide el teclado para él cuando esté visible (`0x141189250` y `0x141189440`). El mod lo oculta hasta que se pulsa Intro.
- La búsqueda se reparte en varios fotogramas (`0x1411894b0`). El recuento se dice entre 0,25 y 0,5 s después de terminar. Esa espera va en `aac_ft_wait`, aparte de `aac_ft_fin`: al ocultarse, el campo podría avisar otra vez del fin de la edición y borrarla.

El texto anterior no se borra al volver a buscar. La fila lo avisa y Retroceso lo borra. La compañera dice qué hay escrito (`TypedSearch`, ahora con una instancia por buscador). Al reabrir la ventana lo da por desconocido, porque la primera letra puede sustituir al texto seleccionado.

**Ir a la posesión** (vista del título) cierra también el buscador: abierto, taparía la hoja del condado.

## Límites

- Se leen los 50 primeros resultados; el recuento lo avisa.
- Con F1 o la vista de un título abiertos, V abre el buscador por debajo. Hay que cerrarlos antes.

## Comprobado

Los 33 módulos de prueba afectados, generación completa y `check_engine_api` (0 ausentes, 0 de aridad, 0 sin uso nativo). No se pasaron la suite completa ni `tests/test-dev-install.ps1`, que incluye un caso nuevo de actualización desde 0.19.2.

**Instalada**, sesión `e8f70f4d`: CK3 llegó a la campaña sin errores del mod en `error.log`.

**Confirmado en partida** (sesión `b917ea4a`): el campo recibe las letras a la primera, se oye el recuento, Escape desde el título vuelve a los resultados y Ctrl+Intro lleva al condado. Sin ver: qué lista da el juego sin texto.
