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


class ViewTests(unittest.TestCase):
    def test_a_view_the_game_renamed_is_reported(self):
        """0.31.0: CK3 1.21 cambió «succession_law_change» por «law_change» y la fila de Leyes no abría nada."""
        exe = (GAME / 'binaries/ck3.exe').read_bytes()
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, 'a.gui').write_text(
                "onclick = \"[OpenGameViewData( 'law_change', GuiLawGroup.Self )]\" visible = \"[IsGameViewOpen('my_realm')]\" "
                "onclick = \"[OpenGameViewData('succession_law_change', GuiLawGroup.Self)]\"", encoding='utf-8')
            self.assertEqual(api.missing_views(Path(folder), exe), {'succession_law_change': ['a.gui']})


if __name__ == '__main__':
    unittest.main()
