from __future__ import annotations
from contextlib import nullcontext
from pathlib import Path
import sys
import threading
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'companion'))
import speech
from speech import Speech

NVDA = (b'NVDA', speech.IS_SCREEN_READER | speech.SUPPORTS_BRAILLE | speech.SUPPORTS_STOP)
ZDSR = (b'ZDSR', speech.IS_SCREEN_READER | speech.SUPPORTS_BRAILLE | speech.SUPPORTS_STOP)
SAPI = (b'SAPI', speech.SUPPORTS_STOP)
BRAILLE_FAILURE = 9         # PRISM_ERROR_INTERNAL: ZDSR sin línea braille
NOT_AVAILABLE = 16          # PRISM_ERROR_BACKEND_NOT_AVAILABLE


class Function:
    """Función de la DLL falsa: acepta argtypes/restype como las de ctypes."""

    def __init__(self, body) -> None:
        self.body = body

    def __call__(self, *arguments):
        return self.body(*arguments)


class FakePrism:
    """prism.dll de prueba: create_best entrega los lectores de `readers` en orden (None, ninguno)."""

    def __init__(self, *readers, speak_results=(), braille_result=0) -> None:
        self.readers = list(readers)
        self.speak_results = list(speak_results)
        self.braille_result = braille_result
        self.calls: list[tuple[str, object, int]] = []
        self.live: dict[int, tuple[bytes, int]] = {}
        self.next_handle = 100

        def record(name, value=None):
            self.calls.append((name, value, threading.get_ident()))

        def create_best(context):
            record('create_best')
            reader = self.readers.pop(0) if len(self.readers) > 1 else (self.readers[0] if self.readers else None)
            if reader is None:
                return None
            self.next_handle += 1
            self.live[self.next_handle] = reader
            return self.next_handle

        def speak(handle, text, interrupt):
            record('speak', (self.live[handle][0], text, interrupt))
            return self.speak_results.pop(0) if self.speak_results else 0

        def braille(handle, text):
            record('braille', (self.live[handle][0], text))
            return self.braille_result

        def free(handle):
            record('free', self.live.pop(handle)[0])

        def init(config):
            record('init')
            return 7

        functions = dict(
            prism_version_string=lambda: b'0.18.4', prism_config_init=lambda: speech.PrismConfig(version=4),
            prism_init=init, prism_shutdown=lambda context: record('shutdown'),
            prism_registry_create_best=create_best, prism_backend_free=free,
            prism_backend_name=lambda handle: self.live[handle][0],
            prism_backend_get_features=lambda handle: self.live[handle][1],
            prism_backend_initialize=lambda handle: speech.PRISM_ERROR_ALREADY_INITIALIZED,
            prism_backend_speak=speak, prism_backend_braille=braille,
            prism_backend_stop=lambda handle: (record('stop', self.live[handle][0]) or 0),
            prism_error_string=lambda code: f'error {code}'.encode())
        for name, body in functions.items():
            setattr(self, name, Function(body))

    def names(self) -> list[str]:
        return [name for name, _, _ in self.calls]


def run_speech(dll: FakePrism, *requests, directory: Path = Path('C:/fake/lector')) -> list[dict[str, object]]:
    """Arranca la compañera de voz con la DLL falsa, dice las peticiones y la cierra."""
    records: list[dict[str, object]] = []
    ready, done = threading.Event(), threading.Event()
    expected = len(requests)

    def report(record: dict[str, object]) -> None:
        records.append(record)
        if record['event'] == 'reader' and not ready.is_set():
            ready.set()
        if record['event'] in ('tolk_output', 'tolk_silence') and \
                sum(r['event'] in ('tolk_output', 'tolk_silence') for r in records) == expected:
            done.set()

    loaded = []
    with patch('speech.os.add_dll_directory', return_value=nullcontext()), \
            patch('speech.ctypes.CDLL', side_effect=lambda path: loaded.append(path) or dll):
        voice = Speech(directory, report)
        try:
            assert ready.wait(2), records
            for text, interrupt in requests:
                voice.say(text, interrupt=interrupt) if text else voice.silence()
                # Una petición por tanda: la navegación reemplazaría a la anterior aún no dicha.
                count = len(records)
                for _ in range(200):
                    if any(r['event'] in ('tolk_output', 'tolk_silence') for r in records[count:]):
                        break
                    threading.Event().wait(0.01)
            assert done.wait(2) or not expected, records
        finally:
            voice.close()
    assert loaded == [str(directory/'prism.dll')], loaded
    return records


