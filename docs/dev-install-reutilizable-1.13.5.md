# 1.13.5 experimental. `dev_install.bat` reutiliza la generación, como `install.bat`

17 de diciembre de 2026. CK3 1.21.2. Sobre el árbol de trabajo de 1.13.5 (`build_mod.VERSION = '1.13.5-experimental'`); la versión del mod no cambia.

## Pedido

El jugador preguntó si el instalador se había acelerado en las últimas releases y si eso afectaba al de la carpeta del proyecto. Después pidió: «Actualiza la dev{install para que se comporte similar a la de install.bat.»

## Diagnóstico

- `install.bat` (release, 0.9.1) comprueba el juego con `launch_manifest.py --release` y copia el mod que trae ya generado en `app/payload`: unos 20 s.
- `dev_install.bat` usaba la misma copia (`Install-DevPayload`), pero generaba antes el mod entero, en una carpeta nueva de `out/dev-builds` que borraba al terminar (0.11.1). Medido hoy: 129 s en total.
- El generador solo lee `tools/` y la instalación de CK3 (además de `out/cache`). Medido: el mismo hook de auditoría registra los archivos del repositorio fuera de `tools/`, `out/` y `.git` que abre la generación, y en la del 17 de diciembre a las 12:36 no hubo ninguno. La compañera y `mod/` se copian desde el repositorio al instalar (`aac-runtime/…`), no desde la generación.

## Implementado

- **`tools/dev_payload.py`** guarda la última generación de cada variante en `out/dev-payload/<variante>` (`normal`, `window-probe`, `character-probe`…), con su huella en `aac-dev-payload.json`:
  - contenido de `tools/` salvo `__pycache__`, `release`, `memoria-pico` y los `.ps1`, `.cs`, `.bat` y `.md`, que el generador no lee;
  - opciones (las cuatro sondas), `sys.version`, carpeta y `rawVersion` de CK3;
  - el contenido de cualquier archivo del repositorio fuera de `tools/`, `out/` y `.git` que abra el generador (hoy, ninguno; si alguno empieza a leerse, entra solo en la huella);
  - tamaño y fecha de cada archivo del juego que abrió el generador, y el listado de cada carpeta que recorrió, registrados con un hook de auditoría de Python (`open`, `os.scandir`, `os.listdir`). En esta generación, 1898 archivos (1396 de `game/localization`, 444 de `game/gui`, `binaries/ck3.exe`, `game/dlc_metadata`…) y 1050 carpetas. Así, un DLC nuevo o un parche que no cambie la versión también obligan a generar otra vez.
- Si la huella coincide, la generación pasa además `launch_manifest.inspect_manifest` (versión y archivos contratados), como en `install.bat`; si algo falla, se genera otra vez en lugar de detenerse. Cada mensaje dice qué camino se tomó: «Reusing the mod generated on … at …: nothing changed since then.» o el motivo y «Generating the mod from your copy of CK3…».
- La generación se guarda con una sesión canónica (`0aac0000-0000-4000-8000-000000000001`) y cada instalación recibe una copia en `out/dev-builds/<uuid>` con una sesión nueva, por sustitución textual del UUID, como `tests/generation_cache.py`. Así cada instalación sigue teniendo su sesión en `reader.jsonl`. El `finally` de `dev-install.ps1` borra solo esa copia. La generación nueva se hace en `<variante>.tmp-<pid>`, la huella se escribe al final y luego sustituye a la anterior, de modo que una generación interrumpida nunca parece válida. Se conserva una sola generación por variante (unos 150 MB).
- **`dev-install.ps1`**: `-Rebuild` genera aunque nada haya cambiado; `-PrepareOnly` solo deja la generación lista, sin mirar si CK3 está abierto ni tocar el perfil. **`dev_prepare.bat`** lo llama. Con CK3 abierto, `dev_install.bat` lo sugiere en su error. La rama de la release no cambia; en ella `-Rebuild` y `-PrepareOnly` se rechazan.

## Comprobado técnicamente

En un perfil desechable del scratchpad, con CK3 cerrado:

- Primera instalación, sin generación previa: genera e instala en **129 s**.
- Segunda, sin cambios: «Reusing the mod generated on 2026-12-17 at 12:25», instala en **33 s**, con otra sesión (`3933719d…` frente a `bb9132d3…`). La comprobación de la huella y del contrato tarda alrededor de 1 s; el resto es la copia de `Install-DevPayload`, la misma de `install.bat`.
- `dev_prepare.bat` con la generación al día: 1 s, código 0, «The mod is ready…».
- La sesión canónica aparece 4724 veces en la generación guardada, siempre como UUID completo, y ninguna en el mod instalado.
- `-PrepareOnly` tras subir `SCHEMA` a 2: «The previous generation is from an older installer.», genera y deja la generación lista en 131 s, código 0. CK3 ya estaba cerrado (`debug.log`: «Quit event from os» a las 12:30:14), así que **generar con CK3 abierto no está probado**.
- Una instalación lanzada justo después dijo «The mod code changed since the last generation.»: otra sesión estaba modificando el árbol de trabajo durante la generación. La huella de `tools/` se calcula antes de generar, así que un cambio durante la generación provoca otra generación en vez de una reutilización obsoleta.
- `tests/test_dev_payload.py` (12 pruebas, sin generar): reutilización sin cambios; huella dañada; cambio de código, de opciones, de un archivo del juego, de una carpeta del juego, de un archivo del repositorio leído fuera de `tools/` y de versión; manifiesto que no pasa la comprobación; los `.ps1` no cuentan y los `.py` sí; copia con sesión propia y sin la huella; nombres de variante.

Sin ejecutar: la suite completa y `tests/test-dev-install.ps1` (llama a `build_mod.py` directamente y no pasa por este ayudante).

## Límites

- Tras un cambio en `tools/` se genera igual que antes (unos 80-130 s). La ganancia está en reinstalar sin cambios, en los cambios solo de la compañera y en preparar con `dev_prepare.bat` mientras CK3 está abierto, para que `dev_install.bat` después solo compruebe y copie.
- Un archivo del juego que el generador solo comprueba con `is_file()` sin abrirlo no entra en la huella; sí entra el listado de su carpeta si la recorrió, y los archivos contratados los vuelve a comprobar `launch_manifest`.
