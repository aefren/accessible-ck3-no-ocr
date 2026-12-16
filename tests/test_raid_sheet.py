"""1.13.2: ventana de una incursión (raid_window, window_raid.gui, AACRD1), con apertura por _show/_hide."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'companion'), str(ROOT / 'tests')]
from build_mod import GAME  # noqa: E402
import campaign_sheets  # noqa: E402
import main_tab_sheet  # noqa: E402
import raid_sheet as rd  # noqa: E402
from gui_source import parse  # noqa: E402
from sheet_harness import Obj  # noqa: E402
from test_main_tab_sheets import Logged, environment, harness, with_toggle  # noqa: E402

CONTEXTS = {'Province.GetLootBreakdownTooltip.GetSubValues': 'ValueBreakdown', 'ValueBreakdown.GetSubValues': 'ValueBreakdown'}
DATACONTEXTS = {'Army.GetOwner': 'Character', 'Province.GetTitle.GetHolder': 'Character'}
LOC = {'RAID_BLOCKED_BY_COMBAT': 'El ejército incursor está en una batalla'}


def ruler(title: str, name: str, mine: bool = False, valid: bool = True) -> Obj:
    return Obj(IsValid=valid, IsLocalPlayer=mine, GetNameNoTooltip=name, GetPrimaryTitle=Obj(GetNameNoTooltip=title),
               GetID=7 if mine else 9)


class RaidSheetTests(unittest.TestCase):
    def setUp(self):
        self.log, self.opened = [], []
        self.owner = ruler('Reino de Dublín', 'Ivar')
        self.defender = ruler('Ducado de Úlster', 'Áed', mine=True)
        self.raid = Obj(GetName='Incursión de Úlster', IsBlocked=False,
                        GetEta=Obj(GetTimeDiffFromNow='23 días', GetString='16 de noviembre de 868'),
                        GetProgress=7.5, GetProgressNeeded=30, GetDailyProgressPercent=0.034,
                        GetRaidProgressTooltip='Botín y guarnición', GetAttackerMen=629, GetDefenderMen=250)
        self.province = Obj(GetHolding=Obj(GetName='Clogher', GetType=Obj(GetName='Tribu')),
                            GetTitle=Obj(IsCountyCapital=True, GetHolder=self.defender),
                            GetLoot=4, GetFortLevel=2, GetLootBreakdownTooltip=Obj(GetSubValues=[
                                Obj(GetName='Base', ShouldShowValue=True, GetValue='3', GetSubValues=[]),
                                Obj(GetName='Edificios', ShouldShowValue=True, GetValue='+1', GetSubValues=[])]), GetFortLevelTooltip='Nivel 2 por los edificios',
                            GetTerrain=Obj(GetNameNoTooltip='Colinas', GetEffects='Defensa +2'), GetCounty=Obj(GetTitle=Obj(GetID=31)))
        self.window = Logged(log=self.log, actions={'OpenHoldingView': 'holding', 'OpenArmyWindow': 'army', 'Close': 'close'})
        self.h = self.make()

    def make(self):
        env = environment((), self.opened, Localize=lambda key: LOC.get(key, key))
        env.update(RaidWindow=self.window, Raid=self.raid, Army=Obj(GetOwner=self.owner), Province=self.province,
                   DefaultOnCoatOfArmsRightClick=lambda ident: self.log.append(('goto', ident)),
                   Multiply_CFixedPoint=lambda a, b: float(a) * float(str(b).rsplit(')', 1)[-1]))
        h = harness(self, rd, CONTEXTS, DATACONTEXTS, **env)
        h.e.values['aac_rd_open'] = 'yes'
        return h

    def test_reads_the_window_in_order(self):
        h = self.h
        h.claim()
        self.assertEqual(h.e.values['aac_campaign_focus'], 'raid')
        self.assertEqual(h.speak(), 'Incursión de Úlster. Tiempo restante: 23 días.')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True), 'Final estimado: 16 de noviembre de 868')
        self.assertEqual(h.speak('_down'), 'Progreso: 8 de 30. Progreso diario: 3,4%.')
        self.assertEqual(h.speak('_down'), 'Incursor: Reino de Dublín, Ivar.')
        self.assertEqual(h.speak('_down'), 'Defensor: Ducado de Úlster, Áed (tú).')
        self.assertEqual(h.speak('_down'), 'Soldados incursores: 629. Guarnición: 250.')
        self.assertEqual(h.speak('_down'), 'Posesión: Clogher, Tribu, capital del condado. Intro: seleccionar la posesión.')
        self.assertEqual(h.speak('_down'), 'Botín: 4. Intro: desplegar el desglose.')
        self.assertEqual(h.speak('_down'), 'Nivel de fuerte: 2.')
        self.assertEqual(h.speak('_down'), 'Terreno: Colinas.')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True), 'Defensa +2')
        # La incursión no es tuya: no hay ejércitos propios que seleccionar.
        self.assertEqual(h.speak('_down'), 'Ir allí.')
        self.assertEqual(h.speak('_down'), 'Cerrar: Escape.')

    def test_blocked_raid_says_the_battle_instead_of_the_time_left(self):
        self.raid.IsBlocked = True
        h = self.h
        h.claim()
        self.assertEqual(h.speak(), 'Incursión de Úlster. El ejército incursor está en una batalla.')

    def test_enter_selects_the_holding_and_your_armies(self):
        self.owner.IsLocalPlayer = True
        h = self.h
        h.claim()
        h.speak()
        for _ in range(5):
            h.speak('_down')
        h.press('confirm')
        h.settle()
        self.assertEqual(self.log, ['holding'])
        for _ in range(3):
            h.speak('_down')
        self.assertEqual(h.speak('_down'), 'Tus ejércitos incursores. Intro: seleccionarlos.')
        h.press('confirm')
        h.settle()
        self.assertEqual(self.log, ['holding', 'army'])

    def test_enter_on_the_loot_unfolds_its_breakdown(self):
        # Primera prueba (sesión 0ad8b051): Mayús+V sobre el botín no daba nada; la ventana muestra su desglose.
        h = self.h
        with_toggle(h)
        h.claim()
        h.speak()
        for _ in range(6):
            h.speak('_down')
        h.press('confirm')
        h.settle()
        self.assertEqual(h.speak('_down'), 'Base: 3.')
        self.assertEqual(h.speak('_down'), 'Edificios: +1.')
        self.assertEqual(h.speak('_down'), 'Nivel de fuerte: 2.')

    def test_missing_raider_is_skipped_and_never_read(self):
        self.owner.IsValid = False
        h = self.h
        h.claim()
        h.speak()
        h.speak('_down')
        self.assertEqual(h.speak('_down'), 'Defensor: Ducado de Úlster, Áed (tú).')
        self.assertTrue(next(s for c in rd.CATEGORIES for s in c.segments if s.key == 'raider').lazy)

    def test_window_is_adapted_with_its_own_lifecycle_flag(self):
        source = (GAME / rd.SOURCE).read_text(encoding='utf-8-sig')
        adapted = rd.adapt_window(source, '0' * 8)
        self.assertIn("GetVariableSystem.Set('aac_rd_open', 'yes')", adapted)
        self.assertIn("GetVariableSystem.Set('aac_rd_open', '')", adapted)
        self.assertIn('aac_raid_sheet', adapted)
        self.assertEqual(len([b for b in parse(adapted).children if b.get('name') == rd.ROOT]), 1)
        self.assertEqual(campaign_sheets.spec('raid').raw, "GetVariableSystem.HasValue('aac_rd_open', 'yes')")
        self.assertNotIn("IsGameViewOpen('raid", rd.SPEC.raw + main_tab_sheet.window_probe('0' * 8))
        self.assertIn('window_raid.gui', (ROOT / 'tools/dev-common.ps1').read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()
