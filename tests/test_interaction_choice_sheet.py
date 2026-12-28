"""0.15.0: revocar y conceder títulos, chantaje y puestos del consejo y de la corte (interaction_choice_sheet)."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'companion'), str(ROOT / 'tests')]
from build_mod import GAME  # noqa: E402
import campaign_sheets  # noqa: E402
import interaction_choice_sheet as ic  # noqa: E402
from gui_source import parse  # noqa: E402
from sheet_harness import Obj, SheetHarness  # noqa: E402
from test_interaction_sheets import effects, interaction_window, option, title_item  # noqa: E402
from test_main_tab_sheets import BINDINGS, GUI, NOBODY, SESSION, candidate, environment, person  # noqa: E402

W = ic.W
CONTEXTS = {f'{W}.GetTitles': 'InteractionTitleItem', f'{W}.GetOptionItems': 'OptionItem',
            f'{W}.GetEffectsDescription.GetDisplayedEffects.GetMainEffect.GetOtherEffects': 'InteractionOtherEffect',
            f'{ic.GRANT}.GetAvailableGrantGovernments': 'GovernmentType', f'{ic.BLACKMAIL}.GetSecretItems': ic.BS,
            f'{ic.COUNCIL}.AccessPositions': ic.TASK_ITEM, f'{ic.COURT}.AccessPositions': ic.COURT_ITEM}
DATACONTEXTS = {'InteractionTitleItem.GetTitle': 'Title', f'{ic.TASK_ITEM}.GetActiveCouncilTask': 'ActiveCouncilTask',
                'ActiveCouncilTask.GetPositionType': 'CouncilPositionType', 'ActiveCouncilTask.GetCouncillor': 'Character',
                f'{ic.COURT_ITEM}.GetCourtPosition': 'CourtPositionType'}


class Actions(Obj):
    """Contexto propio de una ventana: cada acción leída queda en el registro."""

    def __getattr__(self, name):
        if name in self.__dict__.get('actions', {}):
            return self.actions[name]()
        raise AttributeError(f'Atributo no simulado: {name}')


class ChoiceTests(unittest.TestCase):
    def setUp(self):
        self.log, self.tab, self.picked, self.chosen = [], 'accept', True, Obj(IsValid=False)
        self.me = candidate('Harold', 1, IsLocalPlayer=True, IsPlayer=True, GetDomainLimit=6)
        self.other = candidate('Bjorn', 2, IsPlayer=False)
        self.base = interaction_window(self, self.me, self.other, [], [option('Usar anzuelo', self.log)], self.log, 'Enviar')
        self.base.__dict__['HasOptions'] = True

    def open(self, sheet, name, window, **env):
        """La variante con su contexto propio; «window» lleva CanSendOffer y su motivo."""
        window.__dict__.setdefault('CanSendOffer', True)
        window.__dict__.setdefault('GetSendOfferTooltip', 'Falta elegir')
        window.actions['Send'] = lambda: self.log.append('send')
        spec = ic.SPEC
        env = environment((), [], ObjectsEqual=lambda a, b: a is b, IsInciteHolyWar=False, IsHerder=lambda c: False,
                          IsLandlessAdventurer=lambda c: False, **{W: self.base, name: window}, **env)
        env['GetPlayer'].HasPressedClaimOnTitle = lambda title: title.pressed
        env['GetPlayer'].HasClaimOnTitle = lambda title: title.claimed
        h = SheetHarness(self, sheet, SESSION, CONTEXTS, DATACONTEXTS, environment=env,
                         decoder={'sheets': {sheet.window: campaign_sheets.manifest_entry(spec, ic.contract())}})
        h.e.values.update(aac_ic_open='yes')
        h.claim()
        self.assertEqual(h.e.values['aac_campaign_focus'], 'interaction_choice')
        return h

    def read(self, h):
        """Lo que se oye al recorrer la hoja entera con Abajo."""
        lines = [h.speak()]
        while True:
            line = h.speak('_down')
            if line is None or line == lines[-1]:
                return lines
            lines.append(line)

    def simple_effects(self, decline=True):
        test, shown = self, effects(self, self.me, self.other)
        shown.HasRejectionEffect = decline
        shown.__dict__.update(GetAcceptEffectDescription='Pierde el condado', GetRejectionEffectDescription='Se rebela',
                              GetIntermediaryRejectionEffectDescription='', IsShowingIntermediaryDeclineEffect=False)
        self.base.__dict__['GetEffectsDescription'] = shown
        return shown

    def test_revoke_title(self):
        self.simple_effects()
        titles = [title_item('Condado de Dover', self.base, self.log, claimed=True, HoldingCanBeHeldBy=lambda c: True, GetHolder=None),
                  title_item('Condado de Kent', self.base, self.log, HoldingCanBeHeldBy=lambda c: False, GetHolder=None)]
        self.base.__dict__['GetTitles'] = titles
        window = Actions(actions={}, GetRevokeTitleDescription='Elige los títulos', GetResultingDomainSize=7,
                         GetDomainLimitTooltip='Límite de dominio 6')
        h = self.open(ic.REVOKE_SHEET, ic.REVOKE, window)
        self.assertEqual(self.read(h), [
            'Enviar, a Bjorn.', 'Elige los títulos.', 'Condado de Dover, tienes un derecho sin reivindicar.',
            'Condado de Kent, tu gobierno no puede tener esa posesión.',
            'GRANT_REVOKE_TITLES_NEW_DOMAIN_LABEL 7/6, por encima del límite.',
            'Efectos: INTERACTION_SHOW_ACCEPT_EFFECTS.', 'Pierde el condado.', 'Usar anzuelo, desactivada.',
            'Aceptará, puntuación +12.', 'INTERACTION_COST 50 de oro.', 'Enviar: Ctrl+Intro.'])
        h.press('_ctrl_return', IsCtrlDown=True)
        self.assertEqual((self.log[-1], h.announce()), ('send', 'Enviando: Enviar.'))

    def test_choosing_and_dropping_titles_keeps_the_cursor(self):
        """Varios títulos: Intro suma o quita y relee; las pestañas de efectos aparecen y desaparecen sin mover el cursor."""
        shown = self.simple_effects(decline=False)
        self.base.__dict__['GetTitles'] = [title_item('Condado de Dover', self.base, self.log, HoldingCanBeHeldBy=lambda c: True,
                                                      GetHolder=None)]
        window = Actions(actions={}, GetRevokeTitleDescription='Elige', GetResultingDomainSize=5, GetDomainLimitTooltip='')
        h = self.open(ic.REVOKE_SHEET, ic.REVOKE, window)
        h.publish()
        h.speak('_down')
        self.assertEqual(h.speak('_down'), 'Condado de Dover.')
        for chosen in (True, False):
            h.press('confirm')
            shown.HasRejectionEffect = chosen
            h.settle()
            h.settle()
            self.assertEqual(h.e.values['aac_ic_cursor'], 'titles/0')
            self.assertEqual(h.publish().speech, 'Condado de Dover, elegido.' if chosen else 'Condado de Dover.')
        self.assertEqual(self.log, [('title', 'Condado de Dover')] * 2)
        shown.HasRejectionEffect = True
        h.settle()
        self.tab = 'decline'                            # Ctrl+3 nativo
        h.settle()
        self.assertEqual(h.publish().speech, 'Efectos: INTERACTION_SHOW_DECLINE_EFFECTS.')
        self.assertEqual(h.speak('_down'), 'Se rebela.')

    def test_grant_titles(self):
        self.simple_effects(decline=False)
        self.base.__dict__['GetTitles'] = [title_item('Condado de Dover', self.base, self.log)]
        kinds = [Obj(IsValid=False), Obj(IsValid=True, GetNameNoTooltip='Feudal'), Obj(IsValid=True, GetNameNoTooltip='Tribal')]
        window = Actions(actions={'OnTimedFilter': lambda: (self.log.append('filter'), setattr(window, 'HasTimedFilter', True))},
                         GetGrantTitleDescription='Selecciona títulos', HasTitles=True, HasTimedFilter=False,
                         GetTimedFilterTooltip='Últimos diez años', GetResultingDomainSize=5, GetDomainLimitTooltip='',
                         CanSelectGovernmentType=True, GetAvailableGrantGovernments=kinds,
                         IsGovernmentTypeSelected=lambda kind: kind is kinds[1],
                         IsGovernmentTypeValid=lambda kind: kind is not kinds[2],
                         GetGovernmentTypeIsValidDesc=lambda kind: 'Solo condados', IsDefaultGovernmentTypeSelected=False,
                         SelectGovernmentType=lambda kind: self.log.append(('government', kind.GetNameNoTooltip)),
                         GetExtraAcceptEffectDescription='Bjorn se convierte en tu vasallo')
        window.actions['SelectDefaultGovernmentType'] = lambda: self.log.append('default')
        h = self.open(ic.GRANT_SHEET, ic.GRANT, window)
        lines = self.read(h)
        self.assertEqual(lines, [
            'Enviar, a Bjorn.', 'Selecciona títulos.', 'Condado de Dover.', 'GRANT_REVOKE_TITLES_FILTER_LABEL, desactivado.',
            'GRANT_REVOKE_TITLES_NEW_DOMAIN_LABEL 5/6.', 'GRANT_AS_GOVERNMENT_TYPE.', 'Gobierno predeterminado.',
            'Feudal, elegido.', 'Tribal, no disponible.', 'Pierde el condado.', 'Bjorn se convierte en tu vasallo.',
            'Enviar: Ctrl+Intro.'])
        for _ in range(3):
            h.speak('_up')
        h.press('confirm')
        self.assertEqual((self.log, h.announce()), ([], 'Solo condados.'))
        h.press('_up')
        h.press('confirm')
        self.assertEqual((self.log, h.announce()), ([('government', 'Feudal')], 'Elegido: Feudal.'))
        h.press('_up')
        h.press('confirm')
        self.assertEqual((self.log[-1], h.announce()), ('default', 'Elegido: Gobierno predeterminado.'))
        for _ in range(3):
            h.press('_up')
        h.press('confirm')
        self.assertEqual((self.log[-1], h.announce()), ('filter', 'Activado.'))

    def test_blackmail_and_expose(self):
        class Secret(Obj):
            @property
            def OnClick(item):
                self.log.append(('secret', item.GetSecret.GetName))
                item.IsSelected = True
        secrets = [Secret(GetSecret=Obj(GetName='Adulterio'), IsSelected=False, IsEnabled=True, GetTooltip='', IsWeakHook=True,
                          IsStrongHook=False),
                   Secret(GetSecret=Obj(GetName='Asesinato'), IsSelected=False, IsEnabled=False, GetTooltip='Ya chantajeado',
                          IsWeakHook=False, IsStrongHook=True)]
        window = Actions(actions={}, IsBlackmail=True, GetDescription='Elige un secreto', HasSecrets=True, GetSecretItems=secrets)
        h = self.open(ic.BLACKMAIL_SHEET, ic.BLACKMAIL, window)
        lines = self.read(h)
        self.assertEqual(lines[:4], ['Enviar, de Bjorn.', 'Elige un secreto.', 'Adulterio, daría un anzuelo débil.',
                                     'Asesinato, no disponible, daría un anzuelo fuerte.'])
        self.assertEqual(lines[-2:], ['Aceptará, puntuación +12.', 'Enviar: Ctrl+Intro.'])
        # Exponer: otro título y otro botón; el juego no muestra respuesta.
        window.IsBlackmail = False
        h = self.open(ic.BLACKMAIL_SHEET, ic.BLACKMAIL, window)
        lines = self.read(h)
        self.assertEqual((lines[0], lines[2]), ('INTRIGUE_WINDOW_EXPOSE_TITLE, de Bjorn.', 'Adulterio.'))
        self.assertEqual(lines[-1], 'INTRIGUE_WINDOW_SECRET_EXPOSE: Ctrl+Intro.')
        self.assertFalse([x for x in lines if 'Aceptará' in x])

    def test_council_post(self):
        def item(name, who, main=True):
            task = Obj(GetPositionName=name, GetCouncillor=who, HasMainSkill=main,
                       GetPositionType=Obj(GetCouncillorModifierDescFor=lambda c: f'Ventajas de {name}'))

            class Item(Obj):
                @property
                def Select(row):
                    self.log.append(('post', name))
                    window.__dict__.update(HasSelectedTask=True, GetSelectedTask=task)
            return Item(GetActiveCouncilTask=task)
        window = Actions(actions={}, HasSelectedTask=False, GetSelectedTask=None, CanSendOffer=False,
                         GetSkillItemForPosition=lambda kind: Obj(GetName='Diplomacia', GetValue=12))
        env = environment((), [])
        me = env['GetPlayer']
        window.AccessPositions = [item('Canciller', NOBODY), item('Mariscal', person('Ylva', 3)), item('Capellán', me, False)]
        me.IsValid = True
        h = self.open(ic.COUNCIL_SHEET, ic.COUNCIL, window)
        h.e.environment['GetPlayer'] = me
        h.settle()
        self.assertEqual(self.read(h), [
            'Enviar, a Bjorn.', 'COUNCIL_TASK_INTERACTION_WINDOW_SELECT_TASK.',
            'Canciller, tu Diplomacia 12. COUNCIL_TASK_INTERACTION_VACANT.', 'Mariscal, tu Diplomacia 12. Actual: Ylva.',
            'Capellán. COUNCIL_TASK_INTERACTION_CURRENT_YOU.', 'Aceptará, puntuación +12.', 'INTERACTION_COST 50 de oro.',
            'Enviar. No disponible: Falta elegir.'])
        for _ in range(3):
            h.speak('_up')
        h.press('confirm')                              # el propio puesto está deshabilitado en el juego
        self.assertEqual((self.log, h.announce()), ([], 'COUNCIL_TASK_INTERACTION_CURRENT_YOU.'))
        h.press('_up')
        h.press('confirm')
        self.assertEqual(self.log, [('post', 'Mariscal')])
        h.settle()
        self.assertEqual(h.publish().speech, 'Mariscal, elegido, tu Diplomacia 12. Actual: Ylva.')
        h.press('_up')
        self.assertEqual(h.speak('_up'), 'Puesto elegido: Mariscal.')

    def test_court_post_reads_the_aptitude_of_who_would_hold_it(self):
        kind = Obj(GetEmployerSalaryTextFor=lambda c: '1 de oro', GetEmployerSalaryBreakdownFor=lambda c: 'Desglose',
                   CalcTriggeredNameNoTooltip=lambda owner: 'Médico')

        class Item(Obj):
            @property
            def Select(row):
                self.log.append('position')
                window.__dict__.update(HasSelectedPosition=True, GetSelectedPosition=kind)
        window = Actions(actions={}, HasSelectedPosition=False, GetSelectedPosition=None, GetCourtOwner=Obj(),
                         AccessPositions=[Item(GetCourtPosition=kind, GetPositionName='Médico')])
        self.me.GetCourtPositionAptitude = lambda what: 'Buena'
        self.other.GetCourtPositionAptitude = lambda what: 'Mala'
        self.other.GetLiege = Obj()
        h = self.open(ic.COURT_SHEET, ic.COURT, window)
        self.assertEqual(self.read(h), [
            'Enviar, a Bjorn.', 'COURT_TASK_INTERACTION_WINDOW_SELECT_TASK.', 'Médico, aptitud Buena, salario 1 de oro.',
            'Usar anzuelo, desactivada.', 'Aceptará, puntuación +12.', 'Enviar: Ctrl+Intro.'])
        self.other.GetLiege = h.e.environment['GetPlayer']
        for _ in range(3):
            h.press('_up')
        self.assertEqual(h.publish().speech, 'Médico, aptitud Mala, salario 1 de oro.')
        h.press('confirm')
        h.settle()
        self.assertEqual((self.log, h.publish().speech), (['position'], 'Médico, elegido, aptitud Mala, salario 1 de oro.'))

    def test_the_five_windows_are_generated_with_their_send_button_ceded(self):
        _, windows = ic.build(GAME, (GUI / 'hud.gui').read_text(encoding='utf-8-sig'), SESSION, BINDINGS)
        self.assertEqual(sorted(windows), sorted(w[0].removeprefix('game/') for w in ic.WINDOWS))
        guard = ic.SHEET.ceded_guard()
        for source, root, _, variant in ic.WINDOWS:
            with self.subTest(window=root):
                self.assertEqual(variant.variables(), ic.SHEET.variables())
                tree = parse(windows[source.removeprefix('game/')])
                block = next(b for b in tree.children if b.get('name') == root)
                names = {b.get('name') for b in block.descendants()}
                self.assertLessEqual({'aac_ic_beat', 'aac_ic_confirm0'}, names)
                sends = [b for b in block.descendants() if not (b.get('name') or '').startswith('aac_')
                         and b.get('onclick') == f'[{variant.root}.Send]']
                self.assertEqual(len(sends), 1)
                self.assertIn(guard, sends[0].get('enabled'))
        # Consejo y corte no tienen panel de efectos: ningún salto puede llevar a una pestaña que no existe.
        for variant in (ic.COUNCIL_SHEET, ic.COURT_SHEET):
            self.assertNotIn('effects_tab', variant.window_widgets(SESSION))


if __name__ == '__main__':
    unittest.main()
