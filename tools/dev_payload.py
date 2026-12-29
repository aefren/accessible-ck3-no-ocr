"""Generación reutilizable para dev_install.bat (1.13.5).

install.bat copia un mod ya generado; dev_install.bat lo generaba siempre (unos 80 s). Este
ayudante guarda la última generación de cada variante en out/dev-payload/<variante> con su huella:
contenido de tools/ (salvo lo que el generador no lee), opciones, Python, carpeta y versión de CK3, y
tamaño y fecha de cada archivo y carpeta del juego que leyó el generador (registrados con un hook de
auditoría). Si nada cambió, comprueba la generación con launch_manifest.py, como install.bat, y la
copia con una sesión nueva; si algo cambió, genera otra vez y sustituye la anterior.

La generación se guarda con una sesión canónica y cada instalación recibe una copia con su propia
sesión, por sustitución textual del UUID (tests/generation_cache.py, mismo método).
"""
from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import time
import uuid

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
CACHE = ROOT / 'out/dev-payload'
KEY_FILE = 'aac-dev-payload.json'
# Subir al cambiar el cálculo de la huella: invalida las generaciones guardadas.
SCHEMA = 2
CANONICAL = str(uuid.UUID(int=0x0AAC0000_0000_4000_8000_000000000001))
# El generador solo lee Python y datos de tools/; los lanzadores, la release y las notas no cuentan.
SKIPPED_DIRS = {'__pycache__', 'release', 'memoria-pico'}
SKIPPED_SUFFIXES = {'.ps1', '.cs', '.bat', '.md', '.pyc'}
PROBES = ('character_probe', 'collection_probe', 'transport_trace', 'window_probe', 'view_probe')


def tools_hash() -> str:
    digest = hashlib.sha256()
    for path in sorted(TOOLS.rglob('*')):
        relative = path.relative_to(TOOLS)
        if not path.is_file() or SKIPPED_DIRS.intersection(relative.parts[:-1]) or path.suffix.lower() in SKIPPED_SUFFIXES:
            continue
        digest.update(relative.as_posix().encode() + b'\0' + path.read_bytes() + b'\0')
    return digest.hexdigest()


def variant(options: dict[str, bool]) -> str:
    return '-'.join(name.replace('_', '-') for name in PROBES if options[name]) or 'normal'


def game_version(game: Path) -> str:
    return json.loads((game / 'launcher/launcher-settings.json').read_text(encoding='utf-8-sig')).get('rawVersion', '')


def base_key(game: Path, options: dict[str, bool]) -> dict[str, object]:
    return {'schema': SCHEMA, 'tools': tools_hash(), 'python': sys.version, 'options': options,
            'game_root': os.path.normcase(str(game.resolve())), 'game_version': game_version(game)}


def _file_stamp(path: Path) -> list[int] | None:
    try:
        info = path.stat()
    except OSError:
        return None
    return [info.st_size, info.st_mtime_ns]


def _dir_stamp(path: Path) -> str | None:
    try:
        names = sorted(os.listdir(path))
    except OSError:
        return None
    return hashlib.sha256('\0'.join(names).encode()).hexdigest()


def _normal(value) -> str | None:
    if isinstance(value, int) or value is None:
        return None
    try:
        return os.path.normcase(os.path.abspath(os.fsdecode(value)))
    except (TypeError, ValueError):
        return None


class GameReads:
    """Archivos y carpetas del juego que abre o recorre el generador (hook de auditoría de Python), y
    archivos del repositorio fuera de tools/ y out/ que abre: deberían ser ninguno, pero si los hay entran
    en la huella por contenido."""

    def __init__(self, game: Path):
        self.root = os.path.normcase(str(game.resolve())) + os.sep
        self.repo = os.path.normcase(str(ROOT)) + os.sep
        self.skipped = tuple(os.path.normcase(str(ROOT / name)) + os.sep for name in ('tools', 'out', '.git'))
        self.files: set[str] = set()
        self.dirs: set[str] = set()
        self.repo_files: set[str] = set()
        self.active = False
        sys.addaudithook(self._hook)

    def _hook(self, event: str, args: tuple) -> None:
        if not self.active or not args or event not in ('open', 'os.scandir', 'os.listdir'):
            return
        path = _normal(args[0])
        if path is None:
            return
        if path.startswith(self.root):
            (self.files if event == 'open' else self.dirs).add(path[len(self.root):])
        elif event == 'open' and path.startswith(self.repo) and not path.startswith(self.skipped):
            self.repo_files.add(path[len(self.repo):])


def repo_stamps(names) -> dict[str, str | None]:
    result = {}
    for name in sorted(names):
        try:
            result[name] = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
        except OSError:
            result[name] = None
    return result


def stamps(game: Path, files, dirs) -> tuple[dict, dict]:
    return ({name: _file_stamp(game / name) for name in sorted(files)},
            {name: _dir_stamp(game / name) for name in sorted(dirs)})


