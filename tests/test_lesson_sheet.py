"""0.6.9: lecciones del tutorial (tutorial_window, AACLC1) y nombre legible de los consejos reactivos (alertas «?»)."""
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'companion'), str(ROOT / 'tests')]
from build_mod import GAME  # noqa: E402
import campaign_sheets  # noqa: E402
import lesson_sheet as ls  # noqa: E402
import reactive_advice  # noqa: E402
import suggestions_panel  # noqa: E402
import gui_text  # noqa: E402
import tutorial_hints  # noqa: E402
from gui_source import parse  # noqa: E402
from sheet_engine import key_bindings  # noqa: E402
from sheet_harness import Obj, SheetHarness  # noqa: E402
from test_main_tab_sheets import environment, harness  # noqa: E402

GUI = GAME / 'game/gui'
BINDINGS = key_bindings((GUI / 'shortcuts.shortcuts').read_text(encoding='utf-8-sig'))
LOC = {'TUTORIAL_STEP_INSTRUCTIONS': 'Para continuar:', 'tutorial_lesson_button_read_later': 'Leer más tarde'}


class Lesson(Obj):
    """El contexto Tutorial: una lección de cinco pasos con transiciones, que se registran al pulsarlas."""

    def __init__(self, log):
        super().__init__(ShouldBeVisible=True, GetStepName='Ritos, fes y religiones', GetStepHeaderInfo='1/5',
                         GetStepKey='lesson_faith_open',
                         GetStepText='Todos los personajes creen en un rito.', HasStepInstructions=True,
                         GetStepInstructions='Abrir la vista Rito (resaltada)', log=log, enabled={'next': False},
                         present={'next', 'skip', 'read_later'}, labels={'next': 'Siguiente', 'skip': 'Omitir lección',
                                                                         'back': 'Atrás', 'repeat': 'Repetir'})
        self.HasTransition = lambda name: name in self.present
        self.IsTransitionEnabled = lambda name: self.enabled.get(name, True)
        self.GetTransitionText = lambda name: self.labels.get(name, '')
        self.OnClickTransition = lambda name: log.append(name)


