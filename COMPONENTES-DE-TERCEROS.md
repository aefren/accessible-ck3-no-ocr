# Componentes de terceros

El código propio de Accessible CK3 (No OCR) se distribuye bajo la GNU General Public License, versión 3 ([LICENSE](LICENSE)). El proyecto incluye o utiliza además los componentes siguientes, y cada uno conserva su propia licencia. Los textos completos de las licencias están en la carpeta [LICENSES](LICENSES). En el paquete de una release, `LICENSE` y la carpeta `LICENSES` están en la carpeta principal.

Versión en inglés: `THIRD-PARTY-NOTICES.md`.

## Prism

- Archivo: `mod/prism.dll` (versión 0.18.4, 64 bits, de la release oficial `prism-windows-x64.zip`), sin modificar.
- Autor: © Ethin Probst y los colaboradores de Prism.
- Licencia: Mozilla Public License, versión 2.0 ([LICENSES/prism/prism/mpl-2.0.txt](LICENSES/prism/prism/mpl-2.0.txt)). Prism incluye código de otros proyectos con sus propias licencias (simdutf, Moderncom, dr_wav, concurrentqueue, {fmt}, Highway, NVGT y las definiciones de interfaz del cliente del controlador de NVDA); sus textos y el aviso de Prism están en [LICENSES/prism](LICENSES/prism) (`NOTICE`).
- Código fuente: <https://github.com/ethindp/prism> (etiqueta `v0.18.4`).
- Uso: el programa acompañante carga la biblioteca para enviar el texto al lector de pantalla. Prism habla con NVDA, JAWS, ZDSR y otros lectores; sustituye a Tolk y al cliente del controlador de NVDA, que usaban las versiones anteriores.

La biblioteca se distribuye como un archivo separado y sin cambios: puedes sustituirla por otra versión compatible. En el paquete de una release está en `app/mod/`.

## Python (solo en el paquete de una release)

El paquete de una release incluye un intérprete de Python en `app/python/` para que el jugador no tenga que instalarlo. Lo usan el programa acompañante y la comprobación de la versión del juego. Es una copia sin modificar de la versión oficial de Python para Windows, sin bibliotecas añadidas; la versión exacta figura en `app/aac-release.json`. El repositorio de código no lo incluye.

- **Python** (CPython): © 2001 y años posteriores, Python Software Foundation. Licencia: PSF License Agreement, en `app/python/LICENSE.txt`, que incluye las condiciones de redistribución del código de Microsoft Visual C++ que lleva la versión para Windows. Código fuente: <https://www.python.org/downloads/source/>.

El generador del mod, que solo se usa al instalar desde el código fuente, necesita además numpy y Pillow. No se incluyen: se instalan aparte.

## Crusader Kings III

Crusader Kings III es © Paradox Interactive AB. Este proyecto no está afiliado a Paradox Interactive ni cuenta con su respaldo.

El repositorio de código **no incluye archivos del juego**: desde el código fuente, el mod se genera a partir de la copia de CK3 de cada jugador.

El paquete de una release incluye en `app/payload/` el mod ya generado para la versión de CK3 que indica `app/aac-release.json`: copias adaptadas de archivos de interfaz (`.gui`) del juego y textos derivados de su localización, cuyos originales son © Paradox Interactive AB. Se distribuye gratis, no incluye el ejecutable ni texturas, modelos o sonidos del juego, y solo sirve con una copia de Crusader Kings III: el instalador comprueba la versión y los archivos del juego antes de copiarlo. Esos archivos no están bajo la licencia GPL del proyecto.
