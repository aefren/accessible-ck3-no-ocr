"""Generación reutilizable de dev_install.bat (tools/dev_payload.py, 1.13.5).

Sin generar: las pruebas usan una huella y un manifiesto sintéticos sobre la instalación real de CK3,
y comprueban cuándo se reutiliza la generación guardada y cuándo hay que generar otra vez.
"""
from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import uuid

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import build_mod  # noqa: E402
import dev_payload  # noqa: E402

GAME = build_mod.GAME
OPTIONS = {name: False for name in dev_payload.PROBES}


class DevPayloadTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix='aac-dev-payload-'))
        self.folder = self.root / 'normal'
        self.folder.mkdir()
        self.key = dev_payload.base_key(GAME, OPTIONS)
        files, dirs = dev_payload.stamps(GAME, ['launcher/launcher-settings.json', 'game/gui/hud.gui'], ['game/gui'])
        self.saved = dict(self.key, game_files=files, game_dirs=dirs, repo_files=dev_payload.repo_stamps(['AGENTS.md']),
                          generated='2026-12-17T12:25:00+01:00')
        manifest = {'session': dev_payload.CANONICAL, 'version': build_mod.VERSION, 'game_version': build_mod.GAME_VERSION,
                    'gui_diagnostics': {'experiment': 'baseline'},
                    'hashes': {'game/gui/hud.gui': build_mod.HASHES['game/gui/hud.gui']}}
        (self.folder / 'aac-manifest.json').write_text(json.dumps(manifest), encoding='utf-8')
        self.write()

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def write(self):
        (self.folder / dev_payload.KEY_FILE).write_text(json.dumps(self.saved), encoding='utf-8')

    def reason(self):
        return dev_payload.cached_reason(self.folder, self.key, GAME, 'normal')

    def test_unchanged_generation_is_reused(self):
        self.assertIsNone(self.reason())

    def test_missing_or_damaged_key_regenerates(self):
        (self.folder / dev_payload.KEY_FILE).write_text('{', encoding='utf-8')
        self.assertEqual(self.reason(), 'There is no previous generation.')

    def test_code_change_regenerates(self):
        self.key = dict(self.key, tools='0' * 64)
        self.assertEqual(self.reason(), 'The mod code changed since the last generation.')

    def test_option_change_regenerates(self):
        self.key = dict(self.key, options=dict(OPTIONS, window_probe=True))
        self.assertEqual(self.reason(), 'The generation options changed.')

    def test_changed_game_file_regenerates(self):
        self.saved['game_files']['game/gui/hud.gui'][1] -= 1
        self.write()
        self.assertEqual(self.reason(), 'Your copy of CK3 changed since the last generation.')

    def test_new_file_in_a_read_folder_regenerates(self):
        self.saved['game_dirs']['game/gui'] = '0' * 64
        self.write()
        self.assertEqual(self.reason(), 'Your copy of CK3 changed since the last generation.')

    def test_changed_repository_file_read_outside_tools_regenerates(self):
        self.saved['repo_files']['AGENTS.md'] = '0' * 64
        self.write()
        self.assertEqual(self.reason(), 'The mod code changed since the last generation.')

    def test_game_version_change_regenerates(self):
        self.key = dict(self.key, game_version='1.22.0')
        self.assertEqual(self.reason(), 'Your copy of CK3 changed since the last generation.')

    def test_manifest_that_fails_the_launch_check_regenerates(self):
        manifest = json.loads((self.folder / 'aac-manifest.json').read_text(encoding='utf-8'))
        manifest['hashes'] = {'game/gui/hud.gui': '0' * 64}
        (self.folder / 'aac-manifest.json').write_text(json.dumps(manifest), encoding='utf-8')
        self.assertTrue(self.reason().startswith('The previous generation does not match your game'))

    def test_code_hash_counts_generator_files_only(self):
        # Los .ps1 no los lee el generador; la compañera y mod/ quedan fuera de tools/ y se copian al instalar.
        before = dev_payload.tools_hash()
        launcher = dev_payload.TOOLS / 'aac_dev_payload_probe.ps1'
        module = dev_payload.TOOLS / 'aac_dev_payload_probe.py'
        try:
            launcher.write_text('# prueba', encoding='utf-8')
            self.assertEqual(dev_payload.tools_hash(), before)
            module.write_text('# prueba', encoding='utf-8')
            self.assertNotEqual(dev_payload.tools_hash(), before)
        finally:
            launcher.unlink(missing_ok=True)
            module.unlink(missing_ok=True)

    def test_copy_gives_each_install_its_own_session(self):
        (self.folder / 'gui').mkdir()
        (self.folder / 'gui/a.gui').write_text(f'x {dev_payload.CANONICAL} y', encoding='utf-8')
        session = str(uuid.uuid4())
        target = self.root / 'copia'
        dev_payload.copy_with_session(self.folder, target, session)
        self.assertEqual((target / 'gui/a.gui').read_text(encoding='utf-8'), f'x {session} y')
        self.assertEqual(json.loads((target / 'aac-manifest.json').read_text(encoding='utf-8'))['session'], session)
        self.assertFalse((target / dev_payload.KEY_FILE).exists())
        with self.assertRaises(ValueError):
            dev_payload.copy_with_session(self.folder, target, session)

    def test_variant_names(self):
        self.assertEqual(dev_payload.variant(OPTIONS), 'normal')
        self.assertEqual(dev_payload.variant(dict(OPTIONS, window_probe=True, transport_trace=True)),
                         'transport-trace-window-probe')


class InstallerInventoryTests(unittest.TestCase):
    def test_no_file_is_listed_twice(self):
        """0.21.0: dos ventanas repetidas en ManagedFiles se instalaban bien, pero start.bat rechazaba el recibo."""
        common = Path(__file__).resolve().parents[1] / 'tools/dev-common.ps1'
        script = (f". '{common}'; $ManagedFiles | Group-Object | Where-Object Count -gt 1 | ForEach-Object Name; "
                  "'total ' + $ManagedFiles.Count")
        result = subprocess.run(['powershell', '-NoProfile', '-Command', script], capture_output=True, text=True, timeout=60)
        lines = result.stdout.split('\n')
        self.assertTrue(lines[0].startswith('total '), result.stdout + result.stderr)


if __name__ == '__main__':
    unittest.main()
