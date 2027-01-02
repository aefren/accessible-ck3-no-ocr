"""0.31.0: ventana «Change law» (law_change_sheet). Cada prueba recorre la hoja como el jugador y comprueba qué acción nativa se ejecuta.

Los objetos que en el juego serían nulos (votación, ley propuesta, casa sin unidad) no tienen atributos: leerlos es un fallo."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'companion'), str(ROOT / 'tests')]
from build_mod import GAME  # noqa: E402
import campaign_sheets  # noqa: E402
import law_change_sheet as lc  # noqa: E402
import realm_laws  # noqa: E402
from gui_source import parse  # noqa: E402
from sheet_harness import Obj  # noqa: E402
from test_main_tab_sheets import BINDINGS, SESSION, player as ruler_player  # noqa: E402
from test_realm_windows import HUD, NONE, Base, Calls  # noqa: E402
from test_title_sheet import courtier  # noqa: E402


def voter(name, ident, **values):
    return courtier(name, ident, **{**dict(IsLocalPlayer=False, GetOpinionOf=lambda other: 40,
                                           GetAiLawApprovalDesc=lambda law: f'Opinión de {name} sobre {law.GetNameNoTooltip}'), **values})


class LawChangeTests(Base):
    module = lc
    contexts = {**{f'LawChangeWindow.{g}': 'GuiLaw' for g in
                   ('GetPartitionLaws', 'GetAppointmentLaws', 'GetElectiveLaws', 'GetSingleHeirLaws', 'GetOtherLaws')},
                'LawChangeWindow.GetApprovingMembers': 'Character', 'LawChangeWindow.GetDissentingMembers': 'Character'}
    datacontexts = {'GuiLaw.GetLaw': 'Law', 'LawChangeWindow.GetSelectedLaw.GetLaw': 'Law', 'LawChangeWindow.GetProposedLaw': 'Law',
                    'LawChangeWindow.GetVotingSession': 'VotingSession'}

    def law(self, name, **values):
        """Las leyes vigentes o no disponibles dan su motivo solo por el tooltip del botón."""
        inner = Obj(GetNameNoTooltip=name, GetEffectDescription=f'Efectos de {name}', HasSubName=False, GetSubName='')
        item = Calls(**{**dict(GetLaw=inner, IsEnacted=False, CanEnactOrPropose=True, CanEnact=True, CanPropose=False, HasCost=True,
                               GetShortCostString='500 de prestigio', GetCostDescription='Base 500', GetCanEnactDescription='',
                               GetCanProposeDescription='', CanManuallyChange=True, ShouldBeApproved=False, log=self.log), **values})
        item.__dict__['live'] = {'IsSelected': lambda: self.window.GetSelectedLaw is item}
        item.__dict__['actions'] = {'SetSelected': lambda: self.window.__dict__.__setitem__('GetSelectedLaw', item),
                                    'Enact': lambda: self.log.append(('cambiar', name)), 'Propose': lambda: self.log.append(('proponer', name))}
        return item

    def open(self, partition=(), elective=(), other=(), selected=None, voting=False, player=None, **values):
        self.tab = 'proposed_law'
        everything = (*partition, *elective, *other)
        self.window = Calls(**{**dict(
            AccessLawGroup=Obj(GetLawGroup=Obj(GetKey='succession_order_laws', GetName='Ley de sucesión')), HasVotingSession=voting,
            GetPartitionLaws=list(partition), GetAppointmentLaws=[], GetElectiveLaws=list(elective), GetSingleHeirLaws=[],
            GetOtherLaws=list(other), GetSelectedLaw=selected or everything[0], ChangeWithVotingSession=False,
            LawUsesPowerfulVassalApproval=True, RulerHasAssembly=False, GetApprovingMembers=[], GetDissentingMembers=[],
            GetDynastyHouse=Obj(IsValid=False, HasHouseUnity=False), GetVotingSession=NONE, GetProposedLaw=NONE,
            IsTabShown=lambda key: voting and key == self.tab, SetTab=lambda key: setattr(self, 'tab', key),
            IsCurrentlyProposedLaw=lambda law: False, log=self.log, actions={'Close': 'close', 'OnTabChanged': 'pestaña'}), **values})
        me = ruler_player()
        me.__dict__.update({'GetPlayerHeir': NONE, 'HasVassals': True, 'GetGovernment': Obj(IsType=lambda key: key == 'feudal_government'), **(player or {})})
        return self.sheet(LawChangeWindow=self.window, PostCommand=lambda value: None, GetPlayer=me)

    def test_reads_titles_laws_marks_and_cost(self):
        now = self.law('Reparto confederado', IsEnacted=True, CanEnactOrPropose=False, CanEnact=False, HasCost=False)
        better = self.law('Reparto', CanEnactOrPropose=False, CanEnact=False, GetCanEnactDescription='Falta autoridad de la corona 2')
        h = self.open([now, better], [self.law('Electiva feudal')])
        self.assertEqual(self.read(h)[:6], [
            'Cambiar Ley de sucesión. Leyes disponibles. Intro: elegir.', 'Varios herederos del señorío.', 'Reparto confederado, elegida, vigente.',
            'Reparto, no disponible. Coste: 500 de prestigio.', 'Sucesión electiva.', 'Electiva feudal. Coste: 500 de prestigio.'])

    def test_enter_chooses_and_shift_v_says_effects_and_why_not(self):
        now = self.law('Reparto confederado', IsEnacted=True, CanEnactOrPropose=False, CanEnact=False, HasCost=False)
        better = self.law('Reparto', CanEnactOrPropose=False, CanEnact=False, GetCanEnactDescription='Falta autoridad de la corona 2')
        h = self.open([now, better])
        h.speak()
        self.go(h, 'Reparto,')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True), 'Reparto. No disponible: Falta autoridad de la corona 2. Efectos de Reparto')
        h.press('confirm')
        self.assertEqual(h.announce(), 'Elegida: Reparto. Coste: 500 de prestigio.')
        h.press('confirm')
        self.assertEqual(h.announce(), 'Ya está elegida.')
        self.assertEqual(self.ctrl(h), 'Falta autoridad de la corona 2.')
        self.assertEqual(self.log, [])
        self.assertEqual(h.speak('zoom_in'), 'Ley elegida. Reparto.')
        self.assertEqual(h.speak('_down'), 'Efectos: Efectos de Reparto.')
        self.assertEqual(h.speak('_down'), 'Coste: 500 de prestigio.')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True), 'Base 500')
        self.assertEqual(h.speak('_down'), 'Cambiar ley, no disponible. Mayús+V lee el motivo.')

    def test_ctrl_enter_presses_the_button_the_window_shows(self):
        h = self.open([self.law('Reparto')])
        h.speak()
        self.assertEqual(self.ctrl(h), 'Promulgando Reparto.')
        self.assertEqual(self.log, [('cambiar', 'Reparto')])

    def test_the_button_of_an_available_law_never_says_it_cannot_be_changed(self):
        for republic, key in ((False, 'Cambiar ley'), (True, 'Proponer ley')):
            self.log = []
            h = self.open([self.law('Reparto', CanPropose=True)], ChangeWithVotingSession=republic)
            h.speak()
            h.speak('zoom_in')
            self.assertEqual(self.go(h, key), f'{key}: Ctrl+Intro.')
            self.assertEqual(h.speak('_shift_v', IsShiftDown=True), 'Sin información adicional.')
        law = self.law('Reparto', CanEnact=False, CanEnactOrPropose=False)
        h = self.open([law])
        h.speak()
        h.speak('zoom_in')
        self.go(h, 'Cambiar ley')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True), 'No se puede cambiar')

    def test_republic_proposes_instead_of_enacting(self):
        h = self.open(other=[self.law('Patricia', CanPropose=True, ShouldBeApproved=True)], ChangeWithVotingSession=True,
                      LawUsesPowerfulVassalApproval=False, RulerHasAssembly=True, GetApprovalThreshold=3, GetApprovalThresholdPercent=50,
                      GetApprovingMembers=[voter('Enrico', 7)], GetDissentingMembers=[voter('Marco', 8), voter('Pietro', 9)],
                      IsProposer=lambda who: who.GetID == 7, HasVotedReject=lambda who: False, WouldVoteReject=lambda who: who.GetID == 8)
        self.assertEqual(self.ctrl(h) if h.speak() else None, 'Proponiendo Patricia.')
        self.assertEqual(self.log, [('proponer', 'Patricia')])
        h.speak('zoom_in')
        self.assertEqual(h.speak('zoom_in'), 'Asamblea. Votos necesarios para aprobar: 3 (50%).')
        self.assertEqual(h.speak('_down'), 'Aprueban: 1.')
        self.assertTrue(h.speak('_down').endswith('. Proponente.'))
        self.assertIn('Opinión de Enrico sobre Patricia', h.speak('_shift_v', IsShiftDown=True))
        self.assertEqual(h.speak('_down'), 'No aprueban: 2.')
        self.assertTrue(h.speak('_down').endswith('. Se opone.'))
        self.assertTrue(h.speak('_down').endswith('. Sin decidir.'))

    def test_powerful_vassals_and_their_sheet(self):
        h = self.open([self.law('Reparto')], GetApprovingMembers=[voter('Rognvald', 21)], GetDissentingMembers=[voter('Sigrid', 22, IsTraveling=True)])
        h.speak()
        h.speak('zoom_in')
        self.assertEqual(h.speak('zoom_in'), 'Aprobación de vasallos poderosos. Todos los vasallos poderosos deben aprobar para cambiar '
                                             'cualquier ley de sucesión.')
        self.assertEqual(h.speak('_down'), 'Aprueban: 1.')
        line = h.speak('_down')
        self.assertTrue(line.startswith('Rognvald, 28 años') and 'opinión +40' in line and line.endswith('. Aprueba.'), line)
        self.assertEqual(h.speak('_down'), 'Se oponen: 1.')
        line = h.speak('_down')
        self.assertTrue(line.startswith('Sigrid') and 'viajando' in line and line.endswith('. Se opone.'), line)
        self.assertIn('intimidado por ti', h.speak('_shift_v', IsShiftDown=True))
        h.press('confirm')
        self.assertEqual((self.opened, self.log), ([22], []))
        self.close(h)
        self.assertEqual(self.log, ['close'])

    def test_clan_law_is_explained_and_not_changed(self):
        clan = Obj(IsType=lambda key: key == 'clan_government')
        house = Obj(IsValid=True, HasHouseUnity=True, GetHouseUnityValue=62, GetCurrentHouseUnityStage=Obj(GetNameNoTooltip='Amistosa'))
        h = self.open([self.law('Sucesión amistosa', CanManuallyChange=False)], player={'GetGovernment': clan}, GetDynastyHouse=house)
        self.assertIn('Unidad de la casa: 62. Etapa: Amistosa.', self.read(h))
        self.assertEqual(self.ctrl(h), 'Esta ley no se puede cambiar así: mira en Ley elegida.')
        self.assertEqual(h.speak('zoom_in'), 'Ley elegida. Sucesión amistosa.')
        h.speak('_down')
        self.assertEqual(h.speak('_down'), 'LAW_CHANGE_WINDOW_CLAN_DESC.')
        self.assertEqual(self.log, [])

    def vote(self):
        proposed = Obj(GetNameNoTooltip='Patricia', HasSubName=False, GetSubName='', GetEffectDescription='Votan los patricios')
        h = self.open(other=[self.law('Comunal', IsEnacted=True), self.law('Mixta')], voting=True, LawUsesPowerfulVassalApproval=False,
                      GetProposedLaw=proposed, GetProposedLawGroup=Obj(GetName='Asamblea'), GetCurrentLaw=Obj(GetLaw=Obj(GetNameNoTooltip='Comunal')),
                      GetApprovalThreshold=3, GetApprovalThresholdPercent=50, HasVotedApprove=lambda who: False, HasVotedReject=lambda who: True,
                      GetVotingSession=Obj(CanVote=lambda who: True, GetTimeRemaining='2 meses'))
        self.window.__dict__['actions'].update(ApproveProposal='aprobar', RejectProposal='rechazar')
        return h

    def test_ongoing_vote_reads_the_proposal_and_votes_with_enter(self):
        h = self.vote()
        self.assertEqual(h.speak(), 'Votación: Asamblea.')
        self.assertEqual(h.speak('_down'), 'Pestaña Ley propuesta. Intro: ver otras leyes.')
        self.assertEqual(h.speak('zoom_in'), 'Ley propuesta. Patricia.')
        self.assertEqual([h.speak('_down') for _ in range(6)], [
            'Si se aprueba, sustituye a Comunal.', 'Efectos: Votan los patricios.', 'Aprobar. Intro: votar.', 'Rechazar, tu voto. Intro: votar.',
            'Votos necesarios para aprobar: 3 (50%).', 'Tiempo de votación restante: 2 meses.'])
        self.assertEqual(self.ctrl(h), 'Hay una votación en curso.')
        for _ in range(3):
            h.speak('_up')
        h.press('confirm')
        self.assertEqual(h.announce(), 'Voto enviado: Aprobar.')
        self.assertEqual(self.log, ['aprobar'])

    def test_other_laws_tab_during_a_vote(self):
        h = self.vote()
        h.speak()
        h.speak('_down')
        h.press('confirm')
        self.assertEqual((self.tab, self.log), ('other_laws', ['pestaña']))
        self.assertEqual(h.speak(), 'Leyes. Pestaña Otras leyes. Intro: ver la ley propuesta.')
        self.assertEqual(h.speak('_down'), 'Leyes disponibles. Intro: elegir.')
        self.assertEqual(h.speak('_down'), 'Comunal, elegida, vigente.')
        self.assertEqual(h.speak('_down'), 'Mixta.')
        self.assertEqual(h.speak('zoom_in'), 'Ley elegida. Comunal, vigente.')
        self.assertEqual(h.speak('_down'), 'Efectos: Efectos de Comunal.')

    def closer(self, h, name):
        return next(c for b in h.window.children if b.get('name') == 'aac_cg_closer' for c in b.children if c.get('name') == name)

    def close(self, h):
        """El widget que cierra la ventana 0,1 s después de pedirlo."""
        state = self.closer(h, 'aac_cg_close')
        self.assertTrue(h.evaluate(state.get('trigger_when')))
        h.execute(state)
        self.assertFalse(h.evaluate(state.get('trigger_when')), 'Cerraría también la ventana siguiente al crearse.')

    def beating(self, h):
        """Los ciclos que siguen corriendo en la ventana que se desvanece: los de los widgets visibles en ese momento."""
        return [(state, context) for block, context in h.live() for state in block.children
                if state.kind == 'state' and (state.get('name') or '').endswith('_step')]

    def test_no_cycle_reads_the_window_after_it_closes(self):
        # Volcado ck3_20270102_091812: el ciclo de 0,2 s leyó la ley elegida tras Escape, ya liberada, y CK3 se cerró.
        law = self.law('Reparto', ShouldBeApproved=True)
        for voting in (False, True):
            h = self.vote() if voting else self.open([law], RulerHasAssembly=True, GetApprovingMembers=[voter('Enrico', 7)])
            for key in (None, 'zoom_in', 'zoom_in'):
                h.speak(key)
                cycles = self.beating(h)
                self.assertIn('aac_cg_work_step', [state.get('name') for state, _ in cycles])
                opened, h.e.environment['LawChangeWindow'] = h.e.environment['LawChangeWindow'], Obj()
                for state, context in cycles:
                    h.execute(state, **context)
                h.e.environment['LawChangeWindow'] = opened

    def test_closing_silences_the_sheet_before_the_native_close(self):
        h = self.open([self.law('Reparto')])
        h.speak()
        hud, files = lc.build(GAME, HUD, SESSION, BINDINGS)
        adapted = files['gui/window_change_law.gui']
        self.assertEqual(adapted.count('[LawChangeWindow.Close]'), 1)
        asks = 'onclick = "' + f"[{lc.CLOSE[0]}]" + '"'
        self.assertEqual(adapted.count(asks) - lc.SHEET.window_widgets(SESSION).count(asks), 2)   # Escape y Cancelar
        h.e.values[lc.SHUT] = 'yes'
        # Nada de la hoja queda vivo, salvo los widgets de condición, que solo escriben constantes.
        self.assertEqual({b.get('name') for b, _ in h.live() if b.kind == 'button' and h.evaluate(b.get('enabled'))}, set())
        for state, _ in self.beating(h):
            self.assertTrue(state.get('name').startswith(('aac_cg_is_', 'aac_cg_keep')), state.get('name'))
            self.assertNotIn('LawChangeWindow', state.get('on_finish'))
        self.close(h)
        self.assertEqual((self.log, h.e.values['aac_cg_char']), (['close'], ''))
        # La ventana siguiente vacía «done» al crearse y la hoja empieza de nuevo.
        born = self.closer(h, 'aac_cg_born')
        self.assertEqual(born.get('trigger_on_create'), 'yes')
        h.execute(born)
        self.assertEqual(h.e.values[lc.SHUT], '')
        h.e.values['aac_campaign_focus'] = 'campaign'
        h.e.values['aac_cg_cursor'] = 'selected_cost'
        h.claim()
        self.assertTrue(h.speak().startswith('Cambiar Ley de sucesión.'))

    def test_escape_before_the_sheet_takes_the_focus(self):
        # 4d588648: Escape a los 0,14 s de Intro. La toma del foco vaciaba SHUT y la hoja leía la ventana mientras se cerraba.
        h = self.open([self.law('Reparto', ShouldBeApproved=True)])
        for shut in ('yes', 'done'):
            h.e.values.update({lc.SHUT: shut, 'aac_campaign_focus': 'campaign', 'aac_cg_char': '', 'aac_cg_open': 'yes'})
            h.hud_pulse()
            self.assertEqual(h.e.values[lc.SHUT], shut)
            for state, _ in self.beating(h):
                self.assertTrue(state.get('name').startswith(('aac_cg_is_', 'aac_cg_keep')), state.get('name'))
        # Sin latido desde que se pide el cierre: Mi señorío recupera el foco antes.
        hud, files = lc.build(GAME, HUD, SESSION, BINDINGS)
        beat = files['gui/window_change_law.gui'].split('name = aac_cg_beat ', 1)[1].split('widget = {', 1)[0]
        self.assertEqual(beat.count(f"EqualTo_string(GetVariableSystem.Get('{lc.SHUT}'), '')"), 2)

    def test_closing_releases_the_focus_without_blocking_the_next_window(self):
        h = self.open([self.law('Reparto')])
        h.speak()
        h.e.values[lc.SHUT] = 'yes'
        for _ in range(4):                       # la ventana sigue abierta: la espera de 0,1 s y el fundido
            for block, context in h.named('aac_cg_keep'):
                h.step(block, context)
            h.hud_pulse()
            self.assertEqual((h.e.values['aac_cg_blocked'], h.e.values['aac_campaign_focus']), ('', 'law_change'))
        h.e.values['aac_cg_open'] = ''
        h.hud_pulse()
        h.hud_pulse()
        self.assertNotEqual(h.e.values['aac_campaign_focus'], 'law_change')
        self.assertEqual(h.e.values['aac_cg_blocked'], '')

    def test_every_way_in_clears_a_pending_close_first(self):
        # Una petición de cierre sin atender cerraría la ventana nueva al crearse.
        clear = f"GetVariableSystem.Set( '{lc.SHUT}', '' )"
        for act in (realm_laws.CHANGE, realm_laws.PROVINCIAL_CHANGE, realm_laws.REPUBLIC_LAW.action):
            self.assertEqual(act.action, clear)
            self.assertIn('law_change' if act is not realm_laws.REPUBLIC_LAW.action else 'OpenLawChangeWindow', act.then[0])

    def test_registration_and_ceded_buttons(self):
        self.assertEqual(lc.SPEC.protocol, 'AACCG1')
        hud, files = lc.build(GAME, HUD, SESSION, BINDINGS)
        adapted = files['gui/window_change_law.gui']
        parse(adapted)
        for call in ('CanEnact', 'CanPropose'):
            # El botón principal del juego hereda Intro: cede mientras una hoja tiene el foco.
            self.assertNotIn(f'enabled = "[LawChangeWindow.GetSelectedLaw.{call}]"', adapted)
            self.assertIn(f'enabled = "[And(LawChangeWindow.GetSelectedLaw.{call}, Or(Not(', adapted)
        self.assertEqual(adapted.count('onclick = "[LawChangeWindow.GetSelectedLaw.Enact]"'), 2)
        self.assertEqual(campaign_sheets.manifest_entry(lc.SPEC, lc.contract())['protocol'], 'AACCG1')


del Base
if __name__ == '__main__':
    unittest.main()
