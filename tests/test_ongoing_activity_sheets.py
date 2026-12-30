"""0.23.0: intención (AACII1), actividad en curso y su conclusión (AACAO1) y registro (AACLO1) de un festín y una cacería."""
import unittest

from test_realm_windows import CHARACTER, NONE, Base, Calls, RegistryTests, breakdown, listing  # noqa: F401
from test_main_tab_sheets import BINDINGS, SESSION, candidate, listed_candidate, person
from sheet_harness import Obj
from build_mod import GAME
from gui_source import parse
import activity_intent_sheet as ii
import activity_log_sheet as lo
import activity_ongoing_sheet as ao
import activity_planner_sheet as pn

HUD = (GAME / 'game/gui/hud.gui').read_text(encoding='utf-8-sig')
del RegistryTests  # solo se reutiliza la base


def intent(name: str, target=False, **values) -> Obj:
    return Obj(GetName=name, GetDescription=f'Texto de {name}', HasTarget=target, IsValid=True, **values)


class IntentTests(Base):
    module = ii
    contexts = {f'{ii.W}.GetPotentialIntents': 'ActivityIntent', f'{ii.LIST}.GetList': 'CharacterListItem'}
    datacontexts = {**CHARACTER, ii.SELECTED: 'ActivityIntentData', f'{ii.SELECTED}.GetTarget': 'Character', ii.LIST: 'CharacterSelectionList'}

    def make(self, choosing=False, target=NONE, chosen=0):
        self.relax, self.befriend, self.murder = intent('Relajarse'), intent('Hacerse amigo', target=True), intent('Asesinar', target=True)
        kinds = [self.relax, self.befriend, self.murder]
        self.data = Obj(GetType=kinds[chosen], GetTarget=target)
        items = [listed_candidate(candidate('Ylva', 3), self.log)]
        window = Calls(GetActivityType=Obj(GetNameNoTooltip='Festín', GetKey='feast'), GetSelectedIntent=self.data, GetPotentialIntents=kinds,
                       CanPickIntent=lambda i: i is not self.murder, GetCanPickIntentDesc=lambda i: 'Falta algo.' if i is self.murder else '',
                       SelectIntent=lambda i: (self.log.append(('elegir', i.GetName)), self.data.__dict__.update(GetType=i)),
                       MayNotArriveInTime=lambda i: True, log=self.log,
                       live={'CanConfirm': lambda: not self.data.GetType.HasTarget or self.data.GetTarget.IsValid}, GetCanConfirmDesc='Necesitas un objetivo.',
                       actions={'Confirm': 'confirmar', 'Close': 'cerrar'})
        # La lista existe siempre: window_character_filter, hijo de la raíz, evalúa CharacterSelectionList.FiltersShown en su
        # visible también en el primer paso.
        window.__dict__['AccessTargetList'] = listing(items if choosing else [])
        h = self.sheet(ActivityIntentSelectionWindow=window)
        system, values = h.e.environment['GetVariableSystem'], h.e.values
        system.ClearIf = lambda key, when: values.pop(key, None) if when else None
        if choosing:
            values[ii.STEP] = 'true'
        return h

    def test_choose_an_intent_and_confirm(self):
        h = self.make()
        self.assertEqual(self.read(h), [
            'Intención para la actividad: Festín. Elegida: Relajarse.', 'Relajarse, elegida.', 'Hacerse amigo.', 'Asesinar, no disponible.',
            'Confirmar la intención. Ctrl+Intro.', 'Cancelar sin cambiar nada. Intro.'])
        self.go_up(h, 'Asesinar')
        h.press('confirm')
        self.assertEqual((h.announce(), self.log), ('No disponible. Falta algo.', []))
        h.speak('_up')
        h.press('confirm')
        self.assertEqual(self.log, [('elegir', 'Hacerse amigo')])

    def go_up(self, h, start):
        for _ in range(20):
            line = h.speak('_up')
            if line and line.startswith(start):
                return
        self.fail(start)

    def test_an_intent_that_needs_a_target_cannot_be_confirmed_without_it(self):
        h = self.make(chosen=1)
        self.assertIn('Objetivo: nadie, obligatorio. Intro: elegir.', self.read(h))
        self.assertEqual(self.ctrl(h), 'No se puede confirmar. Necesitas un objetivo.')
        self.assertEqual(self.log, [])
        h = self.make(chosen=1, target=candidate('Olaf', 5))
        self.assertIn('Objetivo: Olaf. Intro: cambiar.', self.read(h))
        self.assertEqual(self.ctrl(h), 'Intención confirmada: Hacerse amigo.')
        self.assertEqual(self.log, ['confirmar', 'cerrar'])

    def test_choosing_the_target(self):
        h = self.make(choosing=True, chosen=1)
        h.settle()
        self.assertEqual(h.speak(), 'Intención. Elige con Intro un objetivo para la intención: Hacerse amigo.')
        self.assertEqual(self.ctrl(h), 'Primero elige un objetivo con Intro.')
        self.assertEqual(h.speak('_down'), 'Ylva, 28 años, Cortesano, opinión +5, puede que no llegue a tiempo.')
        h.press('confirm')
        self.assertEqual(self.log, [('select_intent_target', 'Ylva')])
        self.assertNotIn(ii.STEP, h.e.values)


