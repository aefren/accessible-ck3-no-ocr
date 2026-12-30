"""Reglas contra contratos locales: edición, aplicación y lectura nueva al reabrir."""
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'tools'), str(ROOT/'companion')]
from build_mod import GAME
from generation_cache import generate
from gui_source import parse
from protocol import Decoder
from rules_inventory import initialization
from setup_identities import load_families
from test_gui_diagnostics import GuiEvaluator
from window_state import WindowStack, WindowTransition

SESSION = '73916162-5080-4966-9f43-54b055a7f172'


class NativeActions(SimpleNamespace):
    """Las funciones GUI sin argumentos se invocan al evaluarse la propiedad."""
    def __getattribute__(self, name):
        member = super().__getattribute__(name)
        return member() if name in ('Prev', 'Next', 'ApplySettings', 'Hide') else member


def integer(value):
    if type(value) is int:
        return value
    if isinstance(value, str) and value.startswith('(int32)'):
        return int(value[7:])
    raise TypeError('Se requiere int32, no una cadena o vector.')


class RulesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = TemporaryDirectory()
        cls.manifest = generate(GAME, Path(cls.temp.name), SESSION, False)
        cls.source = (Path(cls.temp.name)/'gui/game_rules.gui').read_text(encoding='utf-8-sig')
        cls.blocks = {b.get('name'): b for b in parse(cls.source).descendants() if b.get('name')}
        cls.family = load_families(GAME)[0]

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def setUp(self):
        self.engine = GuiEvaluator()
        self.calls = []
        self.objects = {key: object() for key, _ in self.family.candidates}
        self.keys = list(self.objects)
        self.settings = {key: self.manifest['semantic_controls'][f'aac_rule_{key}']['settings'][0]
                         for key in self.keys}
        self.engine.values.update(aac_bookmarks_active='yes', aac_window='rules', aac_visible_rules='yes',
            aac_generation='gg', aac_revision='r', aac_rules_focus='summary')
        self.game = NativeActions(GetVisibleSettings=list(self.objects.values()), GetSelectedCategoryIndex=(0, 0),
            AccessNamedGameRule=lambda key: SimpleNamespace(GetRule=SimpleNamespace(Self=self.objects[key])),
            ApplySettings=lambda: self.calls.append('apply'), Hide=lambda: self.calls.append('hide'))
        self.engine.environment.update(JominiGameRules=self.game, IsHost=True,
            HasGameStartedForTheFirstTime=False, IsAltDown=False, IsCtrlDown=False, IsShiftDown=False,
            GetDataModelSize=len, IntToString=lambda value: str(integer(value)),
            GetString_CVector2i=lambda vector: f'{vector[0]},{vector[1]}', ObjectsEqual=lambda a,b:a is b,
            Add_int32=lambda a,b:integer(a)+integer(b), EqualTo_int32=lambda a,b:integer(a)==integer(b),
            LessThanOrEqualTo_int32=lambda a,b:integer(a)<=integer(b),
            Select_int32=lambda c,a,b:integer(a if c else b),
            Localize=lambda key:key, PdxGuiWidget=SimpleNamespace(GetIndexInDataModel=0))
        self.engine.environment['GameSetup'].ShouldShowTutorialPrompt = False
        self.decoder = Decoder(SESSION, {}, controls=self.manifest['semantic_controls'])
        self.row(0)

    def row(self, index):
        self.index = index
        self.key = self.keys[index]
        setting = SimpleNamespace(GetKey=self.settings[self.key], GetName='Valor '+self.settings[self.key],
            GetDescription='Descripción | con párrafo.\nOtra frase.', HasFlag=lambda flag:True)
        self.engine.environment['PdxGuiWidget'].GetIndexInDataModel = index
        self.engine.environment['GuiGameRule'] = NativeActions(
            GetRule=SimpleNamespace(Self=self.objects[self.key], GetName='Regla '+self.key), GetSetting=setting,
            Prev=lambda:self.change(-1), Next=lambda:self.change(1))

    def change(self, delta):
        options = self.manifest['semantic_controls'][f'aac_rule_{self.key}']['settings']
        current = options.index(self.settings[self.key])
        self.settings[self.key] = options[(current + delta) % len(options)]
        self.calls.append('next' if delta > 0 else 'previous')
        self.row(self.index)

    def execute(self, name, event='on_finish'):
        self.engine.run(self.blocks[name], event)

    def enabled(self, name):
        expression = self.blocks[name].get('enabled')
        return eval(expression[1:-1], {'__builtins__': {}}, self.engine.environment)

    def navigate(self, direction):
        self.assertTrue(self.enabled('aac_semantic_rules_'+direction))
        self.execute('aac_semantic_rules_'+direction, 'onclick')
        self.execute('aac_rules_move_'+direction)

    def scan(self):
        self.execute('aac_identity_begin_rules')
        for i in range(len(self.keys)):
            self.row(i)
            self.execute('aac_rules_prepare_row')
        for name in self.blocks:
            if name.startswith('aac_rules_checked_') and not name.endswith('_allowed'):
                self.execute(name)
        self.execute('aac_rules_local_complete')
        for i in range(len(self.keys)):
            self.engine.values['aac_identity_pending'] = ''
            self.row(i)
            self.execute('aac_identity_emit_rules')
        self.engine.values['aac_identity_pending'] = ''
        self.execute('aac_identity_end_rules')
        self.engine.values['aac_identity_pending'] = ''

    def publish(self):
        block = next(b for b in self.blocks['aac_rules_row_publisher'].children if b.kind == 'state')
        self.engine.run(block)
        command = self.engine.values.get('aac_bm_pending', '')
        self.assertTrue(command)
        items = self.decoder.feed(('Running console command: '+command).encode())
        self.assertEqual(self.decoder.errors, [])
        self.engine.values['aac_bm_pending'] = ''
        self.assertEqual(len(items), 1)
        return items[0]

    def prepare_row(self, index=0):
        self.scan()
        self.engine.values.update(aac_rules_focus='rows', aac_rules_cursor=str(index))
        self.row(index)

    def complete_local_map(self):
        for name in self.blocks:
            if name.startswith('aac_rules_checked_'):
                self.execute(name)
        self.execute('aac_rules_local_complete')

    def test_local_map_is_ready_before_any_identity_transport_acknowledgement(self):
        self.execute('aac_identity_begin_rules')
        initial_outbox = self.engine.values['aac_identity_pending']
        for i in reversed(range(len(self.keys))):
            self.row(i)
            self.execute('aac_rules_prepare_row')
            self.complete_local_map()
            if i:
                self.assertNotEqual(self.engine.values['aac_rules_ready'], 'yes')
        self.assertEqual(self.engine.values['aac_rules_ready'], 'yes')
        self.assertEqual(self.engine.values['aac_identity_pending'], initial_outbox)
        self.assertEqual(self.engine.values['aac_identity_phase'], 'row_0')
        self.engine.values['aac_rules_focus'] = 'rows'
        self.row(0)
        self.assertTrue(self.enabled('aac_semantic_rules_row_right'))
        self.assertEqual(self.publish().identity, 'aac_rule_difficulty')

    def test_late_invalidation_callbacks_ignore_stale_shared_flags(self):
        self.prepare_row()
        self.engine.values.update(aac_rules_invalid_row='yes', aac_rules_timed_out='yes')
        self.execute('aac_rules_stale_row')
        self.assertNotIn('aac_rules_timeout', self.blocks)
        self.assertEqual(self.engine.values['aac_rules_valid'], 'yes')
        self.assertEqual(self.engine.values['aac_rules_ready'], 'yes')
        self.assertTrue(self.enabled('aac_semantic_rules_row_right'))

    def test_reopen_three_times_cannot_reuse_completion_or_seen_flags(self):
        for generation in ('gg', 'gggg', 'gggggg'):
            self.engine.values['aac_generation'] = generation
            self.execute('aac_identity_begin_rules')
            self.assertEqual(self.engine.values['aac_rules_valid'], 'yes')
            self.complete_local_map()
            self.assertNotEqual(self.engine.values['aac_rules_ready'], 'yes')
            for i in range(len(self.keys)):
                self.row(i)
                self.execute('aac_rules_stale_row')
                self.execute('aac_rules_prepare_row')
                self.execute('aac_rules_prepare_row')  # Un callback repetido no duplica la fila.
            self.complete_local_map()
            self.assertEqual(self.engine.values['aac_rules_ready'], 'yes')
            self.assertEqual(self.engine.values['aac_rules_map_generation'], generation)
            self.assertEqual(self.engine.values['aac_rules_seen_difficulty'], generation)
            self.assertEqual(self.engine.values['aac_rules_valid'], 'yes')

    def test_local_map_rejects_changed_context_before_completion(self):
        self.execute('aac_identity_begin_rules')
        self.row(0)
        self.execute('aac_rules_prepare_row')
        self.game.GetSelectedCategoryIndex = (0, 1)
        for i in range(1, len(self.keys)):
            self.row(i)
            self.execute('aac_rules_prepare_row')
        self.complete_local_map()
        self.assertNotEqual(self.engine.values['aac_rules_ready'], 'yes')
        self.assertNotEqual(self.engine.values.get('aac_rules_row_generation_1'), 'gg')

    def test_second_definition_file_is_identified_read_and_editable(self):
        self.assertEqual(len(self.keys), 86)
        index = self.keys.index('empire_faith_gate')
        self.prepare_row(index)
        self.assertEqual(self.engine.values['aac_rules_ready'], 'yes')
        initial = self.publish()
        self.assertEqual(initial.identity, 'aac_rule_empire_faith_gate')
        self.assertEqual(set(self.manifest['semantic_controls'][initial.identity]['settings']),
                         {'empire_faith_gate_on', 'empire_faith_gate_off', 'empire_faith_gate_no_hof_exempt'})
        self.assertTrue(self.enabled('aac_semantic_rules_row_right'))
        self.execute('aac_semantic_rules_row_right', 'onclick')
        self.assertEqual(self.publish().rule.result, 'changed')

    def test_edit_apply_reopen_requires_new_generation_and_observes_match(self):
        self.prepare_row()
        initial = self.publish()
        self.assertTrue(self.enabled('aac_semantic_rules_row_right'))
        self.execute('aac_semantic_rules_row_right', 'onclick')
        self.assertFalse(self.enabled('aac_semantic_rules_row_right'))
        edited = self.publish()
        self.assertEqual(edited.rule.result, 'changed')
        self.assertEqual(edited.rule.before, initial.rule.setting)
        self.assertNotEqual(edited.rule.setting, initial.rule.setting)
        self.engine.values['aac_rules_focus'] = 'apply'
        self.assertTrue(self.enabled('aac_semantic_rules_apply_confirm'))
        self.execute('aac_semantic_rules_apply_confirm', 'onclick')
        self.assertEqual(self.calls, ['next', 'apply', 'hide'])
        expected = edited.rule.setting
        self.engine.values.update(aac_generation='gggg', aac_revision='r', aac_semantic_signature='')
        self.scan()
        self.row(0)
        reopened = self.publish()
        self.assertEqual(edited.rule.request, reopened.rule.request)
        self.assertEqual(reopened.rule.expected, expected)
        self.assertEqual(reopened.rule.result, 'match')
        self.assertIn('coincide', reopened.description)
        self.assertGreater(reopened.generation, edited.generation)

    def test_reopen_reports_mismatch_and_does_not_reapply(self):
        self.prepare_row()
        initial = self.publish()
        self.execute('aac_semantic_rules_row_right', 'onclick')
        self.publish()
        self.execute('aac_semantic_rules_apply_confirm', 'onclick')
        self.settings[self.keys[0]] = initial.rule.setting
        self.engine.values.update(aac_generation='gggg', aac_revision='r', aac_semantic_signature='')
        self.scan()
        self.row(0)
        result = self.publish()
        self.assertEqual(result.rule.result, 'mismatch')
        self.assertIn('no coincide', result.description)
        self.assertEqual(self.calls, ['next', 'apply', 'hide'])

    def test_same_native_rules_can_edit_apply_and_reopen_from_lobby(self):
        self.engine.values.pop('aac_bookmarks_active')
        self.engine.values['aac_lobby_active'] = 'yes'
        self.prepare_row()
        original = self.publish()
        self.assertTrue(self.enabled('aac_semantic_rules_row_right'))
        self.execute('aac_semantic_rules_row_right', 'onclick')
        changed = self.publish()
        self.assertNotEqual(original.value, changed.value)
        self.engine.values['aac_rules_focus'] = 'apply'
        self.assertTrue(self.enabled('aac_semantic_rules_apply_confirm'))
        self.execute('aac_semantic_rules_apply_confirm', 'onclick')
        self.engine.values.update(aac_generation='gggg', aac_revision='r', aac_semantic_signature='')
        self.scan()
        self.row(0)
        self.engine.values['aac_rules_focus'] = 'rows'
        self.assertEqual(self.publish().rule.result, 'match')
        self.assertEqual(self.calls, ['next', 'apply', 'hide'])

    def in_campaign(self):
        """Alt+R desde «Cambiar personaje»: nadie ha pasado por Nueva partida."""
        self.engine.values.pop('aac_bookmarks_active')
        self.engine.values['aac_lobby_active'] = 'yes'
        self.engine.environment['HasGameStartedForTheFirstTime'] = True

    def publish_control(self, key):
        self.engine.values['aac_bm_pending'] = ''
        widget = self.blocks[f'aac_control_rules_{key}_publisher']
        self.engine.values['aac_bm_transport_pulse'] = 'yes'
        if not eval(widget.get('visible')[1:-1], {'__builtins__': {}}, self.engine.environment):
            return None
        self.engine.run(next(b for b in widget.children if b.kind == 'state'))
        self.assertTrue(self.engine.values['aac_bm_pending'] or self.engine.values['aac_semantic_dirty'] == '')
        items = self.decoder.feed(('Running console command: ' + self.engine.values['aac_bm_pending']).encode())
        self.assertEqual(self.decoder.errors, [])
        self.engine.values['aac_bm_pending'] = ''
        return items[0] if items else None

    def test_rules_open_in_a_campaign_without_passing_through_new_game(self):
        """Sesión 3c576bff: la tabla de ajustes solo la llenaba Nueva partida; «empire_faith_gate_off» era desconocido y anulaba
        las 86 reglas."""
        self.in_campaign()
        self.assertFalse([name for name in self.engine.values if name.startswith(('aac_rules_key_', 'aac_rules_setting_'))])
        self.scan()
        for index in range(len(self.keys)):
            for setting in self.manifest['semantic_controls'][f'aac_rule_{self.keys[index]}']['settings']:
                self.settings[self.keys[index]] = setting
                self.row(index)
                self.execute('aac_rules_stale_row')
        self.assertEqual(self.engine.values['aac_rules_ready'], 'yes')
        index = self.keys.index('empire_faith_gate')
        self.engine.values.update(aac_rules_focus='rows', aac_rules_cursor=str(index))
        self.row(index)
        item = self.publish()
        self.assertEqual((item.name, item.value), ('Regla empire_faith_gate', 'Valor empire_faith_gate_off'))
        self.assertTrue(item.state.enabled)      # la voz no añade «No disponible» a cada regla
        self.assertEqual(item.actions, ())
        self.assertFalse(self.enabled('aac_semantic_rules_row_left'))
        self.assertFalse(self.enabled('aac_semantic_rules_row_right'))

    def test_changes_made_in_an_earlier_new_game_are_not_compared_with_the_campaign(self):
        self.in_campaign()
        for index in (0, 1):
            self.engine.values.update({f'aac_rules_{kind}_{self.keys[index]}': self.settings[self.keys[index]] + '_x'
                                       for kind in ('before', 'expected')})
            self.engine.values[f'aac_rules_request_{self.keys[index]}'] = 'r'
        self.engine.values['aac_rules_apply_generation'] = 'g'
        self.prepare_row()
        item = self.publish()
        self.assertEqual((item.rule.result, item.rule.before, item.rule.expected, item.rule.request), ('none', '', '', ''))
        self.assertNotIn('reabrir', item.description)

    def test_the_campaign_window_offers_only_close_and_escape_works_everywhere(self):
        self.prepare_row()
        self.assertFalse(self.enabled('aac_semantic_rules_close_close_window'))      # editando compite con Aplicar
        self.in_campaign()
        for focus in ('summary', 'rows', 'close'):
            self.engine.values['aac_rules_focus'] = focus
            self.assertTrue(self.enabled('aac_semantic_rules_close_close_window'), focus)
            self.assertEqual(bool(self.enabled('aac_semantic_rules_close_confirm')), focus == 'close')
        self.engine.values['aac_visible_rules_preset'] = 'yes'
        self.assertFalse(self.enabled('aac_semantic_rules_close_close_window'))
        self.engine.values.pop('aac_visible_rules_preset')
        last = len(self.keys) - 1
        self.engine.values.update(aac_rules_focus='rows', aac_rules_cursor=str(last))
        self.row(last)
        self.publish()
        self.navigate('down')
        self.assertEqual(self.engine.values['aac_rules_focus'], 'close')
        self.execute('aac_semantic_rules_up', 'onclick')
        self.assertEqual((self.engine.values['aac_rules_focus'], self.engine.values['aac_rules_cursor']), ('rows', str(last)))
        self.engine.values['aac_rules_focus'] = 'apply'
        self.assertIsNone(self.publish_control('apply'))
        self.assertFalse(self.enabled('aac_semantic_rules_apply_confirm'))

    def test_the_summary_is_read_once_and_says_whether_rules_can_change(self):
        for started in (False, True):
            if started:
                self.in_campaign()
                self.engine.values.update(aac_generation='gggg', aac_revision='r', aac_rules_focus='', aac_rules_saved='')
            self.engine.values['aac_rules_focus'] = 'summary'
            text = self.publish_control('summary').description
            self.assertEqual('no se pueden cambiar' in text, started)
            self.assertEqual('Aplicar' in text, not started)
            self.scan()
            self.assertEqual(self.engine.values['aac_rules_ready'], 'yes')
            self.assertIsNone(self.publish_control('summary'))

    def test_apply_same_generation_cannot_claim_reopen(self):
        self.prepare_row()
        self.execute('aac_semantic_rules_row_right', 'onclick')
        self.publish()
        self.execute('aac_semantic_rules_apply_confirm', 'onclick')
        self.engine.values['aac_semantic_signature'] = ''
        self.assertNotIn(self.publish().rule.result, ('match', 'mismatch'))

    def test_native_disabled_modifiers_background_category_and_stale_object_block_actions(self):
        self.prepare_row()
        self.publish()
        for field in ('IsAltDown', 'IsCtrlDown', 'IsShiftDown', 'HasGameStartedForTheFirstTime'):
            with self.subTest(field=field):
                self.engine.environment[field] = True
                self.assertFalse(self.enabled('aac_semantic_rules_row_right'))
                self.engine.environment[field] = False
        self.engine.environment['IsHost'] = False
        self.assertFalse(self.enabled('aac_semantic_rules_row_right'))
        self.engine.environment['IsHost'] = True
        self.game.GetSelectedCategoryIndex = (0, 1)
        self.assertFalse(self.enabled('aac_semantic_rules_row_right'))
        self.game.GetSelectedCategoryIndex = (0, 0)
        self.engine.values['aac_visible_rules_preset'] = 'yes'
        self.assertFalse(self.enabled('aac_semantic_rules_row_right'))
        self.engine.values.pop('aac_visible_rules_preset')
        self.engine.environment['GuiGameRule'].GetRule.Self = object()
        self.assertFalse(self.enabled('aac_semantic_rules_row_right'))

    def test_navigation_edges_and_focus_restore_by_identity_after_reorder(self):
        self.prepare_row()
        self.publish()
        self.navigate('down')
        self.assertEqual(self.engine.values['aac_rules_saved'], self.keys[1])
        saved = self.keys[1]
        self.keys[1], self.keys[5] = self.keys[5], self.keys[1]
        self.game.GetVisibleSettings = [self.objects[k] for k in self.keys]
        self.engine.values['aac_generation'] = 'gggg'
        self.scan()
        self.assertEqual(self.engine.values['aac_rules_cursor'], '5')
        self.assertEqual(self.engine.values['aac_rules_saved'], saved)
        self.row(5)
        self.assertEqual(self.publish().identity, 'aac_rule_'+saved)
        self.engine.values['aac_rules_cursor'] = str(len(self.keys)-1)
        self.row(len(self.keys)-1)
        self.navigate('down')
        self.assertEqual(self.engine.values['aac_rules_focus'], 'apply')

    def test_fragmented_protocol_rejects_unknown_and_contradictory_values(self):
        self.prepare_row()
        item = self.publish()
        self.engine.values['aac_semantic_signature'] = ''
        block = next(b for b in self.blocks['aac_rules_row_publisher'].children if b.kind == 'state')
        self.engine.run(block)
        wire = ('Running console command: '+self.engine.values['aac_bm_pending']).encode()
        for split in (1, 35, len(wire)//2, len(wire)-1):
            d = Decoder(SESSION, {}, controls=self.manifest['semantic_controls'])
            self.assertEqual(len(d.feed(wire[:split]) + d.feed(wire[split:])), 1)
            self.assertFalse(d.errors)
        for bad in (wire.replace(b'|AAC_RULE|'+item.rule.setting.encode(), b'|AAC_RULE|unknown'),
                    wire.replace(b'|none|', b'|match|')):
            d = Decoder(SESSION, {}, controls=self.manifest['semantic_controls'])
            self.assertEqual(d.feed(bad), [])
            self.assertTrue(d.errors)
        stack = WindowStack(SESSION, self.manifest['windows'])
        stack.apply(WindowTransition(SESSION, item.generation+2, 1, ('bookmarks', 'rules')))
        self.assertFalse(stack.accepts(item.session, item.window, item.generation, item.revision))

    def test_incomplete_duplicate_empty_inventory_and_context_change(self):
        self.execute('aac_identity_begin_rules')
        self.assertNotEqual(self.engine.values['aac_rules_ready'], 'yes')
        self.keys[1] = self.keys[0]
        self.scan()
        self.assertEqual(self.engine.values['aac_rules_valid'], 'error')
        self.assertNotEqual(self.engine.values['aac_rules_ready'], 'yes')
        self.engine.values['aac_generation'] = 'ggg'
        self.keys = []
        self.game.GetVisibleSettings = []
        self.scan()
        self.assertEqual(self.engine.values['aac_identity_count'], '0')
        self.assertNotEqual(self.engine.values['aac_rules_ready'], 'yes')

    def test_new_setup_clears_all_comparison_state(self):
        self.engine.values.update(aac_rules_expected_difficulty='hard_difficulty',
                                  aac_rules_request_difficulty='r', aac_rules_saved='difficulty')
        tree = parse('widget = { '+initialization(self.family)+' }')
        self.engine.run(tree.children[0], 'on_start')
        self.assertEqual(self.engine.values['aac_rules_expected_difficulty'], '')
        self.assertEqual(self.engine.values['aac_rules_request_difficulty'], '')
        self.assertEqual(self.engine.values['aac_rules_saved'], '')

    def test_multiple_edits_are_checked_independently_after_one_apply(self):
        self.prepare_row()
        changed = {}
        for index in (0, 1):
            self.row(index)
            self.engine.values.update(aac_rules_cursor=str(index), aac_semantic_signature='')
            self.publish()
            self.execute('aac_semantic_rules_row_right', 'onclick')
            changed[self.key] = self.publish().rule.setting
        self.engine.values['aac_rules_focus'] = 'apply'
        self.execute('aac_semantic_rules_apply_confirm', 'onclick')
        self.engine.values.update(aac_generation='gggg', aac_revision='r')
        self.scan()
        for index in (0, 1):
            self.row(index)
            self.engine.values.update(aac_rules_cursor=str(index), aac_semantic_signature='')
            item = self.publish()
            self.assertEqual(item.rule.expected, changed[self.key])
            self.assertEqual(item.rule.result, 'match')
        self.assertEqual(self.calls.count('apply'), 1)

    def test_unchanged_callback_is_not_announced_as_changed(self):
        self.prepare_row()
        self.publish()
        self.engine.environment['GuiGameRule'].Next = lambda:self.calls.append('next')
        self.execute('aac_semantic_rules_row_right', 'onclick')
        result = self.publish()
        self.assertEqual(result.rule.result, 'unchanged')
        self.assertIn('no cambió', result.description)

    def test_missing_identity_restores_first_visible_rule_and_reports_it(self):
        self.prepare_row()
        self.publish()
        self.keys = self.keys[1:]
        self.game.GetVisibleSettings = [self.objects[k] for k in self.keys]
        self.engine.values.update(aac_generation='gggg', aac_revision='r')
        self.scan()
        self.row(0)
        result = self.publish()
        self.assertEqual(result.identity, 'aac_rule_'+self.keys[0])
        self.assertIn('anterior ya no está visible', result.description)

    def test_unknown_setting_and_incomplete_map_disable_editing_without_hiding_close(self):
        self.prepare_row()
        self.publish()
        self.engine.environment['GuiGameRule'].GetSetting.GetKey = 'foreign_setting'
        self.assertFalse(self.enabled('aac_semantic_rules_row_right'))
        self.execute('aac_rules_stale_row')
        self.assertEqual(self.engine.values['aac_rules_valid'], 'error')
        self.engine.values['aac_rules_focus'] = 'close'
        self.assertTrue(self.enabled('aac_semantic_rules_close_confirm'))
        self.engine.values.update(aac_generation='gggg', aac_rules_focus='rows')
        self.execute('aac_identity_begin_rules')
        self.assertNotEqual(self.engine.values['aac_rules_ready'], 'yes')
        self.assertEqual(self.engine.values['aac_rules_valid'], 'yes')
        self.assertFalse(self.enabled('aac_semantic_rules_row_right'))

    def test_publisher_stays_quiet_without_a_change_and_revalidates_late_callback(self):
        self.prepare_row()
        self.publish()
        block = next(b for b in self.blocks['aac_rules_row_publisher'].children if b.kind == 'state')
        self.engine.run(block)
        self.assertEqual(self.engine.values['aac_bm_pending'], '')
        self.engine.values['aac_semantic_signature'] = ''
        self.engine.values['aac_visible_rules_preset'] = 'yes'
        self.engine.run(block)
        self.assertEqual(self.engine.values['aac_bm_pending'], '')

    def test_one_receiver_and_deferred_move_do_not_cascade_into_next_row(self):
        for shortcut in ('_up', '_down'):
            receivers = [b for b in parse(self.source).descendants()
                         if any(p.key == 'shortcut' and p.value == shortcut for p in b.properties)]
            self.assertEqual(sum(self.enabled(b.get('name')) for b in receivers), 1)
            self.assertEqual(len([b for b in receivers if b.get('name') == 'aac_semantic_rules'+shortcut]), 1)
        self.prepare_row()
        self.publish()
        self.execute('aac_semantic_rules_down', 'onclick')
        self.assertEqual(self.engine.values['aac_rules_cursor'], '0')
        self.assertFalse(self.enabled('aac_semantic_rules_down'))
        self.execute('aac_rules_move_down')
        self.assertEqual(self.engine.values['aac_rules_cursor'], '1')
        self.row(1)
        self.execute('aac_rules_move_down')
        self.assertEqual(self.engine.values['aac_rules_cursor'], '1')


if __name__ == '__main__':
    unittest.main()
