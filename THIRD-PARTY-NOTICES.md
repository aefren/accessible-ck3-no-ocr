# Third-party components

The project's own code is distributed under the GNU General Public License, version 3 ([LICENSE](LICENSE)). The project also includes or uses the following components, and each keeps its own license. The full license texts are in the [LICENSES](LICENSES) folder. In a release package, `LICENSE` and the `LICENSES` folder are in the main folder.

Spanish version: `COMPONENTES-DE-TERCEROS.md`.

## Prism 0.18.4

The companion uses the unmodified 64-bit library for speech and braille through the screen reader. The package includes the file in `app/mod/prism.dll`.

- [Prism 0.18.4](https://github.com/ethindp/prism/releases/tag/v0.18.4) · [MPL 2.0](LICENSES/prism/prism/mpl-2.0.txt)
- [Source code](https://github.com/ethindp/prism/tree/v0.18.4)
- [NOTICE](LICENSES/prism/NOTICE) · [Third-party licenses](LICENSES/prism/)

## Python (release package only)

A release package includes a Python interpreter in `app/python/` so that players do not need to install it. The companion program and the game version check use it. It is an unmodified copy of the official Python for Windows, with no added libraries; the exact version is listed in `app/aac-release.json`. The source code repository does not include it.

- **Python** (CPython): © 2001 and later years, Python Software Foundation. License: PSF License Agreement, in `app/python/LICENSE.txt`, which includes the redistribution terms for the Microsoft Visual C++ code shipped with the Windows version. Source code: <https://www.python.org/downloads/source/>.

The mod generator, used only when installing from source code, also needs numpy and Pillow. They are not included: install them separately.

## Crusader Kings III

Crusader Kings III is © Paradox Interactive AB. This project is not affiliated with or endorsed by Paradox Interactive.

The source code repository **does not include game files**: when installing from source code, the mod is generated from each player's own copy of CK3.

A release package includes in `app/payload/` the mod already generated for the CK3 version stated in `app/aac-release.json`: adapted copies of the game's interface files (`.gui`) and texts derived from its localization, whose originals are © Paradox Interactive AB. It is distributed free of charge, does not include the game executable or any game textures, models or sounds, and only works with a copy of Crusader Kings III: the installer checks the game version and files before copying it. These files are not under the project's GPL license.
