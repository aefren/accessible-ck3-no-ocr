"""0.5.15: medición por etapas (pulsación → llegada a debug.log → voz)."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
sys.path.insert(0, str(ROOT / 'companion'))

from latency_report import debug_stats, pairs, summary, transport_report  # noqa: E402
from gui_diagnostics import TransportTrace


def key(perf: float, name: str = 'down', repeat: bool = False) -> dict:
    return {'event': 'key_input', 'phase': 'down', 'key': name, 'repeat': repeat, 'input_perf': perf,
            'modifiers': {'shift': False, 'ctrl': False, 'alt': False}}


class TransportTraceTests(unittest.TestCase):
    command = (b'Running console command: help help AACRD1|s|gg|rrr|detail|AAC_TEXT|loot\n'
               b'|AAC_END| AACTX1=cc:c:cccccc:ccccc:raid:raid,notification, AACLANG=english xxxx')

    def test_every_split_preserves_end_time_and_identity(self) -> None:
        end = self.command.index(b' AACTX1=')
        for i in range(len(self.command)+1):
            trace = TransportTrace('s')
            record, = trace.feed(self.command[:i], 1.0) + trace.feed(self.command[i:], 2.0)
            self.assertEqual(record['read_perf'], 1.0 if i >= end else 2.0, i)
            self.assertEqual((record['generation'], record['revision']), (2, 3))
            self.assertEqual(record['wait_ticks'], 4)
            self.assertEqual(record['pending'], ['raid', 'notification'])
            self.assertNotIn('loot', str(record))

    def test_rejects_foreign_session_and_recovers_from_invalid_or_legacy_message(self) -> None:
        trace = TransportTrace('s')
        self.assertEqual(trace.feed(self.command.replace(b'|s|', b'|other|'), 1), [])
        self.assertEqual(trace.feed(self.command.split(b' AACTX1=')[0], 2), [])
        invalid, valid = trace.feed(self.command.replace(b'=cc:', b'=bad:') + self.command, 3)
        self.assertEqual(invalid['event'], 'transport_invalid')
        self.assertEqual(valid['read_perf'], 3)
        self.assertEqual(trace.feed(b'console.cpp:12', 4), [])
        rejection, = trace.feed(b'45 console.cpp:1245', 5)
        self.assertEqual(rejection['count'], 2)

    def test_report_preserves_multiple_messages_and_checks_matching_log(self) -> None:
        trace = TransportTrace('s')
        data = self.command + b'\n' + self.command.replace(b':raid:raid,notification,', b':retry:')
        entries = [{'event': 'start', 'transport_trace': True, 'session': 's'}, key(1),
                   *trace.feed(data, 1.125), {'event': 'tolk_output', 'read_perf': 1.125, 'perf': 1.13}]
        report = '\n'.join(transport_report(entries, pairs(entries), True))
        self.assertIn('1 originales, 1 reenvíos', report)
        self.assertIn('Bloques con varios envíos: 1', report)
        self.assertIn('down +125.0 ms voz=1 AACRD1 raid g2 r3', report)
        self.assertIn('AACRD1 retry', report)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'debug.log'
            path.write_bytes(data + self.command.replace(b'|s|', b'|other|'))
            self.assertIn('en debug.log: 2', debug_stats(path, entries)[-1])
            path.write_bytes(self.command)
            self.assertIn("Solo en reader.jsonl: {'AACRD1': 1}", debug_stats(path, entries)[-1])

    def test_campaign_comparison_counts_actual_probe_turns_not_pending_boxes(self) -> None:
        trace = TransportTrace('s')
        probe = self.command.replace(b'AACRD1', b'AACZ1').replace(b':raid:raid,notification,', b':retry:')
        message = self.command.replace(b'raid,notification,', b'raid,window_probe,')
        entries = [{'event': 'start', 'window_probe': True, 'transport_trace': True},
                   *trace.feed(probe, 1), key(1.05), *trace.feed(message, 1.2),
                   {'event': 'tolk_output', 'read_perf': 1.2, 'perf': 1.21},
                   key(2), *trace.feed(message, 2.1),
                   {'event': 'tolk_output', 'read_perf': 2.1, 'perf': 2.11}]
        report = '\n'.join(transport_report(entries, pairs(entries)))
        self.assertIn('AACZ1 activa. Envíos: 1. Reenvíos incluidos: 1.', report)
        self.assertIn('2 respuestas, mediana 135.00 ms', report)
        self.assertIn('enfriamiento posterior a AACZ1: 1.', report)


class LatencyReportTests(unittest.TestCase):
    def test_each_key_is_paired_with_the_next_chunk_and_speech_before_the_next_key(self) -> None:
        entries = [
            key(10.0),
            {'event': 'log_chunk', 'read_perf': 10.120, 'messages': 1},
            {'event': 'tolk_output', 'perf': 10.125, 'text': 'Salud'},
            key(10.5, repeat=True),
            key(11.0, 'escape'),
            # Sin respuesta antes de la pulsación siguiente: no se atribuye la voz posterior.
            key(11.2, 'up'),
            {'event': 'log_chunk', 'read_perf': 11.25, 'messages': 2},
            {'event': 'tolk_output', 'perf': 11.26, 'text': 'Edad'},
        ]
        rows = pairs(entries)
        self.assertEqual([r['key'] for r in rows], ['down', 'escape', 'up'])
        self.assertAlmostEqual(rows[0]['game_ms'], 120, places=3)
        self.assertAlmostEqual(rows[0]['companion_ms'], 5, places=3)
        self.assertAlmostEqual(rows[0]['total_ms'], 125, places=3)
        self.assertEqual((rows[1]['game_ms'], rows[1]['total_ms']), (None, None))
        self.assertAlmostEqual(rows[2]['total_ms'], 60, places=3)
        self.assertIn('Pulsación → lectura (incluye sondeo): 2 medidas', summary(rows)[0])

    def test_exact_read_survives_interleaved_chunks_and_legacy_uses_last(self) -> None:
        entries = [key(1), {'event': 'log_chunk', 'read_perf': 1.1, 'prepare_ms': 1, 'decode_ms': 2},
                   {'event': 'log_chunk', 'read_perf': 1.2},
                   {'event': 'prism_output', 'perf': 1.31, 'read_perf': 1.1, 'queued_perf': 1.11,
                    'prism_start': 1.25, 'prism_end': 1.3}]
        row = pairs(entries)[0]
        for field, value in zip(('game_ms', 'decode_ms', 'process_ms', 'queue_ms', 'speech_ms',
                                 'companion_ms', 'total_ms'), (100, 2, 7, 140, 50, 200, 300)):
            self.assertAlmostEqual(row[field], value)
        entries[-1] = {'event': 'tolk_output', 'perf': 1.31}
        self.assertAlmostEqual(pairs(entries)[0]['companion_ms'], 110)

    def test_skip_rejected_and_late_outputs_and_do_not_invent_local_origin(self) -> None:
        row = pairs([key(2), {'event': 'log_chunk', 'read_perf': 2.01},
                     {'event': 'tolk_output', 'perf': 2.02, 'read_perf': 1.95},
                     {'event': 'tolk_output', 'perf': 2.03, 'accepted': False},
                     {'event': 'tolk_output', 'perf': 2.04, 'read_perf': None}])[0]
        self.assertAlmostEqual(row['total_ms'], 40)
        self.assertIsNone(row['companion_ms'])

    def test_tail_skips_history_follows_append_truncation_and_larger_replacement(self) -> None:
        from main import LogTail
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'debug.log'
            path.write_bytes(b'old')
            tail = LogTail(path)
            try:
                self.assertEqual(tail.read(), (False, b''))
                original = tail.stream
                with path.open('ab') as stream:
                    stream.write(b'new')
                self.assertEqual(tail.read(), (False, b'new'))
                self.assertIs(tail.stream, original)
                path.write_bytes(b'x')
                self.assertEqual(tail.read(), (True, b'x'))
                path.rename(path.with_suffix('.old'))
                path.write_bytes(b'replacement')
                self.assertEqual(tail.read(), (True, b'replacement'))
                self.assertEqual(tail.read(), (False, b''))
                path.unlink()
                self.assertEqual(tail.read(), (False, b''))
            finally:
                tail.close()

    def test_tail_created_late_and_large_chunk(self) -> None:
        from main import LogTail
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'debug.log'
            tail = LogTail(path)
            try:
                self.assertEqual(tail.read(), (False, b''))
                path.write_bytes(b'a' * 1048576 + b'end')
                self.assertEqual(len(tail.read()[1]), 1048576)
                self.assertEqual(tail.read(), (False, b'end'))
            finally:
                tail.close()

    def test_main_loop_wakes_for_key_and_tags_spoken_snapshot(self) -> None:
        import main
        with tempfile.TemporaryDirectory() as directory, patch.object(main, 'GameProcess') as game, \
                patch.object(main, 'KeyboardTrace') as keyboard, patch.object(main, 'Speech') as speech:
            root = Path(directory)
            log, manifest, audit = root/'debug.log', root/'manifest.json', root/'reader.jsonl'
            manifest.write_text(json.dumps({'session': 'test', 'transport_trace': 'AACTX1', 'controls': [
                {'identity': 'button', 'logical_id': 'new', 'section': 'menu'}]}))
            game.return_value.alive.side_effect = [True, True, True, False, False]
            game.return_value.foreground.side_effect = [True, True, False]
            keyboard.return_value.drain.side_effect = [[], [key(1)], [], []]
            waits = []
            def on_wait(seconds: float) -> None:
                waits.append(seconds)
                if len(waits) == 1:
                    log.write_bytes(b'Running console command: help help AAC1|test|main|g|r|new|button|menu|enabled|New||AAC_END|'
                                    b' AACLANG=english xxxx' + TransportTraceTests.command.replace(b'|s|', b'|test|'))
            keyboard.return_value.activity.wait.side_effect = on_wait
            with main.voice_text.speaking('spanish'):
                main.run(log, manifest, 1, False, audit)
                self.assertEqual(main.voice_text.game_language(), 'english')
            self.assertEqual(waits, [0.025, 0.005, 0.025])
            speech.return_value.silence.assert_called_once()
            events = [json.loads(line) for line in audit.read_text(encoding='utf-8').splitlines()]
            block = next(e for e in events if e['event'] == 'log_chunk')
            self.assertEqual(speech.return_value.say.call_args.kwargs['read_perf'], block['read_perf'])
            sent = next(e for e in events if e['event'] == 'transport')
            self.assertEqual(sent['read_perf'], block['read_perf'])
            self.assertGreaterEqual(block['poll_gap_ms'], 0)
            self.assertGreaterEqual(block['read_ms'], 0)
            self.assertEqual(block['end_offset'], log.stat().st_size)

    def test_recorder_drains_multiple_batches_in_order(self) -> None:
        from main import Recorder
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'reader.jsonl'
            recorder = Recorder(path)
            for index in range(500):
                recorder.write({'event': 'prueba', 'index': index})
            recorder.close()
            self.assertFalse(recorder.worker.is_alive())
            self.assertEqual([json.loads(line)['index'] for line in path.read_text().splitlines()], list(range(500)))

    def test_debug_log_counts_messages_bytes_and_console_rejections(self) -> None:
        log = (b'[10:00:00][D][console.cpp:1164]: Running console command: help help AACF1|s|g|r|AAC_END| xxxx\n'
               b'[10:00:00][D][console.cpp:1245]: You can\'t add new commands while the console is still running commands\n'
               b'[10:00:01][D][console.cpp:1164]: Running console command: help help AACW1|s|g|r|AAC_END| xxxx\n')
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'debug.log'
            path.write_bytes(log)
            stats = debug_stats(path)
        self.assertIn('2 mensajes AAC', stats[0])
        self.assertEqual(stats[1], 'Rechazos de consola (console.cpp:1245): 1')
        self.assertIn('AACF1 1', stats[2])

    def test_recorder_stamps_every_record_with_perf_counter(self) -> None:
        from main import Recorder
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'reader.jsonl'
            recorder = Recorder(path)
            recorder.write({'event': 'x'})
            recorder.close()
            record = json.loads(path.read_text(encoding='utf-8'))
        self.assertIsInstance(record['perf'], float)
        self.assertEqual(record['event'], 'x')


if __name__ == '__main__':
    unittest.main()