def cached_reason(folder: Path, key: dict, game: Path, mode: str) -> str | None:
    """None si la generación guardada vale; si no, por qué hay que generar otra vez (en inglés)."""
    try:
        saved = json.loads((folder / KEY_FILE).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return 'There is no previous generation.'
    if saved.get('schema') != SCHEMA:
        return 'The previous generation is from an older installer.'
    if saved.get('tools') != key['tools']:
        return 'The mod code changed since the last generation.'
    if saved.get('game_root') != key['game_root'] or saved.get('game_version') != key['game_version']:
        return 'Your copy of CK3 changed since the last generation.'
    if saved.get('python') != key['python'] or saved.get('options') != key['options']:
        return 'The generation options changed.'
    files, dirs = stamps(game, saved.get('game_files', {}), saved.get('game_dirs', {}))
    if files != saved.get('game_files') or dirs != saved.get('game_dirs'):
        return 'Your copy of CK3 changed since the last generation.'
    if repo_stamps(saved.get('repo_files', {})) != saved.get('repo_files'):
        return 'The mod code changed since the last generation.'
    sys.path.insert(0, str(TOOLS))
    from launch_manifest import inspect_manifest
    try:
        inspect_manifest(folder / 'aac-manifest.json', game, mode)
    except (OSError, ValueError, KeyError) as error:
        return f'The previous generation does not match your game ({error}).'
    return None


def _remove(path: Path) -> None:
    if path.exists():
        shutil.rmtree(path)


def regenerate(folder: Path, key: dict, game: Path, options: dict[str, bool]) -> None:
    sys.path.insert(0, str(TOOLS))
    reads = GameReads(game)
    import build_mod
    temporary = folder.with_name(f'{folder.name}.tmp-{os.getpid()}')
    _remove(temporary)
    temporary.mkdir(parents=True)
    try:
        reads.active = True
        build_mod.generate(game, temporary, CANONICAL, False, **options)
        reads.active = False
        files, dirs = stamps(game, reads.files, reads.dirs)
        saved = dict(key, game_files=files, game_dirs=dirs, repo_files=repo_stamps(reads.repo_files),
                     generated=datetime.now().astimezone().isoformat(timespec='seconds'))
        # La huella se escribe al final: una generación interrumpida no parece válida.
        (temporary / KEY_FILE).write_text(json.dumps(saved, ensure_ascii=False, indent=1), encoding='utf-8')
        old = folder.with_name(f'{folder.name}.old-{os.getpid()}')
        if folder.exists():
            folder.rename(old)
        temporary.rename(folder)
        shutil.rmtree(old, ignore_errors=True)
    except BaseException:
        reads.active = False
        shutil.rmtree(temporary, ignore_errors=True)
        raise


def copy_with_session(source: Path, target: Path, session: str) -> None:
    old, new = CANONICAL.encode(), session.encode()
    if target.exists() and any(target.iterdir()):
        raise ValueError(f'The destination is not empty: {target}')
    for path in source.rglob('*'):
        if path.is_file() and path.name != KEY_FILE:
            destination = target / path.relative_to(source)
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(path.read_bytes().replace(old, new))


def prepare(game: Path, output: Path | None, options: dict[str, bool], rebuild: bool) -> dict[str, object]:
    game = Path(game)
    started = time.monotonic()
    folder = CACHE / variant(options)
    # Restos de una generación interrumpida o de una sustitución que no pudo borrar la anterior.
    if CACHE.exists():
        for stale in CACHE.glob(f'{folder.name}.*-*'):
            shutil.rmtree(stale, ignore_errors=True)
    key = base_key(game, options)
    mode = 'character' if options['character_probe'] else 'collection' if options['collection_probe'] else 'normal'
    reason = 'A new generation was requested.' if rebuild else cached_reason(folder, key, game, mode)
    if reason is None:
        generated = json.loads((folder / KEY_FILE).read_text(encoding='utf-8'))['generated']
        print(f'Reusing the mod generated on {generated[:16].replace("T", " at ")}: nothing changed since then.', flush=True)
        reused = True
    else:
        print(reason, flush=True)
        print('Generating the mod from your copy of CK3. It takes about two minutes; do not close this window.', flush=True)
        regenerate(folder, key, game, options)
        reused = False
    session = str(uuid.uuid4())
    if output is not None:
        copy_with_session(folder, Path(output), session)
    return {'reused': reused, 'variant': folder.name, 'session': session if output is not None else None,
            'seconds': round(time.monotonic() - started, 1)}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game', type=Path, required=True)
    parser.add_argument('--output', type=Path, help='copia para instalar, con una sesión nueva; sin ella solo prepara')
    parser.add_argument('--rebuild', action='store_true', help='genera aunque nada haya cambiado')
    for name in PROBES:
        parser.add_argument('--' + name.replace('_', '-'), action='store_true')
    args = parser.parse_args()
    prepare(args.game, args.output, {name: getattr(args, name) for name in PROBES}, args.rebuild)
