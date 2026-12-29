"""0.18.3: sonda de la vista (AACVP1) y congelamientos reales de CK3 (tools/view_probe.py)."""
from __future__ import annotations

import json
from pathlib import Path
import re
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'companion')]
import character_sheet as cs  # noqa: E402
from event_accessibility import VIEW_PROBE, active_outboxes, campaign_emitter  # noqa: E402
from gui_diagnostics import DiagnosticDecoder, LoadWatch, StallWatch, TransportTrace, ViewProbe  # noqa: E402
from gui_source import parse  # noqa: E402
from latency_report import pairs, view_report  # noqa: E402
from protocol import Decoder  # noqa: E402
from sheet_engine import YES, Category, Scalar, Sheet  # noqa: E402
from sheet_harness import base_environment  # noqa: E402
from shortcut_diagnostics import transport  # noqa: E402
from test_gui_diagnostics import GuiEvaluator, literal  # noqa: E402
import view_probe  # noqa: E402
from voice_text import LanguageMarks  # noqa: E402

SESSION = 's'
ECHO = b'Running console command: '
F1 = (b'help help AACF1|s|g|rr||0|identity|scalar|-1|0|AAC_CATEGORY|Identidad|AAC_TAB||AAC_TEXT|Ragnar|AAC_END| xxxx\n')


def evaluator() -> GuiEvaluator:
    result = GuiEvaluator()
    result.environment.update(base_environment())
    return result


def true(e: GuiEvaluator, block) -> bool:
    return bool(eval(literal(block.get('visible')[1:-1]), {'__builtins__': {}}, e.environment.derive({})))


def run(e: GuiEvaluator, block, suffix: str) -> None:
    e.run(next(b for b in block.children if (b.get('name') or '').endswith(suffix)), 'on_finish')


def named(source: str) -> dict:
    return {b.get('name'): b for b in parse(source).descendants() if b.get('name')}


def probe() -> ViewProbe:
    return ViewProbe(SESSION, view_probe.contract())


class LadderTests(unittest.TestCase):
    def test_sizes_double_in_the_menu_go_through_the_single_emitter_and_stop(self):
        e = evaluator()
        e.values['aac_active'] = 'yes'
        ladder = named(view_probe.menu_widgets(SESSION))['aac_vp_ladder']
        emitter = named(transport(view_probe=view_probe.MENU_OUTBOX))['aac_single_emitter']
        decoder, received = probe(), []
        for _ in range(4 + view_probe.RUNGS + 3):
            if true(e, ladder):
                run(e, ladder, '_step')
            e.values['aac_transport_pulse'] = 'yes'
            e.values.pop('aac_emitting', None)
            if true(e, emitter):
                run(e, emitter, '_show')
                received += decoder.feed(ECHO + e.commands[-1].encode() + b'\n', 1.0)
        self.assertEqual([r['expected'] for r in received], [1024 * 2 ** n for n in range(6)])
        self.assertTrue(all(r['intact'] for r in received))
        self.assertFalse(true(e, ladder))
        self.assertEqual(len(e.commands), view_probe.RUNGS)

    def test_menu_voice_goes_first(self):
        e = evaluator()
        e.values.update(aac_active='yes', aac_pending='voz', aac_vp_settle=view_probe.SETTLE)
        ladder = named(view_probe.menu_widgets(SESSION))['aac_vp_ladder']
        run(e, ladder, '_step')
        self.assertEqual(e.values.get('aac_vp_menu_pending', ''), '')

    def test_normal_emitters_do_not_know_the_probe(self):
        for source in (transport(), transport(collections=True, windows=True), campaign_emitter(), campaign_emitter(window_probe=True, trace=True)):
            self.assertNotIn('aac_vp_', source)
        self.assertNotIn(VIEW_PROBE, active_outboxes(True))


def small_sheet() -> Sheet:
    categories = (Category('one', "'Uno'", (Scalar('a', "'alfa'"), Scalar('b', 'Texto', available='Hay', lazy=True))),
                  Category('two', "'Dos'", (Scalar('c', "'gamma'"),)),
                  Category('three', "'Tres'", (Scalar('d', "'delta'"),)))
    return Sheet(prefix='aac_mv_', root='View', focus='military', window='military_sheet', protocol='AACM1',
                 outbox='aac_military_outbox', root_widget='aac_military_sheet', identity="'uno'", opened="'(bool)yes'",
                 categories=categories, tabs=(), fixed_count=3, notices=('', 'open'), yields=False)


