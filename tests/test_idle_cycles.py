"""0.18.4: los ciclos de foco de las hojas solo laten con trabajo pendiente (Sheet.awake).

La sesión c76aaca9 mostró un bloqueo de CK3 de unos 100 ms cada 0,18 s en toda la partida: los ciclos de las 87 hojas
de campaña evaluaban 10,5 MB en cada pulso con las ventanas cerradas. Aquí se compara el ciclo nuevo con el antiguo
(siempre despierto) y se prueban los traspasos, que ya no laten a la vez.
"""
from __future__ import annotations

from pathlib import Path
import random
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'companion')]
import campaign_sheets  # noqa: E402
from campaign_sheets import NATIVE_BLOCKER  # noqa: E402
from gui_expr import ACTIVE  # noqa: E402
from gui_source import parse  # noqa: E402
from sheet_harness import base_environment  # noqa: E402
from suggestions_panel import native_widget  # noqa: E402
from test_gui_diagnostics import GuiEvaluator, literal  # noqa: E402

SHEETS = [s for s in campaign_sheets.SHEETS if s.layer != 'pause']
VIEWS = {s.focus: s.raw.split("IsGameViewOpen('")[1].split("'")[0] for s in SHEETS if 'IsGameViewOpen' in s.raw}
# F1, F2, Intriga, lista de guerras, dos diálogos, el panel y la barra lateral: todas las capas y las dos clases de apertura.
MIXED = ('character', 'realm', 'intrigue', 'wars', 'house', 'interaction', 'suggestions', 'outliner')


def cycle(source: str, suffix: str = '_release'):
    """(condición de su widget, sentencias) de un ciclo del HUD, ya compiladas."""
    widget = next(b for b in parse(source).children if (b.get('name') or '').endswith(suffix))
    step = next(b for b in widget.children if (b.get('name') or '').endswith('_step'))
    return (compile(literal(widget.get('visible')[1:-1]), 'visible', 'eval'),
            [compile(literal(p.value[1:-1]), 'step', 'eval') for p in step.properties if p.key == 'on_finish'])


CYCLES = {s.focus: cycle(s.load().SHEET.hud_widgets('s')) for s in SHEETS}
NATIVE = cycle(native_widget(), '_native_return')


class Hud:
    """El HUD de varias hojas: «gated» respeta el visible de cada ciclo; sin él laten siempre, como hasta 0.18.3."""

    def __init__(self, names, gated: bool) -> None:
        self.names, self.gated, self.views, self.stalled = names, gated, set(), set()
        self.e = GuiEvaluator()
        self.e.environment.update(base_environment())
        self.e.environment.update(IsGameViewOpen=lambda view: view in self.views)
        self.e.values.update(aac_campaign_focus='campaign', aac_window='campaign', aac_stack='campaign',
                             aac_generation='g', aac_revision='r')
        self.runs = 0

    def spec(self, name: str):
        return campaign_sheets.spec(name)

    def shown(self, name: str, value: bool) -> None:
        if name in VIEWS:
            (self.views.add if value else self.views.discard)(VIEWS[name])
        else:
            self.e.values[self.spec(name).prefix + 'open'] = 'yes' if value else ''
            if name == 'outliner':
                self.e.values['aac_ol_shown'] = 'yes'

    def true(self, code) -> bool:
        return bool(eval(code, {'__builtins__': {}}, self.e.environment))

    def visible(self, name: str) -> bool:
        return not self.gated or self.true(CYCLES[name][0])

    def execute(self, codes) -> None:
        for code in codes:
            eval(code, {'__builtins__': {}}, self.e.environment)

    def step(self, name: str) -> None:
        self.runs += 1
        self.execute(CYCLES[name][1])

    def observers(self) -> None:
        """El observador de la ventana con foco: marca que late y fija la identidad."""
        for name in self.names:
            prefix = self.spec(name).prefix
            raw = self.true(compile(literal(self.spec(name).raw), 'raw', 'eval'))
            if raw and name not in self.stalled and self.focus == name and not self.e.environment['IsPauseMenuShown']:
                self.e.values[prefix + 'alive'] = 'yes'
                self.e.values[prefix + 'char'] = 'id'
                self.e.values[prefix + 'cursor'] = self.e.values.get(prefix + 'cursor') or 'row'

    def pulse(self) -> None:
        """Un pulso con todos los ciclos a la vez."""
        self.observers()
        for name in self.names:
            if self.visible(name):
                self.step(name)
        if self.true(NATIVE[0]):
            self.execute(NATIVE[1])

    @property
    def focus(self) -> str:
        return self.e.values['aac_campaign_focus']

    def state(self) -> dict[str, str]:
        # claim, release y missing pueden quedar de la última vez: se recalculan antes de leerse, o los fija la toma del
        # foco. Si influyeran en algo, aparecería en las demás variables de los pulsos siguientes.
        return {k: v for k, v in self.e.values.items() if v != '' and not k.endswith(('_claim', '_release', '_missing'))}