class LessonSheetTests(unittest.TestCase):
    def setUp(self):
        self.log = []
        self.lesson = Lesson(self.log)
        env = environment((), [], Tutorial=self.lesson, StringIsEmpty=lambda text: text == '',
                          Localize=lambda key: LOC.get(key, key))
        self.h = harness(self, ls, {}, {}, **env)
        self.h.e.values['aac_lc_open'] = 'yes'

    def test_reads_the_lesson_in_the_order_of_the_window(self):
        h = self.h
        h.claim()
        self.assertEqual(h.e.values['aac_campaign_focus'], 'lesson')
        self.assertEqual(h.speak(), 'Lección: Ritos, fes y religiones (1/5).')
        self.assertEqual(h.speak('_down'), 'Leer más tarde.')
        self.assertEqual(h.speak('_down'), 'Todos los personajes creen en un rito.')
        self.assertEqual(h.speak('_down'), 'Para continuar: Abrir la vista Rito (resaltada).')
        self.assertEqual(h.speak('_down'), 'Omitir lección, tecla Control Intro.')
        self.assertEqual(h.speak('_down'), 'Siguiente, no disponible.')

    def test_the_only_tooltip_of_the_window_is_the_close_button(self):
        h = self.h
        h.claim()
        h.speak('_down')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True), 'Leer más tarde')

    def test_buttons_without_a_transition_are_not_read(self):
        h = self.h
        self.lesson.present = {'back', 'repeat', 'next', 'skip'}
        h.claim()
        self.assertEqual(h.speak(), 'Lección: Ritos, fes y religiones (1/5).')
        self.assertEqual(h.speak('_down'), 'Todos los personajes creen en un rito.')
        for expected in ('Para continuar: Abrir la vista Rito (resaltada).', 'Atrás.', 'Repetir.'):
            self.assertEqual(h.speak('_down'), expected)

    def test_next_says_the_pending_instruction_until_it_is_enabled_then_advances(self):
        h = self.h
        h.claim()
        for _ in range(5):
            h.speak('_down')
        h.press('confirm')
        self.assertEqual(self.log, [])
        self.assertEqual(h.announce(), 'Aún no puedes continuar. Abrir la vista Rito (resaltada).')
        self.lesson.enabled['next'] = True
        h.press('confirm')
        self.assertEqual(self.log, ['next'])

    def test_skip_is_control_enter_and_plain_enter_does_nothing(self):
        h = self.h
        h.claim()
        spoken = [h.speak('_down') for _ in range(4)]
        self.assertEqual(spoken[-1], 'Omitir lección, tecla Control Intro.')
        buttons = [b for b, c in h.live() if b.kind == 'button' and (b.get('name') or '').startswith('aac_lc_skip_open')]
        self.assertEqual(buttons, [])
        h.press('_ctrl_return', IsCtrlDown=True)
        self.assertEqual(self.log, ['skip'])
        self.assertEqual(h.announce(), 'Lección omitida.')

    def test_close_later_with_enter(self):
        h = self.h
        h.claim()
        h.speak('_down')
        h.press('confirm')
        self.assertEqual(self.log, ['read_later'])

    def test_a_new_step_rereads_from_the_title(self):
        h = self.h
        h.claim()
        for _ in range(3):
            h.speak('_down')
        self.lesson.GetStepName, self.lesson.GetStepHeaderInfo = 'Ritos, fes y religiones', '2/5'
        h.settle()
        h.hud_pulse()
        h.settle()
        self.assertEqual(h.speak(), 'Lección: Ritos, fes y religiones (2/5).')

    def test_a_completed_step_with_the_same_name_rereads_from_the_title(self):
        # «Continuar sin ratón» o una instrucción cumplida llevan a «<paso>_complete»: mismo nombre y número.
        h = self.h
        h.claim()
        for _ in range(3):
            h.speak('_down')
        self.lesson.GetStepKey = 'lesson_faith_open_complete'
        h.settle()
        h.hud_pulse()
        h.settle()
        self.assertEqual(h.speak(), 'Lección: Ritos, fes y religiones (1/5).')

    def test_escape_and_the_toggle_key_return_the_focus(self):
        h = self.h
        h.claim()
        h.press('close_window')
        self.assertEqual(h.e.values['aac_lc_open'], '')
        h.e.values['aac_lc_open'] = 'yes'
        h.claim()
        h.press('_ctrl_shift_t', IsCtrlDown=True, IsShiftDown=True)
        self.assertEqual(h.e.values['aac_lc_open'], '')

    def test_a_missing_lesson_closes_nothing_by_itself_but_the_watch_clears_the_request(self):
        """El latido solo marca «seen» con la lección a la vista; el vigilante, sin latido, retira la petición."""
        h = self.h
        self.lesson.ShouldBeVisible = False
        window = parse(ls.window_widgets('0' * 8))
        beat = next(b for b in window.children if b.get('name') == 'aac_lc_beat')
        h.e.values['aac_lc_seen'] = ''
        h.step(beat)
        self.assertEqual(h.e.values['aac_lc_seen'], '')
        watch = parse(ls.watch()).children[0]
        h.step(watch)
        self.assertEqual(h.e.values['aac_lc_seen'], 'miss')
        h.step(watch)
        self.assertEqual(h.e.values['aac_lc_open'], '')

    def test_the_lesson_is_announced_once_per_step_and_only_with_a_free_focus(self):
        h = self.h
        h.e.values.update(aac_lc_open='', aac_campaign_focus='campaign', aac_sg_nready='yes', aac_sg_nrollover='r' * 4095,
                          aac_generation='g', aac_revision='r')
        window = parse(ls.window_widgets('0' * 8))
        announce = next(b for b in window.children if b.get('name') == 'aac_lc_announce')
        h.step(announce)
        wire = h.e.values[suggestions_panel.NOTIFY]
        self.assertIn('|newalert|0|alerts|', wire)
        self.assertIn('Lección: Ritos, fes y religiones (1/5). Control Mayús T para leerla', wire)
        h.e.values[suggestions_panel.NOTIFY] = ''
        h.step(announce)
        self.assertEqual(h.e.values[suggestions_panel.NOTIFY], '')
        self.lesson.GetStepHeaderInfo = '2/5'
        # Con Pistas en foco el HUD no tomaría el foco con la tecla: el aviso espera a que se cierre el panel.
        for focus in ('character', 'suggestions'):
            h.e.values['aac_campaign_focus'] = focus
            h.step(announce)
            self.assertEqual(h.e.values[suggestions_panel.NOTIFY], '')
        h.e.values['aac_campaign_focus'] = 'campaign'
        h.step(announce)
        self.assertIn('(2/5)', h.e.values[suggestions_panel.NOTIFY])

    def test_enter_on_an_advice_alert_makes_the_lesson_take_the_focus(self):
        h = self.h
        h.e.values.update(aac_lc_open='', aac_lc_want='w', aac_lc_seen='')
        beat = next(b for b in parse(ls.window_widgets('0' * 8)).children if b.get('name') == 'aac_lc_beat')
        self.lesson.ShouldBeVisible = False
        h.step(beat)
        self.assertEqual((h.e.values['aac_lc_open'], h.e.values['aac_lc_want']), ('', 'w'))
        self.lesson.ShouldBeVisible = True
        h.step(beat)
        self.assertEqual((h.e.values['aac_lc_open'], h.e.values['aac_lc_want']), ('yes', ''))
        self.assertIn("Set('aac_lc_want', 'w')", suggestions_panel.alert_widgets('0' * 8))
        watch = parse(ls.watch()).children[0]
        h.e.values['aac_lc_want'] = 'w' * 20
        h.step(watch)
        self.assertEqual(h.e.values['aac_lc_want'], '')

    def test_closing_with_the_native_escape_is_announced(self):
        """La X nativa (Escape con Campaña) cierra la lección: el control marca «later» y el HUD lo dice."""
        source = ls.adapt_window((GAME / ls.SOURCE).read_text(encoding='utf-8-sig'), '0' * 8)
        mark = "onclick = \"[GetVariableSystem.Set('aac_lc_later', 'yes')]\""
        self.assertEqual(source.count(mark), 1)
        self.assertLess(source.index(mark), source.index("onclick = \"[Tutorial.OnClickTransition('read_later')]\""))
        h = self.h
        h.e.values.update(aac_lc_later='yes', aac_sg_nready='yes', aac_sg_nrollover='r' * 4095, aac_generation='g', aac_revision='r')
        notice = parse(ls.later_notice('0' * 8)).children[0]
        h.step(notice)
        wire = h.e.values[suggestions_panel.NOTIFY]
        self.assertIn('|newalert|0|alerts|', wire)
        self.assertIn('Lección guardada para leerla más tarde', wire)
        self.assertEqual(h.e.values['aac_lc_later'], '')
        h.e.values[suggestions_panel.NOTIFY] = ''
        h.step(notice)
        self.assertEqual(h.e.values[suggestions_panel.NOTIFY], '')

    def test_the_hotkey_opens_only_with_a_visible_lesson_and_a_free_focus(self):
        h = self.h
        h.e.values.update(aac_lc_open='', aac_campaign_focus='campaign')
        for visible, focus, opens in ((True, 'campaign', True), (True, 'native', True), (False, 'campaign', False),
                                      (True, 'character', False), (True, 'suggestions', False)):
            self.lesson.ShouldBeVisible = visible
            h.e.values.update(aac_lc_open='', aac_campaign_focus=focus)
            window = parse(ls.window_widgets('0' * 8))
            key = next(b for b in window.children if b.get('name') == 'aac_lc_open_key')
            enabled = h.evaluate(key.get('enabled'), IsCtrlDown=True, IsShiftDown=True, IsAltDown=False)
            self.assertEqual(bool(enabled), opens, (visible, focus))

    def test_registration_audit_and_layer(self):
        self.assertEqual(ls.SPEC.protocol, 'AACLC1')
        source = ls.SHEET.announce_native((GAME / ls.SOURCE).read_text(encoding='utf-8-sig'), GUI, BINDINGS)
        self.assertEqual(ls.SHEET.audit(source, GUI, BINDINGS), [])
        self.assertIn('enabled = "[And(Tutorial.IsTransitionEnabled(\'next\')', source)
        self.assertEqual(source.count("onclick = \"[Tutorial.OnClickTransition('read_later')]\""), 1)
        self.assertIn('window_tutorial.gui', (ROOT / 'tools/dev-common.ps1').read_text(encoding='utf-8'))
        self.assertIn('lesson', [s.focus for s in campaign_sheets.layer('dialog')])
        adapted = ls.adapt_window((GAME / ls.SOURCE).read_text(encoding='utf-8-sig'), '0' * 8)
        self.assertIn('aac_lesson_sheet', adapted)
        self.assertEqual(adapted.count('widget = { name = aac_lc_beat '), 1)

    def test_no_widget_of_the_hud_reads_the_tutorial_context(self):
        self.assertNotIn('Tutorial.', ls.SHEET.hud_widgets('0' * 8) + ls.watch())

    def test_the_mod_hint_follows_the_instruction_and_next_repeats_it(self):
        LOC['AAC_TH_lesson_faith_open'] = 'Con el mod: F1 y Avanzar página hasta Fe'
        self.addCleanup(LOC.pop, 'AAC_TH_lesson_faith_open')
        h = self.h
        h.claim()
        spoken = [h.speak('_down') for _ in range(6)]
        self.assertEqual(spoken[2:], ['Para continuar: Abrir la vista Rito (resaltada).',
                                      'Con el mod: F1 y Avanzar página hasta Fe.',
                                      'Omitir lección, tecla Control Intro.', 'Siguiente, no disponible.'])
        h.press('confirm')
        self.assertEqual(h.announce(), 'Aún no puedes continuar. Abrir la vista Rito (resaltada) '
                                       'Con el mod: F1 y Avanzar página hasta Fe.')

    def test_a_step_without_hint_or_unknown_to_the_generator_has_no_mod_row(self):
        # Vacía en la localización (paso sin indicación) o sin clave (paso de un parche posterior): no hay fila.
        for value in ('', None):
            if value is not None:
                LOC['AAC_TH_lesson_faith_open'] = value
            self.setUp()
            h = self.h
            h.claim()
            spoken = [h.speak('_down') for _ in range(5)]
            self.assertEqual(spoken[2:], ['Para continuar: Abrir la vista Rito (resaltada).',
                                          'Omitir lección, tecla Control Intro.', 'Siguiente, no disponible.'])
            LOC.pop('AAC_TH_lesson_faith_open', None)

    def test_continue_without_the_mouse_is_read_only_where_the_lesson_has_it(self):
        h = self.h
        self.lesson.present.add(tutorial_hints.CONTINUE)
        self.lesson.labels[tutorial_hints.CONTINUE] = 'Continuar sin ratón'
        h.claim()
        spoken = [h.speak('_down') for _ in range(6)]
        self.assertEqual(spoken[3:], ['Omitir lección, tecla Control Intro.', 'Continuar sin ratón.',
                                      'Siguiente, no disponible.'])
        h.speak('_up')
        h.press('confirm')
        self.assertEqual(self.log, [tutorial_hints.CONTINUE])

    def test_f1_answers_only_while_the_tutorial_hides_the_main_tabs_and_shows_the_character(self):
        key = parse(ls.character_key()).children[0]
        self.assertEqual(key.get('shortcut'), 'character_window')
        self.assertEqual(key.get('onclick'), "[ToggleGameViewData( 'character', GetPlayer.GetID )]")
        h = self.h
        h.e.values['aac_campaign_focus'] = 'campaign'
        for tabs, model, enabled in ((1, 0, True), (0, 0, False), (1, 1, False), (0, 1, False)):
            hidden = {'hide_ui_main_tabs': tabs, 'hide_ui_character_model': model}
            player = Obj(MakeScope=Obj(Var=lambda name: Obj(GetValue=hidden.get(name, 0))), GetID=1)
            self.assertEqual(bool(h.evaluate(key.get('enabled'), GetPlayer=player)), enabled, hidden)
        adapted = ls.adapt_hud((GAME / 'game/gui/hud.gui').read_text(encoding='utf-8-sig'), '0' * 8)
        self.assertEqual(adapted.count('name = aac_lc_character_key '), 1)


class TutorialHintsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hints = tutorial_hints.step_hints(GAME)

    def test_step_keys_and_catalogs(self):
        self.assertTrue(set(tutorial_hints.STEPS) <= self.hints.keys())
        for catalog in gui_text.CATALOGS.values():
            self.assertTrue(set(filter(None, self.hints.values())) <= catalog.keys())
        for step in tutorial_hints.NESTED_TOOLTIPS:
            self.assertEqual(self.hints[step], 'th_tooltips')
            self.assertEqual(self.hints[step + '_complete'], 'th_tooltips_done')
        for suffix in ('intro', 'queue', 'reserve'):
            self.assertEqual(self.hints['reactive_advice_construction_queue_' + suffix], 'th_queue')
        self.assertEqual(self.hints['reactive_advice_trade_route_planner_adding_markets'], 'th_markets')

    def test_hints_use_the_same_language_as_the_rest_of_the_mod(self):
        for language in gui_text.LANGUAGES:
            text = gui_text.localization(language, self.hints)
            rows = dict(re.findall(r'^ (AAC_TH_\w+):0 "(.*)"$', text, re.M))
            self.assertEqual(len(rows), len(self.hints))
            spanish = language == 'spanish'
            lead = 'Con el mod: ' if spanish else 'With the mod: '
            for step, key in self.hints.items():
                expected = lead + gui_text.text(key, language) if key else ''
                self.assertEqual(rows[tutorial_hints.PREFIX + step], expected)
            self.assertTrue(rows['AAC_TH_lesson_basics_quick_characters'].startswith(
                lead + ('Pulsa F1' if spanish else 'Press F1')))
            label = 'Continuar sin ratón' if spanish else 'Continue without the mouse'
            self.assertIn(f' {tutorial_hints.CONTINUE_TEXT}:0 "{label}"', text)

    def test_nested_tooltips_get_a_keyboard_transition_to_the_native_target(self):
        for relative in tutorial_hints.LESSON_OUTPUTS:
            name = Path(relative).name
            source = (GAME / tutorial_hints.LESSONS / name).read_text(encoding='utf-8-sig')
            adapted = tutorial_hints.adapt_lessons(source, name)
            steps = [k for k, v in tutorial_hints.NESTED_TOOLTIPS.items() if v == name]
            self.assertEqual(adapted.count(f'button_id = "{tutorial_hints.CONTINUE}"'), len(steps))
            tree = parse(adapted)
            for step in steps:
                block = next(b for lesson in tree.children for b in lesson.children if b.kind == step)
                body = adapted[block.opening:block.closing]
                self.assertRegex(body, r'gui_transition = \{\s*button_id = "aac_continue"\s*'
                                       r'button_text = "AAC_th_continue"\s*target = ' + step + '_complete')
            # Solo se añade: el resto del archivo es el original.
            self.assertEqual(re.sub(r'\n\t\t# Accessible CK3.*?\n\t\t}\n\t', '', adapted, flags=re.S), source)