class ViewTests(unittest.TestCase):
    def setUp(self):
        self.sheet = small_sheet()
        self.blocks = named(view_probe.sheet_widgets(self.sheet, SESSION, ('one', 'two')))
        self.emitter = named(campaign_emitter(view_probe=True))
        self.e = evaluator()
        self.e.environment.update(Hay=True, Texto='beta')
        self.e.values.update(aac_campaign_focus='military', aac_vp_rung='n' * view_probe.RUNGS)
        self.seen: set[str] = set()

    def pulse(self):
        """Un latido: director y, como en el juego, _show solo al pasar a visible (también el del emisor)."""
        run(self.e, self.emitter['aac_campaign_transport'], '_clock_step')
        if true(self.e, self.blocks['aac_vp_run']):
            run(self.e, self.blocks['aac_vp_director'], '_step')
            for name, block in self.blocks.items():
                if not re.match('aac_vp_(d_|clear|fill)', name) or name.endswith('_lazy'):
                    continue
                self.show(name, block)
        self.show('emitter', self.emitter['aac_campaign_emitter'])

    def show(self, name, block):
        shown = true(self.e, block)
        if shown and name not in self.seen:
            run(self.e, block, '_show')
            shown = true(self.e, block)
        (self.seen.add if shown else self.seen.discard)(name)

    def records(self, pulses: int) -> list[dict]:
        decoder, result = probe(), []
        decoder.kinds = ['control', 'one', 'two', 'all']
        for _ in range(pulses):
            count = len(self.e.commands)
            self.pulse()
            for command in self.e.commands[count:]:
                result += decoder.feed(ECHO + command.encode() + b'\n', 1.0)
        return result

    def test_alternates_control_categories_and_whole_view_and_then_stops(self):
        records = self.records(700)
        self.assertEqual([(r['kind'], r['items']) for r in records[:5]],
                         [('control', 0), ('one', 2), ('two', 1), ('all', 4), ('control', 0)])
        self.assertEqual([r['phase'] for r in records], list(range(1, 4 * view_probe.ROUNDS + 1)))
        self.assertTrue(records[-1]['last'])
        self.assertFalse(true(self.e, self.blocks['aac_vp_run']))
        for name in ('aac_generation', 'aac_revision', 'aac_mv_cursor', 'aac_mv_sig'):
            self.assertNotIn(name, self.e.values)

    def test_unavailable_datum_is_not_evaluated(self):
        self.e.environment.update(Hay=False)
        del self.e.environment['Texto']         # leerlo sería un objeto nulo
        self.assertEqual([r['items'] for r in self.records(80)[:2]], [0, 1])

    def test_waits_for_the_ladder_and_for_silence(self):
        self.e.values['aac_vp_rung'] = 'nnn'
        self.assertEqual(self.records(60), [])
        self.e.values['aac_vp_rung'] = 'n' * view_probe.RUNGS
        for _ in range(60):
            self.e.values.update(aac_console_quiet='', aac_console_age='')
            self.pulse()
        self.assertEqual(self.e.values.get('aac_vp_n', ''), '')

    def test_interrupted_send_starts_over(self):
        # Cerrar F1 a mitad del envío corta su _show; al volver, la fase no puede quedarse atascada.
        self.e.values.update(aac_vp_stage='aaaaaa', aac_vp_on='one')
        self.seen.add('aac_vp_fill')
        self.assertEqual(self.records(60)[0]['phase'], 1)

    def test_functional_retry_goes_before_the_probe(self):
        self.e.values.update(aac_clock_outbox='C', aac_vp_outbox='P', aac_vp_rung='')
        for _ in range(100):
            self.pulse()
        self.assertEqual([c.split(' ')[0].split('|')[0] for c in self.e.commands], ['C', 'C', 'P'])

    def test_every_measured_datum_of_f1_keeps_its_guard(self):
        widgets = view_probe.sheet_widgets(cs.SHEET, SESSION)
        blocks = named(widgets)
        scalars = [s for _, group in view_probe.measured(cs.SHEET) for s in group]
        self.assertGreater(len(scalars), 50)
        for scalar in scalars:
            self.assertIn(scalar.available, blocks[f'aac_vp_d_{scalar.key}'].get('visible'))
            self.assertEqual(f'aac_vp_d_{scalar.key}_lazy' in blocks, scalar.lazy and scalar.available != YES)
        self.assertNotIn('trigger_on_create', ''.join(widgets.split('aac_vp_clear', 1)[1]))


