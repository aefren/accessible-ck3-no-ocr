"""Funciones que el juego no usa (0.18.1): CharacterListItem.GetProwessSkill existía y cerró CK3."""
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import check_engine_api as api  # noqa: E402
from build_mod import GAME  # noqa: E402


class NeverUsedTests(unittest.TestCase):
    def test_only_new_functions_without_native_use_are_reported(self):
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, 'a.gui').write_text('text = "[CharacterListItem.GetProwessSkill.GetValue]" '
                                             'text = "[Character.GetProwess]" text = "[CharacterListItem.GetDiplomacySkill.GetName]"', encoding='utf-8')
            self.assertEqual(api.never_used(Path(folder), GAME), ['GetProwessSkill'])


if __name__ == '__main__':
    unittest.main()