class ReactiveAdviceTests(unittest.TestCase):
    def test_the_list_matches_the_tutorial_actions_of_the_game(self):
        self.assertEqual(reactive_advice.game_keys(GAME), reactive_advice.KEYS)

    def test_the_other_actions_without_label_match_the_game(self):
        # 1.13.2 (sesión 3fe113f7): «action_being_raided_label». Toda acción sin «_label» tiene que estar en una lista.
        self.assertEqual(reactive_advice.game_unlabeled(GAME), (reactive_advice.ALERTS, reactive_advice.SCOPED))

    def test_an_alert_without_label_is_resolved_and_a_scoped_one_reads_the_tooltip(self):
        from test_gui_diagnostics import literal
        names = {'action_being_raided': '@raid_icon! Being Raided'}
        expression = reactive_advice.readable('Label', 'Tooltip')
        for label, expected in (('action_being_raided_label', '@raid_icon! Being Raided'),
                                ('action_targeted_by_grand_campaign_label', 'Targeted by the Grand Campaign'),
                                ('You are not Married', 'You are not Married')):
            value = eval(literal(expression), {'__builtins__': {}},
                         {'Label': label, 'Tooltip': 'Targeted by the Grand Campaign', 'Localize': lambda key: names.get(key, key),
                          'EqualTo_string': lambda a, b: a == b, 'Select_CString': lambda c, a, b: a if c else b})
            self.assertEqual(value, expected)

    def test_the_alert_label_of_a_reactive_advice_is_resolved_and_the_rest_is_kept(self):
        h = SheetHarness.__new__(SheetHarness)
        from test_gui_diagnostics import GuiEvaluator, literal
        names = {'action_reactive_advice_puppets': 'Consejo: Títeres'}
        expression = reactive_advice.readable('Label')
        for label, expected in (('action_reactive_advice_puppets_label', 'Consejo: Títeres'), ('Heredero soltero', 'Heredero soltero')):
            value = eval(literal(expression), {'__builtins__': {}},
                         {'Label': label, 'Localize': lambda key: names.get(key, key), 'EqualTo_string': lambda a, b: a == b,
                          'Select_CString': lambda c, a, b: a if c else b})
            self.assertEqual(value, expected)

    def test_the_pistas_alert_text_uses_it(self):
        text = suggestions_panel.ALERT_TEXT
        self.assertIn("EqualTo_string(GUIAlertItem.GetImportantAction.GetLabel, 'action_reactive_advice_puppets_label')", text)
        self.assertIn("Localize('action_reactive_advice_puppets')", text)
        self.assertIn("Localize('action_being_raided')", text)
        self.assertIn("EqualTo_string(GUIAlertItem.GetImportantAction.GetLabel, 'action_targeted_by_grand_campaign_label'), "
                      "GUIAlertItem.GetTooltip", text)


if __name__ == '__main__':
    unittest.main()
