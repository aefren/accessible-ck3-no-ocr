from __future__ import annotations
from pathlib import Path
import sys
import threading
import unittest
from unittest.mock import Mock, patch, call

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'companion'))
from speech import BRAILLE, REQUIRED, Prism, Queued, Request, Speech, Stop, pending_outputs


class SpeechTests(unittest.TestCase):
    def test_coalescing_keeps_timestamps_and_stop_supersedes_backlog(self) -> None:
        batch = [Request('a', 1, 0.9), Request(Queued('anuncio'), 2, 1.9),
                 Request('a', 3, 2.9), Request(Queued('anuncio'), 4, 3.9)]
        self.assertEqual(pending_outputs(batch), batch[2:])
        stop = Request(Stop('Fin'), 5, None)
        self.assertEqual(pending_outputs(batch + [stop]), [stop])

    def test_zdsr_braille_failure_does_not_reject_or_repeat_speech(self) -> None:
        dll = fake_prism(b'SAPI', b'OneCore', b'Clipboard', b'UIA', b'NVDA', b'ZDSR')
        dll.prism_backend_get_features.side_effect = [REQUIRED & ~1, REQUIRED, REQUIRED | BRAILLE]
        dll.prism_backend_braille.return_value = 6
        threads = []
        records = []
        def report(row):
            records.append(row)
            threads.append(threading.get_ident())

        with patch('speech.ctypes.CDLL', return_value=dll) as load:
            voice = Speech(Path('mod'), report)
            voice.close('Łódź, señorío')
        load.assert_called_once_with(str(Path('mod/prism.dll').resolve()))
        self.assertEqual(len(set(threads)), 1)
        self.assertNotIn(threading.get_ident(), threads)
        self.assertEqual(dll.prism_registry_create.call_args_list, [call(10, 5), call(10, 6)])
        dll.prism_backend_initialize.assert_called_once_with(6)
        data = 'Łódź, señorío'.encode()
        dll.prism_backend_speak.assert_called_once_with(6, data, True)
        dll.prism_backend_braille.assert_called_once_with(6, data)
        self.assertEqual(records[0]['name'], 'ZDSR')
        self.assertTrue(records[1]['accepted'])
        self.assertEqual(records[1]['braille_code'], 6)
        self.assertEqual([r['event'] for r in records], ['reader', 'prism_output'])
        self.assertEqual(dll.prism_backend_free.call_args_list, [call(5), call(6)])
        dll.prism_shutdown.assert_called_once_with(10)

    def test_disconnected_reader_is_replaced_on_next_request(self) -> None:
        dll = fake_prism(b'NVDA', b'JAWS')
        dll.prism_backend_initialize.side_effect = [0, 16, 0]
        dll.prism_backend_speak.side_effect = [16, 0]
        records, rejected = [], threading.Event()
        def report(row):
            records.append(row)
            if row['event'] == 'speech_rejected':
                rejected.set()

        with patch('speech.ctypes.CDLL', return_value=dll):
            voice = Speech(Path('mod'), report)
            try:
                voice.say('Uno', read_perf=1.25)
                self.assertTrue(rejected.wait(2), records)
            finally:
                voice.close('Dos')
        outputs = [r for r in records if r['event'] == 'prism_output']
        self.assertEqual([(r['reader'], r['accepted']) for r in outputs], [('NVDA', False), ('JAWS', True)])
        self.assertEqual(outputs[0]['read_perf'], 1.25)
        self.assertLessEqual(outputs[0]['queued_perf'], outputs[0]['prism_start'])
        self.assertLessEqual(outputs[0]['prism_start'], outputs[0]['prism_end'])
        self.assertEqual(dll.prism_backend_speak.call_count, 2)
        dll.prism_backend_braille.assert_not_called()

    def test_reader_can_start_late_and_silence_uses_stop(self) -> None:
        dll = fake_prism(b'NVDA')
        dll.prism_backend_get_features.side_effect = [0, REQUIRED, REQUIRED]
        dll.prism_backend_stop.return_value = 0
        with patch('speech.ctypes.CDLL', return_value=dll), patch('speech.time.perf_counter', side_effect=[0, .5, 1]):
            prism = Prism(Path('mod'), Mock())
            try:
                prism.detect()
                self.assertEqual(prism.send('Descartar', True), (16, None))
                self.assertEqual(prism.send('Leer', True), (0, None))
                self.assertEqual(prism.send('', True), (0, None))
            finally:
                prism.close()
        dll.prism_backend_speak.assert_called_once_with(1, b'Leer', True)
        dll.prism_backend_stop.assert_called_once_with(1)

    def test_missing_dll_or_context_is_explicit_error(self) -> None:
        dll = fake_prism()
        dll.prism_init.return_value = None
        for result in (OSError('prism.dll'), dll):
            records = []
            with patch('speech.ctypes.CDLL', side_effect=[result]):
                voice = Speech(Path('mod'), records.append)
                voice.close()
            self.assertEqual(records[-1]['event'], 'speech_error')
        dll.prism_shutdown.assert_not_called()


def fake_prism(*names: bytes) -> Mock:
    dll = Mock()
    dll.prism_init.return_value = 10
    dll.prism_registry_count.return_value = len(names)
    dll.prism_registry_id_at.side_effect = lambda ctx, i: i + 1
    dll.prism_registry_name.side_effect = lambda ctx, uid: names[uid - 1]
    dll.prism_registry_create.side_effect = lambda ctx, uid: uid
    dll.prism_backend_initialize.return_value = 0
    dll.prism_backend_get_features.return_value = REQUIRED
    dll.prism_backend_speak.return_value = 0
    return dll


if __name__ == '__main__':
    unittest.main()
