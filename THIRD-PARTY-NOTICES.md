# Third-party components

The project's own code is distributed under the GNU General Public License, version 3 ([LICENSE](LICENSE)). The project also includes or uses the following components, and each keeps its own license. The full license texts are in the [LICENSES](LICENSES) folder. In a release package, `LICENSE` and the `LICENSES` folder are in the main folder.

Spanish version: `COMPONENTES-DE-TERCEROS.md`.

## Prism

- File: `mod/prism.dll` (version 0.18.4, 64-bit, from the official `prism-windows-x64.zip` release), unmodified.
- Author: © Ethin Probst and the Prism contributors.
- License: Mozilla Public License, version 2.0 ([LICENSES/prism/prism/mpl-2.0.txt](LICENSES/prism/prism/mpl-2.0.txt)). Prism includes code from other projects under their own licenses (simdutf, Moderncom, dr_wav, concurrentqueue, {fmt}, Highway, NVGT, and the NVDA Controller Client interface definitions); their texts and Prism's notice are in [LICENSES/prism](LICENSES/prism) (`NOTICE`).
- Source code: <https://github.com/ethindp/prism> (tag `v0.18.4`).
- Use: the companion program loads the library to send text to the screen reader. Prism talks to NVDA, JAWS, ZDSR and other screen readers; it replaces Tolk and the NVDA Controller Client, which earlier versions used.

The library is distributed as a separate, unmodified file: you can replace it with another compatible version. In a release package it is in `app/mod/`.

## Python (release package only)

A release package includes a Python interpreter in `app/python/` so that players do not need to install it. The companion program and the game version check use it. It is an unmodified copy of the official Python for Windows, with no added libraries; the exact version is listed in `app/aac-release.json`. The source code repository does not include it.

- **Python** (CPython): © 2001 and later years, Python Software Foundation. License: PSF License Agreement, in `app/python/LICENSE.txt`, which includes the redistribution terms for the Microsoft Visual C++ code shipped with the Windows version. Source code: <https://www.python.org/downloads/source/>.

The mod generator, used only when installing from source code, also needs numpy and Pillow. They are not included: install them separately.

## Crusader Kings III

Crusader Kings III is © Paradox Interactive AB. This project is not affiliated with or endorsed by Paradox Interactive.

The source code repository **does not include game files**: when installing from source code, the mod is generated from each player's own copy of CK3.

A release package includes in `app/payload/` the mod already generated for the CK3 version stated in `app/aac-release.json`: adapted copies of the game's interface files (`.gui`) and texts derived from its localization, whose originals are © Paradox Interactive AB. It is distributed free of charge, does not include the game executable or any game textures, models or sounds, and only works with a copy of Crusader Kings III: the installer checks the game version and files before copying it. These files are not under the project's GPL license.