class DecoderTests(unittest.TestCase):
    big = ECHO + b'help help AACVP1|s|size|nnnnnn|' + b'x' * 32768 + b'|AAC_END| ' + b'x' * 8192 + b'\n'

    def test_any_split_measures_the_same_and_f1_still_decodes(self):
        for size in (977, 4096, 65536):
            view, sheets, texts = probe(), Decoder(SESSION, {}, character_sheet={'identity': 'fixed'}), []
            others = (DiagnosticDecoder(SESSION, []), TransportTrace(SESSION), LanguageMarks(), LoadWatch())
            data, records = self.big + ECHO + F1, []
            for start in range(0, len(data), size):
                chunk = data[start:start + size]
                records += view.feed(chunk, 1.0)
                texts += [m.text for m in sheets.feed(chunk)]
                others[0].feed(chunk)
                others[1].feed(chunk, 1.0)
                others[2].feed(chunk)
                others[3].feed(chunk, 1.0)
            self.assertEqual([(r['received'], r['intact']) for r in records], [(32768, True)], size)
            self.assertEqual((texts, sheets.errors, others[0].errors), (['Ragnar'], [], []), size)

    def test_a_cut_command_is_measured_when_the_next_one_arrives(self):
        view, sheets = probe(), Decoder(SESSION, {}, character_sheet={'identity': 'fixed'})
        cut = self.big[:12000] + b'\n'
        self.assertEqual(view.feed(cut, 1.0), [])
        record, = view.feed(ECHO + F1, 2.0)
        self.assertEqual((record['complete'], record['intact']), (False, False))
        self.assertLess(record['received'], 12000)
        self.assertEqual([m.text for m in sheets.feed(cut + ECHO + F1)], ['Ragnar'])

    def test_records_never_carry_the_texts(self):
        record, = probe().feed(ECHO + 'help help AACVP1|s|view|n|all||D|Ragnar|D|Oro: 5|AAC_END| x'.encode(), 1.0)
        self.assertEqual((record['items'], record['kind'], record['last']), (2, 'all', False))
        self.assertNotIn('Ragnar', str(record))
        self.assertEqual(probe().feed(ECHO + b'help help AACVP1|s|view|n|otra|x|AAC_END|', 1.0)[0]['stage'], 'invalid')
        self.assertEqual(probe().feed(ECHO + b'help help AACVP1|vieja|view|n|all|x|AAC_END|', 1.0), [])


class NoticeTests(unittest.TestCase):
    def test_the_final_notice_waits_for_the_foreground_and_is_said_once(self):
        # Sesión c76aaca9: la última medida llegó con CK3 fuera del primer plano y el aviso se perdió.
        import main
        contract = view_probe.contract()
        last = ECHO + f"help help AACVP1|s|view|{'n' * contract['phases']}|all||D|Ragnar|AAC_END| x\n".encode()
        for foreground, expected in ((lambda turn: turn not in (2, 3), 4), (lambda turn: True, 2)):
            with tempfile.TemporaryDirectory() as folder:
                log, manifest, turn, spoken = Path(folder, 'debug.log'), Path(folder, 'manifest.json'), [0], []
                log.write_bytes(b'')
                manifest.write_text(json.dumps({'session': SESSION, 'controls': [], 'view_probe': contract}), encoding='utf-8')

                def alive() -> bool:
                    turn[0] += 1
                    if turn[0] == 2:
                        log.write_bytes(last)
                    return turn[0] < 7

                process = SimpleNamespace(alive=alive, foreground=lambda: foreground(turn[0]), close=lambda: None)
                speech = SimpleNamespace(say=lambda text, **_: spoken.append((turn[0], text)), silence=lambda: None, close=lambda text: None)
                keyboard = SimpleNamespace(activity=SimpleNamespace(wait=lambda seconds: None), drain=list, close=lambda: None,
                                           event_navigation=False)
                stalls = SimpleNamespace(start=lambda: None, close=lambda: None, take=lambda since: [])
                with patch.object(main, 'GameProcess', return_value=process), patch.object(main, 'Speech', return_value=speech), \
                        patch.object(main, 'KeyboardTrace', return_value=keyboard), patch.object(main, 'GameWindow'), \
                        patch.object(main, 'StallWatch', return_value=stalls):
                    main.run(log, manifest, 1, False, Path(folder, 'reader.jsonl'))
                self.assertEqual([t for t, text in spoken if text == main.voice_text.t('view_probe_done')], [expected])