def phase(name: str) -> Obj:
    return Obj(GetPhase=Obj(GetName=name, GetDescription=lambda activity: f'Texto de {name}'))


class OngoingTests(Base):
    module = ao
    contexts = {f'{ao.A}.GetPlannedPhases': 'PlannedActivityPhase', f'{ao.W}.GetCharacters': 'ActivityWindowCharacter',
                ao.ACHIEVED: 'ActivityIntentData', f"{ao.A}.MakeScope.GetList( 'artifact_rewards' )": 'Scope',
                f"{ao.A}.MakeScope.GetList( 'trait_rewards' )": 'Scope', f'{ao.HUNT_VALUE}.GetSubValues': 'ValueBreakdown'}
    datacontexts = {f'{ao.W}.GetActivity': 'Activity', 'GetPlayer': 'Character', 'Activity.GetType': 'ActivityType', ao.INTENT: 'ActivityIntent',
                    'ActivityIntentData.GetType': 'ActivityIntent', f'{ao.W}.GetLastWeeklyPulseEffectData': 'ActivityPulseEffect',
                    ao.COMPLETION: 'LocalPlayerActivityData', 'Scope.Artifact': 'Artifact', 'Scope.Trait': 'Trait',
                    'ActivityWindowCharacter.GetCharacter': 'Character'}

    def make(self, complete=False, hunt=False, state='active', achieved=(), participant=True, event=False, effects='+100 prestigio',
             artifacts=(), traits=(), pulse=True, claim=True):
        me = person('Harold', 1, IsLocalPlayer=True, HasActivityState=lambda s: s == state,
                    MakeScope=Obj(Var=lambda key: Obj(GetValue=0)))
        me.__dict__['GetCompletedIntents'] = [Obj(GetType=intent(n)) for n in achieved]
        if participant:    # quien no participa no tiene intención: leerla es un fallo
            me.__dict__['GetInvolvedActivityIntent'] = intent('Relajarse')
        else:
            me.__dict__['GetInvolvedActivityIntent'] = NONE
        variables = {'hunt_success_chance': 62.5, 'nerge_activity': 0}
        lists = {'artifact_rewards': [Obj(Artifact=Obj(GetNameNoTooltip=n)) for n in artifacts],
                 'trait_rewards': [Obj(Trait=Obj(GetNameNoTooltip=lambda who, n=n: n)) for n in traits]}
        kind = Obj(GetKey='activity_hunt' if hunt else 'activity_feast', IsOpenInvite=False)
        phases = [phase('Llegada'), phase('Banquete'), phase('Despedida')]
        place = Obj(GetBaronyNameExplicitlyNoTooltip='Loch Garman')
        current = Obj(GetPhase=phases[1].GetPhase, GetLocation=Calls(log=self.log, actions={'PanCameraTo': 'cámara'}, **place.__dict__))
        activity = Obj(IsValid=True, IsComplete=complete, GetID=77, GetNameNoTooltip='Festín de Leinster', GetShortNameNoTooltip='Festín', GetType=kind,
                       GetNumWaitingForCharacters=3, IsCurrentPhaseActive=state == 'active', GetPlannedPhases=phases, GetCurrentPhaseIndex=1,
                       GetPhaseIndexOf=phases.index, GetCurrentPhase=NONE if complete else current, IsParticipant=lambda who: participant,
                       GetProgressPhaseDate='fecha', GetEstimatedProgressPhaseDate=Obj(GetTimeToDate='12 días'),
                       GetAttendingCharacters=[1, 2, 3], GetLogEntries=[1, 2], GetConclusionDescription=lambda who: 'Todos brindaron.',
                       MakeScope=Obj(Var=lambda key: Obj(GetValue=variables[key] if hunt else self.fail(key)), GetList=lists.__getitem__))
        guests = [Obj(GetCharacter=me, GetLabel='Anfitrión'), Obj(GetCharacter=person('Olaf', 5), GetLabel='')]
        self.window = Calls(GetActivity=activity, HasActiveEvent=event, GetCharacters=guests, log=self.log, actions={'Close': 'cerrar'},
                            GetLastWeeklyPulseEffectData=Obj(IsValid=pulse, GetTitle='Un brindis', GetEffectText='+5 opinión'))

        def value(key):
            self.assertTrue(hunt, 'El desglose de la cacería se leyó en otra actividad')
            return breakdown('62', ('Base', '50'), ('Bosque', '+12'))
        env = dict(ActivityWindow=self.window, IsValidDate=lambda d: bool(d), DaysPerWeek=7, GetTicksSinceLastProgress=lambda ident, days: 3,
                   DataModelHasItems=bool, IsDataModelEmpty=lambda m: not m, FixedPointToFloat=float, GetPlayer=me,
                   GuiScope=Obj(SetRoot=lambda scope: Obj(GetScriptValueBreakdown=value)),
                   AccessLocalPlayerCachedData=Obj(AccessActivityData=Obj(GetCompletionEffectsString=effects)))
        env.update(Activity=activity, ActivityType=kind, Character=me)
        return self.sheet(**env) if claim else env

    def test_ongoing_feast(self):
        lines = self.read(self.make())
        self.assertEqual(lines, [
            'Festín de Leinster.', 'En marcha: Banquete.', 'La fase termina en 12 días.', 'Tu intención: Relajarse. Intro: cambiar.', 'Fases:',
            'Llegada, pasada.', 'Banquete, actual.', 'Despedida, próxima.', 'Última acción: Un brindis. +5 opinión.', 'Próxima acción posible en 4 días.',
            'Lugar: Loch Garman. Intro: mover la cámara.', 'Personajes en la escena:', 'Harold, Anfitrión.', 'Olaf, opinión +5.',
            'Lista de invitados: 3. Intro: abrir.', 'Registro de la actividad. Entradas: 2. Intro: abrir.', 'Cerrar esta vista. Intro. La actividad sigue.'])

    def test_travelling_and_waiting(self):
        self.assertIn('Vas de camino. Actividad: Festín.', self.read(self.make(state='travel', pulse=False)))
        self.assertIn('Esperando a los invitados. Faltan: 3.', self.read(self.make(state='passive', pulse=False)))

    def test_actions_open_the_native_windows(self):
        h = self.make()
        h.speak()
        for start in ('Tu intención', 'Lugar', 'Olaf', 'Lista de invitados', 'Registro de la', 'Cerrar esta'):
            self.go(h, start)
            h.press('confirm')
            h.announce()
        self.assertEqual([x[0] if isinstance(x, tuple) else x for x in self.log],
                         ['activity_intent_selection', 'cámara', 'activity_guest_list', 'activity_log', 'cerrar'])
        self.assertEqual(self.opened, [5])

    def test_who_does_not_take_part_has_no_intent(self):
        for complete in (False, True):
            self.assertFalse([l for l in self.read(self.make(participant=False, complete=complete)) if 'ntención' in l])

    def test_hunt_chance_and_its_breakdown(self):
        h = self.make(hunt=True)
        h.speak()
        line = self.go(h, 'Probabilidad de éxito')
        self.assertIn('62', line)
        h.press('confirm')
        self.assertEqual(h.announce(), 'Desglose desplegado.')
        self.assertEqual([h.speak('_down') for _ in range(2)], ['Base: 50.', 'Bosque: +12.'])

    def test_conclusion_with_none_one_and_several_intents(self):
        lines = self.read(self.make(complete=True))
        self.assertEqual(lines[:4], ['Festín de Leinster: conclusión.', 'Todos brindaron.', 'Efectos: +100 prestigio.', 'Intención no lograda: Relajarse.'])
        self.assertEqual(lines[-1], 'Terminar. Intro.')
        self.assertNotIn('Fases:', lines)
        for names in (('Relajarse',), ('Relajarse', 'Asesinar')):
            lines = self.read(self.make(complete=True, achieved=names))
            self.assertEqual([l for l in lines if l.startswith('Intención')], [f'Intención lograda: {n}.' for n in names])
        self.assertIn('Sin efectos.', self.read(self.make(complete=True, effects='')))

    def test_hunt_rewards(self):
        lines = self.read(self.make(complete=True, hunt=True, artifacts=('Cornamenta',), traits=('Cazador',)))
        self.assertIn('Artefacto obtenido: Cornamenta.', lines)
        self.assertIn('Rasgo obtenido: Cazador.', lines)

    def test_the_conclusion_is_a_new_view(self):
        h = self.make()
        self.go(h, 'Olaf')
        self.window.GetActivity.__dict__['IsComplete'] = True
        h.settle()
        self.assertEqual(h.speak(), 'Festín de Leinster: conclusión.')

    def test_silent_while_an_event_is_open_and_claims_afterwards(self):
        h = self.make()
        h.e.values['aac_campaign_focus'] = 'campaign'
        h.e.values[ao.EVENT_FLAG] = 'yes'
        self.window.__dict__['HasActiveEvent'] = True
        for _ in range(4):
            h.hud_pulse()
        self.assertNotEqual(h.e.values['aac_campaign_focus'], ao.SPEC.focus)
        h.e.values[ao.EVENT_FLAG] = ''
        self.window.__dict__['HasActiveEvent'] = False
        h.claim()
        self.assertEqual(h.e.values['aac_campaign_focus'], ao.SPEC.focus)

    def test_an_event_that_opens_over_the_sheet_takes_the_focus_away(self):
        h = self.make()
        beat = next(b for b in parse(ao.beat()).descendants() if b.get('name') == 'aac_ao_beat')
        self.window.__dict__['HasActiveEvent'] = True
        h.step(beat)
        for _ in range(4):
            h.hud_pulse()
        self.assertNotEqual(h.e.values['aac_campaign_focus'], ao.SPEC.focus)
        self.assertIsNone(h.publish())

    def test_the_beat_exports_the_event(self):
        h = self.make()
        block = next(b for b in parse(ao.beat()).descendants() if b.get('name') == 'aac_ao_beat')
        for event, flag in ((True, 'yes'), (False, '')):
            self.window.__dict__['HasActiveEvent'] = event
            h.step(block)
            self.assertEqual(h.e.values.get(ao.EVENT_FLAG, ''), flag)