class SpeechTests(unittest.TestCase):
    def test_prism_is_loaded_used_and_released_on_one_worker(self) -> None:
        dll = FakePrism(NVDA)
        records = run_speech(dll, ('Cargar', True))
        self.assertEqual(dll.names(), ['init', 'create_best', 'speak', 'braille', 'free', 'shutdown'])
        threads = {thread for _, _, thread in dll.calls}
        self.assertEqual(len(threads), 1)
        self.assertNotEqual(next(iter(threads)), threading.get_ident())
        self.assertIn(('speak', (b'NVDA', 'Cargar'.encode(), True)), [(n, v) for n, v, _ in dll.calls])
        loaded = next(r for r in records if r['event'] == 'speech_library_loaded')
        self.assertEqual(loaded['version'], '0.18.4')
        self.assertEqual(next(r for r in records if r['event'] == 'reader')['name'], 'NVDA')
        output = next(r for r in records if r['event'] == 'tolk_output')
        self.assertEqual((output['accepted'], output['backend'], output['text']), (True, 'NVDA', 'Cargar'))

    def test_text_is_sent_as_utf8(self) -> None:
        dll = FakePrism(ZDSR)
        run_speech(dll, ('Wyjdź do menu głównego', True))
        self.assertIn(('speak', (b'ZDSR', 'Wyjdź do menu głównego'.encode('utf-8'), True)), [(n, v) for n, v, _ in dll.calls])

    def test_braille_failure_of_zdsr_does_not_reject_or_cut_speech(self) -> None:
        # ZDSR sin línea braille: Braille() falla siempre; antes, con prism_backend_output, el fallo
        # se tomaba por un lector caído y se cortaba la voz (Axel Pong, BG3Access).
        dll = FakePrism(ZDSR, braille_result=BRAILLE_FAILURE)
        records = run_speech(dll, ('Kontynuuj', True), ('Nowa gra', True))
        self.assertEqual(dll.names(), ['init', 'create_best', 'speak', 'braille', 'speak', 'braille', 'free', 'shutdown'])
        self.assertNotIn('stop', dll.names())
        self.assertTrue(all(r['accepted'] for r in records if r['event'] == 'tolk_output'))
        self.assertFalse(any(r['event'] == 'speech_rejected' for r in records))

    def test_a_speech_engine_does_not_replace_the_screen_reader(self) -> None:
        dll = FakePrism(SAPI)
        records = run_speech(dll, ('Cargar', True))
        self.assertNotIn('speak', dll.names())
        self.assertIn(('free', b'SAPI'), [(n, v) for n, v, _ in dll.calls])
        self.assertIsNone(next(r for r in records if r['event'] == 'reader')['name'])
        self.assertTrue(any(r['event'] == 'reader_unavailable' for r in records))
        output = next(r for r in records if r['event'] == 'tolk_output')
        self.assertEqual((output['accepted'], output['backend']), (False, None))

    def test_a_reader_started_after_the_game_is_found_on_the_next_announcement(self) -> None:
        dll = FakePrism(None, NVDA)
        records = run_speech(dll, ('Cargar', True))
        self.assertEqual([r['name'] for r in records if r['event'] == 'reader'], [None, 'NVDA'])
        self.assertTrue(next(r for r in records if r['event'] == 'tolk_output')['accepted'])

    def test_a_reader_that_stops_answering_is_released_and_searched_again(self) -> None:
        # El jugador cierra ZDSR y abre NVDA con el juego en marcha.
        dll = FakePrism(ZDSR, NVDA, speak_results=[NOT_AVAILABLE])
        records = run_speech(dll, ('Cargar', True))
        self.assertEqual(dll.names(), ['init', 'create_best', 'speak', 'free', 'create_best', 'speak', 'braille', 'free', 'shutdown'])
        rejected = next(r for r in records if r['event'] == 'speech_rejected')
        self.assertEqual((rejected['reader'], rejected['error']), ('ZDSR', f'error {NOT_AVAILABLE}'))
        output = next(r for r in records if r['event'] == 'tolk_output')
        self.assertEqual((output['accepted'], output['backend']), (True, 'NVDA'))
        self.assertEqual([r['name'] for r in records if r['event'] == 'reader'], ['ZDSR', 'NVDA'])

    def test_silence_stops_the_reader(self) -> None:
        dll = FakePrism(NVDA)
        records = run_speech(dll, ('', True))
        self.assertIn(('stop', b'NVDA'), [(n, v) for n, v, _ in dll.calls])
        self.assertTrue(next(r for r in records if r['event'] == 'tolk_silence')['accepted'])

    def test_missing_library_is_explicit_error(self) -> None:
        records: list[dict[str, object]] = []
        with patch('speech.os.add_dll_directory', return_value=nullcontext()), \
                patch('speech.ctypes.CDLL', side_effect=OSError('prism missing')):
            voice = Speech(Path('C:/fake'), records.append)
            voice.worker.join(timeout=2)
            self.assertFalse(voice.worker.is_alive())
        self.assertEqual(records[-1]['event'], 'speech_error')
        self.assertIn('prism missing', str(records[-1]['error']))

    def test_prism_signatures_match_the_shipped_library(self) -> None:
        # La DLL real del mod exporta todas las funciones declaradas.
        import ctypes
        path = Path(__file__).resolve().parents[1]/'mod'/speech.LIBRARY
        dll = ctypes.CDLL(str(path))
        speech.declare(dll)
        self.assertTrue(dll.prism_version_string().startswith(b'0.18.'))


if __name__ == '__main__':
    unittest.main()