class StallTests(unittest.TestCase):
    def watch(self, *answers):
        now, script, written = [0.0], iter(answers), []

        def ping():
            length, answer = next(script)
            now[0] += length
            return answer
        return StallWatch(ping, written.append, lambda: now[0]), written

    def test_a_freeze_is_one_record_even_when_the_wait_runs_out(self):
        watch, written = self.watch((0.01, True), (5, False), (2, True), (0.01, True))
        for _ in range(4):
            watch.step()
        self.assertEqual([r['event'] for r in written], ['game_stall_open', 'game_stall'])
        self.assertEqual(written[1]['ms'], 7000.0)
        self.assertEqual(watch.take(0.005), [[0.01, 7000.0], [7.01, 10.0]])
        self.assertEqual(watch.take(0), [])

    def test_without_a_window_nothing_is_recorded(self):
        watch, written = self.watch((0, None), (0.02, True))
        self.assertFalse(watch.step())
        self.assertTrue(watch.step())
        self.assertEqual(written, [])


class ReportTests(unittest.TestCase):
    def entries(self):
        view = lambda phase, kind, at, pings, items=0: dict(
            event='view_probe', stage='view', complete=True, phase=phase, kind=kind, bytes=items * 90, items=items, read_perf=at, pings=pings)
        return [dict(event='start', view_probe=True),
                dict(event='view_probe', stage='size', complete=True, expected=1024, received=1024, intact=True, read_perf=1.0, pings=[[0.95, 20.0]]),
                dict(event='view_probe', stage='size', complete=False, expected=2048, received=1500, intact=False, read_perf=2.0, pings=[]),
                view(1, 'control', 10.0, []), view(2, 'all', 11.0, [[10.5, 40.0], [10.95, 9.0]], 59),
                view(3, 'control', 12.0, [[11.5, 6.0]])]

    def test_costs_and_sizes(self):
        report = '\n'.join(view_report(self.entries(), []))
        self.assertIn('Mayor recibido entero: 1024 bytes', report)
        self.assertIn('2048 bytes: cortado en 1500', report)
        self.assertIn('all: 1 válidas, 59 datos, 5310 bytes. CK3 ocupado de más por segundo: mediana 24.5 ms', report)
        self.assertIn('control: 1 válidas, 0 datos, 0 bytes. CK3 ocupado de más por segundo: mediana 0.0 ms', report)
        self.assertEqual(view_report([dict(event='start')], []), [])

    def test_a_key_discards_the_measure_and_slow_answers_are_told_apart(self):
        key = lambda at: dict(event='key_input', phase='down', key='down', repeat=False, input_perf=at, modifiers={})
        said = lambda read: dict(event='prism_output', perf=read + .01, queued_perf=read, prism_start=read, prism_end=read + .01, read_perf=read)
        entries = [*self.entries(), key(10.5), key(20.0), said(21.0), key(30.0), said(31.0), key(40.0), said(41.0),
                   {**key(50.0), 'modifiers': {'ctrl': True}}, said(51.0),
                   dict(event='game_stall', start=19.8, end=20.95, ms=1150.0),
                   dict(event='game_stall', start=30.01, end=30.95, ms=940.0)]
        report = '\n'.join(view_report(entries, pairs(entries)))
        self.assertIn('Medidas de la vista de F1: 3, 1 descartadas', report)
        self.assertIn('con respuesta: 3. De más de 0,5 s: 3.', report)
        self.assertRegex(report, 'ya estaba congelado.*: 1. Se congeló después.*: 1. Sin un congelamiento.*: 1.')
        self.assertNotIn('no valen', report)

    def test_an_empty_or_unvalidated_run_is_not_reported_as_cheap(self):
        entries = self.entries()
        entries[4]['items'] = 0
        report = '\n'.join(view_report(entries, []))
        self.assertIn('Prueba no válida, sin ningún dato en: all', report)
        self.assertIn('los costes no valen', report)


if __name__ == '__main__':
    unittest.main()