class ConditionTests(unittest.TestCase):
    def test_it_runs_every_frame_and_stays_small(self):
        total = 0
        for spec in SHEETS:
            sheet = spec.load().SHEET
            condition = sheet.awake()
            self.assertIn(f"[{condition}]", sheet.hud_widgets('s'))
            self.assertIn(spec.raw, condition)
            self.assertNotIn(NATIVE_BLOCKER, condition)
            self.assertLess(len(condition), 500, spec.focus)
            total += len(condition)
        self.assertLess(total, 40_000)

    def test_an_unregistered_sheet_keeps_beating(self):
        class Loose(type(campaign_sheets.spec('house').load().SHEET)):
            raw = None
        self.assertEqual(Loose.awake(object.__new__(Loose)), ACTIVE)


class EquivalenceTests(unittest.TestCase):
    def test_closed_windows_rest_and_every_sheet_opens_and_returns_the_focus(self):
        names = [s.focus for s in SHEETS]
        hud = Hud(names, True)
        hud.pulse()
        self.assertEqual(hud.runs, 0)
        for name in names:
            hud.shown(name, True)
            hud.pulse()
            self.assertEqual(hud.focus, name)
            hud.pulse()
            self.assertEqual((hud.focus, hud.e.values.get(hud.spec(name).prefix + 'blocked', '')), (name, ''))
            hud.shown(name, False)
            for _ in range(3):
                hud.pulse()
            self.assertEqual(hud.focus, 'campaign', name)
            self.assertFalse(any(hud.visible(n) for n in names), name)

    def test_same_result_as_the_cycle_that_never_rested(self):
        for seed in range(12):
            pick = random.Random(seed)
            old, new = Hud(MIXED, False), Hud(MIXED, True)
            shown = set()
            for number in range(70):
                roll, name, flag = pick.random(), pick.choice(MIXED), pick.random() < .5
                for hud in (old, new):
                    if roll < .5:
                        hud.shown(name, name not in shown)
                    elif roll < .58:
                        hud.e.environment['IsCenterWindowOpen'] = flag
                    elif roll < .64:
                        hud.e.environment['IsPauseMenuShown'] = flag
                    elif roll < .70:
                        (hud.stalled.add if flag else hud.stalled.discard)(name)
                    elif roll < .74 and hud.focus == 'campaign':
                        hud.e.values['aac_campaign_focus'] = 'event'
                    elif roll < .80 and hud.focus == 'event':
                        hud.e.values['aac_campaign_focus'] = 'campaign'
                    hud.pulse()
                if roll < .5:
                    shown ^= {name}
                self.assertEqual(new.state(), old.state(), (seed, number, name, roll))
            self.assertLess(new.runs, old.runs)


class HandoverTests(unittest.TestCase):
    """Fotogramas de 0,01 s: cada ciclo late cada 0,16 s desde que se ve, con su propio desfase."""
    PERIOD = 16

    def run_frames(self, hud: Hud, due: dict[str, int], frame: int, count: int) -> tuple[int, list[str]]:
        heard = []
        for frame in range(frame, frame + count):    # sin fotogramas (gap 0) los dos cambios llegan juntos
            hud.observers()
            for name in hud.names:
                if not hud.visible(name):
                    due.pop(name, None)
                elif name not in due:
                    due[name] = frame + 1            # _show: 0,01 s y su paso
                elif frame >= due[name]:
                    hud.step(name)
                    due[name] = frame + self.PERIOD
            heard.append(hud.focus)
        return frame + bool(count), heard

    def test_one_sheet_hands_over_to_another_without_campaign(self):
        for first, second in (('character', 'realm'), ('realm', 'character'), ('character', 'intrigue'),
                              ('suggestions', 'character'), ('house', 'realm'), ('realm', 'house')):
            for phase in range(0, self.PERIOD, 3):
                for gap in (-20, -5, -1, 0, 1, 7, 13):   # la segunda se abre antes, a la vez o algo después de cerrarse la primera
                    hud, due = Hud((first, second), True), {}
                    hud.shown(first, True)
                    frame, heard = self.run_frames(hud, due, 0, 40 + phase)
                    self.assertEqual(heard[-1], first)
                    changes = [(first, False), (second, True)] if gap >= 0 else [(second, True), (first, False)]
                    for (name, value), wait in zip(changes, (abs(gap), 60)):
                        hud.shown(name, value)
                        frame, more = self.run_frames(hud, due, frame, wait)
                        heard += more
                    case = (first, second, phase, gap)
                    self.assertEqual(heard[-1], second, case)
                    self.assertNotIn('campaign', heard[heard.index(first):], case)

    def test_closing_and_reopening_starts_at_once(self):
        hud, due = Hud(('character', 'realm'), True), {}
        frame = 0
        for _ in range(3):
            hud.shown('character', True)
            frame, heard = self.run_frames(hud, due, frame, 40)
            self.assertLessEqual(heard.index('character'), 2)
            hud.shown('character', False)
            frame, heard = self.run_frames(hud, due, frame, 60)
            self.assertEqual((heard[-1], due), ('campaign', {}))


if __name__ == '__main__':
    unittest.main()
