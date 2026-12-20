from __future__ import annotations
from contextlib import nullcontext
from pathlib import Path
import sys
import threading
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'companion'))
from speech import Queued, Request, Speech, Stop, pending_outputs


class SpeechTests(unittest.TestCase):
    def test_coalescing_keeps_timestamps_and_stop_supersedes_backlog(self) -> None:
        batch = [Request('a', 1, 0.9), Request(Queued('anuncio'), 2, 1.9),
                 Request('a', 3, 2.9), Request(Queued('anuncio'), 4, 3.9)]
        self.assertEqual(pending_outputs(batch), batch[2:])
        stop = Request(Stop('Fin'), 5, None)
        self.assertEqual(pending_outputs(batch + [stop]), [stop])

    def test_controller_loaded_before_tolk_on_single_worker(self) -> None:
        directory = Path('C:/fake/lector').resolve()
        calls: list[tuple[str, int]] = []
        ready = threading.Event()
        spoken = threading.Event()
        records: list[dict[str, object]] = []
        dll = Mock()

        def remember(name: str) -> None:
            calls.append((name, threading.get_ident()))

        def preload(path: str) -> Mock:
            self.assertEqual(path, str(directory/'nvdaControllerClient64.dll'))
            remember('controller')
            return Mock()

        def load() -> None:
            self.assertEqual(calls[0][0], 'controller')
            remember('load')

        def report(record: dict[str, object]) -> None:
            records.append(record)
            if record['event'] == 'reader':
                ready.set()
            if record['event'] == 'tolk_output':
                spoken.set()

        dll.Tolk_Load.side_effect = load
        dll.Tolk_DetectScreenReader.return_value = 'NVDA'
        dll.Tolk_Output.side_effect = lambda *_: (remember('output') or True)
        dll.Tolk_Unload.side_effect = lambda: remember('unload')
        with patch('speech.os.add_dll_directory', return_value=nullcontext()), patch('speech.ctypes.WinDLL', side_effect=preload), patch('speech.ctypes.CDLL', return_value=dll):
            speech = Speech(directory, report)
            try:
                self.assertTrue(ready.wait(2), records)
                speech.say('Cargar', read_perf=1.25)
                self.assertTrue(spoken.wait(2), records)
            finally:
                speech.close()
        self.assertEqual([name for name, _ in calls], ['controller', 'load', 'output', 'unload'])
        self.assertEqual(len({thread for _, thread in calls}), 1)
        self.assertNotEqual(calls[0][1], threading.get_ident())
        output = next(r for r in records if r['event'] == 'tolk_output')
        self.assertTrue(output['accepted'])
        self.assertEqual(output['read_perf'], 1.25)
        self.assertLessEqual(output['queued_perf'], output['tolk_start'])
        self.assertLessEqual(output['tolk_start'], output['tolk_end'])
        dll.Tolk_TrySAPI.assert_called_once_with(False)

    def test_missing_controller_is_explicit_error(self) -> None:
        records: list[dict[str, object]] = []
        with patch('speech.os.add_dll_directory', return_value=nullcontext()), patch('speech.ctypes.WinDLL', side_effect=OSError('controller missing')), patch('speech.ctypes.CDLL') as tolk:
            speech = Speech(Path('C:/fake'), records.append)
            speech.worker.join(timeout=2)
            self.assertFalse(speech.worker.is_alive())
            tolk.assert_not_called()
        self.assertEqual(records[-1]['event'], 'speech_error')
        self.assertIn('controller missing', str(records[-1]['error']))


if __name__ == '__main__':
    unittest.main()