class LogTests(Base):
    module = lo
    contexts = {lo.ENTRIES: 'ActivityLogEntry'}
    datacontexts = {'ActivityLogEntry.GetCharacter': 'Character'}

    def make(self, entries):
        return self.sheet(ActivityLogWindow=Calls(GetActivity=Obj(IsValid=True, GetID=77, GetShortNameNoTooltip='Festín', GetLogEntries=entries),
                                                  log=self.log, actions={'Close': 'cerrar'}), IsDataModelEmpty=lambda m: not m,
                          Localize=lambda key: 'No hay entradas' if key == 'ACTIVITY_LOG_NO_ENTRIES' else key)

    def test_entries_and_sheet_of_the_character(self):
        entry = lambda title, who: Obj(GetTitle=title, GetDate=Obj(GetString='3 de mayo de 1067'), GetFullDescription='Hubo risas', GetCharacter=who)
        h = self.make([entry('Un brindis', person('Olaf', 5)), entry('Llueve', NONE)])
        self.assertEqual(self.read(h), ['Registro: Festín. Entradas: 2.', 'Un brindis. 3 de mayo de 1067. Hubo risas.',
                                        'Llueve. 3 de mayo de 1067. Hubo risas.', 'Cerrar el registro. Intro.'])
        for _ in range(2):
            h.press('_up')
        h.press('confirm')
        self.assertEqual((self.opened, self.log), ([5], []))

    def test_empty(self):
        self.assertEqual(self.read(self.make([]))[1], 'No hay entradas.')


