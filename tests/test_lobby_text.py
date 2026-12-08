"""Reproducción de los textos nativos rechazados en la sesión del jugador."""
from pathlib import Path
import json
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'companion')]
from collection_model import _clean_description
from control_model import parse_control


class LobbyTextTests(unittest.TestCase):
    def test_qazwin_advantage_description_and_entire_session_decode(self):
        fixture = json.loads((ROOT / 'tests/fixtures/lobby-text-44a94cd5.json').read_text(encoding='utf-8'))
        self.assertEqual(len(fixture['frames']), 77)
        recovered = []
        for frame in fixture['frames']:
            parts = frame.split('|', 13)
            dynamic = parts[4].startswith('aac_lobby_character/')
            identity = parts[4].rsplit('/', 1)[0] if dynamic else parts[4]
            contract = {identity: dict(window=parts[1], section=parts[5], role=parts[6],
                actions=parts[12].split(',') if parts[12] else [],
                source='game/gui/multiplayer_lobby.gui', dynamic_character_id=dynamic)}
            item = parse_control(frame.encode(), fixture['session'], contract)
            if parts[4] == 'aac_lobby_character/c_qazwin/trait_descriptions/13641':
                recovered.append(item.value)
        self.assertEqual(len(recovered), 1)
        for effect in ('Ventaja en desierto: +2', 'Ventaja en tierras áridas: +2',
                       'vasallo refinado: -10'):
            self.assertIn(effect, recovered[0])
        self.assertNotIn('Ventaja. Ventaja', recovered[0])
        self.assertNotIn('\x16', recovered[0])
        self.assertEqual(_clean_description('\x16advantage_icon!\x15N -2\x15!'), 'Ventaja. -2')
        self.assertEqual(_clean_description('Ventaja en desierto:\n\x16advantage_icon!+2'),
                         'Ventaja en desierto:\n Ventaja. +2')
        self.assertIn('Ventaja. +2', _clean_description('Desventaja en desierto: \x16advantage_icon!+2'))
        # 0.10.4: un icono sin nombre en el catálogo se dice con su clave.
        self.assertEqual(_clean_description('\x16unknown_icon!'), 'Unknown.')

    def test_nanzhao_native_descriptions_preserve_effects_without_duplicate_icons(self):
        fixture = json.loads((ROOT / 'tests/fixtures/lobby-text-77e73d08.json').read_text(encoding='utf-8'))
        self.assertEqual(len(fixture['frames']), 116)
        values = []
        for frame in fixture['frames']:
            parts = frame.split('|', 13)
            dynamic = parts[4].startswith('aac_lobby_character/')
            identity = parts[4].rsplit('/', 1)[0] if dynamic else parts[4]
            contract = {identity: dict(window=parts[1], section=parts[5], role=parts[6],
                actions=parts[12].split(',') if parts[12] else [],
                source='game/gui/multiplayer_lobby.gui', dynamic_character_id=dynamic)}
            values.append(parse_control(frame.encode(), fixture['session'], contract).value)
        descriptions = [value for value in values if 'Méng' in value and 'Moderado.' in value]
        self.assertEqual(len(descriptions), 5)
        for value in descriptions:
            for expected in ('Administración: +2', 'vasallo refinado: -10', 'vasallo refinado: -15'):
                self.assertIn(expected, value)
            self.assertNotIn('Administración: Administración', value)
            self.assertNotIn('refinadoRefinado', value)

    def test_african_characters_tooltips_and_inheritance_all_decode(self):
        fixture = json.loads((ROOT / 'tests/fixtures/lobby-text-f77994eb.json').read_text(encoding='utf-8'))
        items = []
        for frame in fixture['frames']:
            parts = frame.split('|', 13)
            contract = {parts[4].rsplit('/', 1)[0]: dict(window=parts[1], section=parts[5], role='text',
                actions=[], source='game/gui/multiplayer_lobby.gui', dynamic_character_id=True)}
            items.append(parse_control(frame.encode(), fixture['session'], contract))
        self.assertEqual(len(items), 147)
        inheritance = next(i.value for i in items if '/inheritance/14172' in i.identity)
        self.assertIn('Ducado de Axum', inheritance)
        self.assertIn('3 títulos más', inheritance)
        for person, expected in (('14172', 'Realización espiritual'),
                                 ('16352', 'Influencia'), ('14173', 'Tiempo')):
            descriptions = [i.value for i in items if i.identity.endswith('/' + person)]
            self.assertTrue(any(expected.casefold() in text.casefold() for text in descriptions), person)
        summary = next(i.value for i in items if '/tooltip/12003' in i.identity)
        self.assertIn('Orientación sexual: Bisexual', summary)
        self.assertIn('Género: masculino', summary)
        self.assertTrue(all('\x15' not in i.value and '\x16' not in i.value for i in items))
        self.assertEqual(_clean_description('\x15UNKNOWN; 3 títulos más'), '3 títulos más')

    def test_steppe_traits_and_general_tooltips_preserve_tenets_gold_and_virtue(self):
        fixture = json.loads((ROOT / 'tests/fixtures/lobby-text-53594273.json').read_text(encoding='utf-8'))
        items = []
        for frame in fixture['frames']:
            parts = frame.split('|', 13)
            contract = {parts[4].rsplit('/', 1)[0]: dict(window=parts[1], section=parts[5], role='text',
                actions=[], source='game/gui/multiplayer_lobby.gui', dynamic_character_id=True)}
            items.append(parse_control(frame.encode(), fixture['session'], contract))
        self.assertEqual(len(items), 129)
        temperate = next(i.value for i in items if '/trait_descriptions/16409' in i.identity)
        self.assertIn('Moderado.', temperate)
        self.assertIn('Pusilánime.', temperate)
        self.assertIn('Belicismo', temperate)
        self.assertIn('90', temperate)
        self.assertIn('-50%', temperate)
        self.assertIn('Khinialon no disfruta en absoluto', temperate)
        gold = next(i.value for i in items if '/trait_descriptions/15411' in i.identity)
        self.assertIn('Oro', gold)
        virtue = next(i.value for i in items if '/card_tooltip/13439' in i.identity)
        self.assertIn('Virtuoso', virtue)
        self.assertIn('Gran cacica Sarica', virtue)
        self.assertTrue(all('\x15' not in i.value and '\x16' not in i.value for i in items))
        # 0.10.4: enlaces raros o desconocidos se leen por su etiqueta; los iconos sin nombre, por su clave.
        for odd, label in (('\x15ONCLICK:TENET, bad', 'bad'), ('\x15TOOLTIP:TENET,tenet-bad Dogma', 'Dogma'),
                           ('\x15TOOLTIP:UNKNOWN,tenet_warmonger Dogma', 'Dogma'), ('\x16unknown_icon!', 'Unknown.')):
            with self.subTest(odd=odd):
                self.assertEqual(_clean_description(odd), label)

    def test_real_personality_descriptions_keep_effects_and_context(self):
        fixture = json.loads((ROOT / 'tests/fixtures/lobby-text-6c1fedfd.json').read_text(encoding='utf-8'))
        items = []
        for frame in fixture['frames']:
            parts = frame.split('|', 13)
            contract = {parts[4].rsplit('/', 1)[0]: dict(window=parts[1], section=parts[5], role='text',
                actions=[], source='game/gui/multiplayer_lobby.gui', dynamic_character_id=True)}
            items.append(parse_control(frame.encode(), fixture['session'], contract))
        self.assertEqual(len(items), 60)
        descriptions = [i for i in items if '/trait_descriptions/' in i.identity]
        self.assertEqual(len(descriptions), 5)
        causantin = next(i.value for i in descriptions if i.identity.endswith('/15162'))
        rhodri = next(i.value for i in descriptions if i.identity.endswith('/12538'))
        for text in ('Arbitrario.', 'Revanchista.', 'Paranoico.', '-50%', '+100%',
                     'insularistas', 'Pecaminoso', '40', 'Causantín ve enemigos en cada sombra.'):
            self.assertIn(text, causantin)
        for text in ('Diligente.', 'Ambicioso.', 'Impaciente.', 'Pérdida de estrés',
                     '-50%', 'provinciano', 'cazador de gloria', 'refinado',
                     '+20%', 'Rhodri no rehúye el trabajo duro.'):
            self.assertIn(text, rhodri)
        self.assertTrue(all('\x15' not in i.value and '\x16' not in i.value for i in items))
        # 0.10.4: los argumentos de un enlace no se leen nunca; un formato desconocido tampoco se ve en pantalla.
        for odd, label in (('\x15TOOLTIP:GAME_TRAIT,lazy,-1 Vago', 'Vago'),
                           ('\x15TOOLTIP:GAME_TRAIT,lazy,4294967296 Vago', 'Vago'),
                           ('\x15TOOLTIP:RITE,-1 insular', 'insular'), ('\x15TOOLTIP:UNKNOWN,x texto', 'texto'),
                           ('\x15unobserved_value +10', '+10'), ('\x16unknown_icon!', 'Unknown.')):
            with self.subTest(odd=odd):
                self.assertEqual(_clean_description(odd), label)

    def test_haraldr_session_location_links_keep_native_province_name(self):
        fixture = json.loads((ROOT / 'tests/fixtures/lobby-text-4c6ef817.json').read_text(encoding='utf-8'))
        items = []
        for frame in fixture['frames']:
            parts = frame.split('|', 13)
            contract = {parts[4].rsplit('/', 1)[0]: dict(window=parts[1], section=parts[5], role='text',
                actions=[], source='game/gui/multiplayer_lobby.gui', dynamic_character_id=True)}
            items.append(parse_control(frame.encode(), fixture['session'], contract))
        tooltip = next(i.value for i in items if '/card_tooltip/' in i.identity)
        self.assertIn('Þrándheimr', tooltip)
        self.assertIn('Hardrada', tooltip)
        self.assertNotIn('PROVINCE', tooltip)
        for odd in ('\x15ONCLICK:PROVINCE,abc texto', '\x15TOOLTIP:PROVINCE,0 texto'):
            self.assertEqual(_clean_description(odd), 'texto')

    def test_all_native_card_frames_preserve_labels_and_decode(self):
        fixture = json.loads((ROOT / 'tests/fixtures/lobby-text-06b84385.json').read_text(encoding='utf-8'))
        items = []
        for frame in fixture['frames']:
            parts = frame.split('|', 13)
            contract = {parts[4].rsplit('/', 1)[0]: dict(window=parts[1], section=parts[5], role='text',
                actions=[], source='game/gui/multiplayer_lobby.gui', dynamic_character_id=True)}
            items.append(parse_control(frame.encode(), fixture['session'], contract))
        self.assertEqual(len(items), 28)
        cultures = [i.value for i in items if '/culture/' in i.identity]
        self.assertEqual(cultures, ['anglosajona', 'anglosajona'])
        tooltip = next(i.value for i in items if '/tooltip/' in i.identity)
        self.assertIn('Reina Ældgyth de Inglaterra', tooltip)
        self.assertIn('Earldom de Northamptonshire', tooltip)
        self.assertNotIn('ONCLICK', tooltip)
        self.assertNotIn('TOOLTIP', tooltip)
        self.assertTrue(all('\x15' not in i.value for i in items))

    def test_unknown_and_malformed_links_read_their_label(self):
        # 0.10.4 (sesión 235bb3c9, personajes de «A Never-Waning Moon»): TOOLTIP:GLOSSARY y «G;» dejaban sin leer la
        # descripción entera. Un enlace es metadato delante de la etiqueta visible, sea cual sea su tipo o argumento.
        for odd, label in (('\x15ONCLICK:CHARACTER,abc Harold', 'Harold'), ('\x15TOOLTIP:CULTURE,-1 anglosajona', 'anglosajona'),
                           ('\x15TOOLTIP:UNKNOWN,231 texto', 'texto'), ('\x15ONCLICK:CHARACTER,0 Harold', 'Harold'),
                           ('\x15Lmore texto', 'texto'),
                           ('el \x15TOOLTIP:GLOSSARY,KAMPAKU_GLOSS \x15G; Kampaku\x15!\x15! de Japón', 'el Kampaku de Japón')):
            with self.subTest(odd=odd):
                self.assertEqual(_clean_description(odd), label)
        # Lo que el motor no resolvió sigue siendo un error.
        with self.assertRaises(ValueError):
            _clean_description('[Character.GetName]')

    def test_native_trait_skill_icons_preserve_effects_and_amounts(self):
        self.assertEqual(_clean_description('\x16skill_martial_icon! Marcial: \x15P +2\x15!\n\nDescripción.'),
                         'Marcial: +2\n\nDescripción.')