class WindowTests(unittest.TestCase):
    """Los archivos reales de CK3, adaptados."""

    @classmethod
    def setUpClass(cls):
        cls.text = {}
        for module in (ii, lo, ao, pn):
            source = (GAME / module.SOURCE).read_text(encoding='utf-8-sig')
            cls.text[module] = module.adapt_window(source, SESSION)

    def test_they_generate_and_are_installed(self):
        import json
        from test_realm_windows import ROOT
        installer = (ROOT / 'tools/dev-common.ps1').read_text(encoding='utf-8')
        events = json.loads((ROOT / 'tools/event_contract.json').read_text(encoding='utf-8'))['outputs']
        for module in (ii, lo, ao):
            hud, windows = module.build(GAME, HUD, SESSION, BINDINGS)
            self.assertIn(module.SPEC.prefix, hud)
            for relative, text in windows.items():
                parse(text)
                self.assertTrue(relative in installer or relative in events, relative)

    def escape(self, module, name):
        """Condición `enabled` del cierre nativo con ese onclick."""
        return [next((p.value for p in b.properties if p.key == 'enabled'), '') for b in parse(self.text[module]).descendants()
                if any(p.key == 'onclick' and p.value == name for p in b.properties)]

    def test_escape_belongs_to_the_window_on_top(self):
        guards = {ao: self.escape(ao, f'[{ao.W}.Close]'), pn: self.escape(pn, '[ActivityPlanner.Close]')}
        self.assertEqual(guards[ao].count(f'[Not({ao.CHILD_OPEN})]'), 1)
        self.assertEqual(guards[pn].count(f'[Not({pn.CHILD_OPEN})]'), 2)
        for expression, children in ((ao.CHILD_OPEN, ('aac_ii_open', 'aac_gu_open', 'aac_lo_open')), (pn.CHILD_OPEN, ('aac_ii_open', 'aac_gu_open'))):
            for child in children:
                self.assertIn(f"HasValue('{child}', 'yes')", expression)

    def test_only_the_finish_button_gives_up_enter(self):
        text = self.text[ao]
        guard = f'{ao.CLOSE} enabled = "[{ao.SHEET.ceded_guard()}]"'
        finish = text.index(ao.FINISH)
        self.assertEqual(text.count(guard), 1)
        self.assertEqual(text.index(guard), text.index(ao.CLOSE, finish))

    def test_an_event_is_supposed_until_the_first_beat(self):
        shown = [b for b in parse(self.text[ao]).descendants() if b.kind == 'state' and b.get('name') == '_show'
                 and any(ao.EVENT_FLAG in p.value for p in b.properties)]
        self.assertEqual(len(shown), 1)


del Base
if __name__ == '__main__':
    unittest.main()
