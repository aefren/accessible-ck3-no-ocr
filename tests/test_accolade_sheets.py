"""0.19.0: crear galardón (AACAC1), un galardón (AACAV1) y añadirle un atributo (AACAB1)."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'companion'), str(ROOT / 'tests')]
from build_mod import GAME  # noqa: E402
import accolade_attribute_sheet as ab  # noqa: E402
import accolade_sheet as av  # noqa: E402
from character_sheet_model import CharacterSheetMessage, clean_sheet_text  # noqa: E402
import voice_text  # noqa: E402
import create_accolade_sheet as ac  # noqa: E402
from gui_source import parse  # noqa: E402
from sheet_engine import key_bindings  # noqa: E402
from sheet_harness import Obj, number  # noqa: E402
from test_knights_sheet import LOC, knight as listed_knight  # noqa: E402
from test_main_tab_sheets import Logged, environment, harness, player  # noqa: E402

GUI = GAME / 'game/gui'
BINDINGS = key_bindings((GUI / 'shortcuts.shortcuts').read_text(encoding='utf-8-sig'))
TEXTS = {**LOC, 'CREATE_ACCOLADE': 'Crear galardón', 'CREATE_ACCOLADE_SELECT_KNIGHT': 'Elige el caballero',
         'KNIGHTS_SUBHEADER': 'Cortesanos y vasallos viables', 'CREATE_ACCOLADE_TYPES': 'Atributos disponibles:',
         'ACCOLADE_HISTORY': 'Historia del galardón', 'RETIRE_ACCOLADE': 'Retirar galardón', 'CLOSE_LABEL': 'Cerrar',
         'ACCOLADE_ATTRIBUTE_SELECTION_CONFIRM': 'Añadir atributo'}


def knight(name, ident, **values):
    """Sin tierras salvo que se diga: el título principal nulo contesta IsBarony, que la fila nativa lee siempre."""
    return listed_knight(name, ident, **{**dict(HasLandedTitles=False, GetPrimaryTitle=Obj(IsBarony=False, GetNameNoTooltip='')), **values})


class Null(Obj):
    """Caballero, atributo o tropa sin elegir: solo se le puede preguntar IsValid. Leer otra cosa cerraría CK3."""

    def __init__(self):
        super().__init__(IsValid=False)

    def __getattr__(self, name):
        raise AssertionError(f'Lectura de un objeto nulo: {name}')


def kind(name, maa=''):
    return Obj(IsValid=True, GetNameNoTooltip=name, BuildEffects=f'Efectos de {name}',
               GetMaaUnlock=Obj(IsValid=True, GetNameNoTooltip=maa) if maa else Null())


def common(log, **values):
    env = environment((), log, GetDataModelSize=len, ObjectsEqual=lambda a, b: a is b, NotZero=bool,
                      GreaterThanOrEqualTo_int32=lambda a, b: number(a) >= number(b), StringIsEmpty=lambda text: not text,
                      OpenGameViewData=lambda name, data: log.append((name, data)), OpenGameView=lambda name: log.append((name,)),
                      GetDefine=lambda group, key: '(int32)3', GetPlayer=player(IsValid=True, GetPlayerHeir=None), **values)
    env['Localize'] = lambda key: TEXTS.get(key, key)
    env['SelectLocalization'] = lambda condition, yes, no: yes if condition else no
    return env


class View(Logged):
    """Vista del juego: cada acción sin argumentos apunta su nombre y ejecuta su efecto."""

    def __getattr__(self, name):
        if name in self.__dict__.get('effects', {}):
            self.log.append(name)
            self.effects[name]()
            return None
        raise AttributeError(f'Atributo no simulado: {name}')


class CreateAccoladeTests(unittest.TestCase):
    CONTEXTS = {'MilitaryView.GetKnights': 'Character', 'CreateAccoladeView.GetPotentialTypes': 'AccoladeType',
                'KnightsView.GetPotentialAccoladeTypes( Character.Self )': 'AccoladeType'}
    DATACONTEXTS = {'CreateAccoladeView.AccessKnightsView': 'KnightsView', 'CreateAccoladeView.GetSelectedKnight': 'Character',
                    'CreateAccoladeView.GetSelectedInitialType': 'AccoladeType'}

    def build(self, knights=None, can=True):
        log = self.log = []
        self.types = [kind('Arquero', 'Arqueros'), kind('Matamonstruos')]
        # Como en la partida c5db9c89: un conde (título superior), cortesanos con poca proeza y un invitado con 9.
        earl = knight('Donnchad', 2, serving=True, HasLandedTitles=True, GetPrimaryTitle=Obj(IsBarony=False, GetNameNoTooltip='Athlone'))
        weak = knight('Carlus', 3, serving=True, prowess=7)
        guest = knight('Fiachnae', 4, guest=True, prowess=9)
        knights = [earl, weak, guest] if knights is None else knights
        self.people = knights
        view = View(log=log, GetSelectedKnight=Null(), GetSelectedInitialType=Null(), IsRenaming=False, GetAccoladeName='Los Lobos',
                    GetPotentialTypes=self.types, CanCreateAccolade=can, GetCreateAccoladeTooltip='Coste: 100 de prestigio')
        view.__dict__['effects'] = {
            'CreateAccolade': lambda: None, 'Close': lambda: None,
            'ToggleRenaming': lambda: view.__dict__.update(IsRenaming=not view.IsRenaming)}

        def choose(who):
            log.append(('elegir', who.GetNameNoTooltip))
            view.__dict__.update(GetSelectedKnight=who, GetSelectedInitialType=self.types[0])
        view.__dict__.update(SetSelectedKnight=choose, AccessKnightsView=Obj(
            HasPotentialAccolade=lambda who: True, GetPotentialAccoladeTypes=lambda who: self.types,
            CanBeAcclaimedKnight=lambda who: True, CanBeAcclaimedKnightDesc=lambda who: 'Ya tiene un galardón'),
            SetSelectedInitialType=lambda t: view.__dict__.update(GetSelectedInitialType=t))
        self.view = view
        military = Obj(GetKnights=knights, GetCharacter=Obj(GetID=1), SetKnightForced=lambda c: log.append(('forced', c.GetNameNoTooltip)),
                       SetKnightDisallowed=lambda c: None, SetKnightDefault=lambda c: None)
        h = harness(self, ac, self.CONTEXTS, self.DATACONTEXTS, **common(log, CreateAccoladeView=view, MilitaryView=military))
        h.e.values['aac_ac_open'] = 'yes'
        h.claim()
        return h

    def reach_guest(self, h):
        self.assertEqual(h.speak(), 'Crear galardón. Elige el caballero.')
        self.assertIn('Cortesanos y vasallos viables. Intro: elegir', h.speak('_down'))
        return h.speak('_down')

    def test_only_native_candidates_are_listed(self):
        h = self.build()
        text = self.reach_guest(h)
        self.assertEqual(text, 'Fiachnae, Tu cortesano, proeza 9, Ctrl+Intro: Reclutar.')
        # Derecha: los atributos del tooltip de su icono.
        self.assertIn('Arquero', h.speak('_right'))
        self.assertIn('Matamonstruos', h.speak('_right'))
        self.assertEqual(h.speak('_down'), 'Volver a Caballeros. Intro.')

    def test_an_unavailable_candidate_says_the_reason_in_its_row(self):
        h = self.build()
        self.view.AccessKnightsView.__dict__.update(CanBeAcclaimedKnight=lambda who: False,
                                                    CanBeAcclaimedKnightDesc=lambda who: 'No sirve como caballero')
        self.assertEqual(self.reach_guest(h), 'Fiachnae, Tu cortesano, proeza 9, no disponible: No sirve como caballero, Ctrl+Intro: Reclutar.')

    def test_choose_name_type_and_create(self):
        h = self.build()
        self.reach_guest(h)
        h.press('confirm')
        self.assertEqual(self.log, [('elegir', 'Fiachnae')])
        self.assertEqual(h.announce(), 'Elegido: Fiachnae.')
        h.settle()
        self.assertEqual(h.speak(), 'Caballero elegido: Fiachnae, Tu cortesano, proeza 9.')
        self.assertEqual(h.speak('_down'), 'Nombre: Los Lobos. Intro: cambiarlo.')
        self.assertEqual(h.speak('_down'), 'Atributo inicial: Arquero.')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True), 'Efectos de Arquero')
        self.assertEqual(h.speak('_down'), 'Ctrl+Intro: Reclutar.')
        self.assertEqual(h.speak('_down'), 'Atributos disponibles:')
        self.assertIn('Arquero, elegido, desbloquea hombres de armas: Arqueros', h.speak('_down'))
        self.assertIn('Matamonstruos', h.speak('_down'))
        h.press('confirm')
        self.assertIs(self.view.GetSelectedInitialType, self.types[1])
        self.assertEqual(h.announce(), 'Elegido: Matamonstruos.')
        self.assertEqual(h.speak('_down'), 'Cancelar y elegir otro caballero. Intro o B.')
        self.assertEqual(h.speak('_down'), 'Crear galardón: Ctrl+Intro.')
        h.press('_ctrl_return', IsCtrlDown=True)
        self.assertEqual(self.log[-1], 'CreateAccolade')

    def test_create_refused_says_why(self):
        h = self.build(can=False)
        self.reach_guest(h)
        h.press('confirm')
        h.settle()
        h.speak()
        for _ in range(8):
            text = h.speak('_down')
        self.assertEqual(text, 'Crear galardón, no disponible. Mayús+V lee el motivo.')
        h.press('_ctrl_return', IsCtrlDown=True)
        self.assertEqual(h.announce(), 'Coste: 100 de prestigio.')
        self.assertNotIn('CreateAccolade', self.log)

    def test_cancel_returns_to_the_candidates(self):
        h = self.build()
        self.reach_guest(h)
        h.press('confirm')
        h.settle()
        h.speak()
        # Cancelar (Intro, o la B nativa) reabre la misma vista sin caballero.
        self.view.__dict__.update(GetSelectedKnight=Null(), GetSelectedInitialType=Null())
        h.settle()
        self.assertEqual(h.speak(), 'Crear galardón. Elige el caballero.')

    def test_renaming_moves_the_keys_to_the_field(self):
        h = self.build()
        self.reach_guest(h)
        h.press('confirm')
        h.settle()
        h.speak()
        h.speak('_down')
        h.press('confirm')
        h.settle()
        self.assertEqual(h.speak(), 'Escribe el nombre del galardón. Intro termina y Escape cancela.')
        live = [b for b, c in h.live() if b.kind == 'button' and any(p.key == 'shortcut' and p.value in ('_up', '_down', '_shift_v', '_alt_v')
                for p in b.properties) and h.evaluate(b.get('enabled'), **c)]
        self.assertEqual(live, [])
        self.view.__dict__.update(IsRenaming=False, GetAccoladeName='Los Osos')
        h.settle()
        self.assertEqual(h.speak(), 'Nombre: Los Osos. Intro: cambiarlo.')

    def test_a_courtier_says_and_changes_the_permission(self):
        h = self.build(knights=[knight('Bjorn', 5, serving=True)])
        self.assertIn('Permitir marcado', self.reach_guest(h))
        h.press('confirm')
        h.settle()
        h.speak()
        for _ in range(3):
            text = h.speak('_down')
        self.assertEqual(text, 'Permisos: Permitir. Ctrl+Intro: cambiar.')
        h.press('_ctrl_return', IsCtrlDown=True)
        self.assertEqual(self.log[-1], ('forced', 'Bjorn'))

    def test_mirror_marks_whether_there_is_a_candidate(self):
        for knights, expected in ((None, 'yes'), ([knight('Carlus', 3, prowess=7)], 'no'), ([], 'no')):
            h = self.build(knights=knights)
            writes = lambda b, text: any(p.key == 'on_finish' and text in p.value for p in b.properties)
            blocks = [b for b in parse(ac.candidate_mirror()).descendants() if b.kind == 'state']
            mark = [b for b in blocks if writes(b, ac.CANDIDATE)]
            settle = [b for b in blocks if writes(b, f"'{ac.SOME}'")]
            self.assertEqual((len(mark), len(settle)), (1, 1))
            for who in self.people:
                h.execute(mark[0], Character=who, KnightsView=self.view.AccessKnightsView)
            h.execute(settle[0])
            self.assertEqual(h.e.values[ac.SOME], expected)

    def test_no_candidates_is_said(self):
        h = self.build(knights=[knight('Carlus', 3, prowess=7)])
        h.speak()
        h.e.values[ac.SOME] = 'no'   # lo fija candidate_mirror cuando ninguna fila cumple la condición nativa
        self.assertIn('Ninguno puede recibir un galardón ahora', h.speak('_down'))
        self.assertIn('proeza 8 o más', h.speak('_shift_v', IsShiftDown=True))
        self.assertEqual(h.speak('_down'), 'Volver a Caballeros. Intro.')


class AccoladeTests(unittest.TestCase):
    CONTEXTS = {'AccoladeView.GetAccolade.GetObtainedAccoladeTypes': 'ObtainedAccoladeType', 'AccoladeView.GetTraits': 'Trait',
                'AccoladeView.GetProgressBar.GetItems': 'ComplexBarItem', 'AccoladeView.GetAccolade.GetHistory': 'AccoladeHistoryEntry'}
    DATACONTEXTS = {'AccoladeView.GetAccolade': 'Accolade', 'Accolade.GetAcclaimedKnight': 'Character',
                    'AccoladeView.GetProgressBar': 'ComplexBar', 'AccoladeHistoryEntry.GetAcclaimedKnight': 'Character'}

    def build(self, points=1, level=1):
        log = self.log = []
        who = knight('Fiachnae', 4, acclaimed=True, prowess=9, GetFullNameNoTooltip='Fiachnae de Ulster', IsPlayer=False)
        obtained = Obj(GetType=kind('Arquero'), GetLevel=level)
        items = [Obj(IsVisible=True, index=n) for n in range(2)]

        def next_effects(kind_):
            self.assertLess(kind_.GetLevel, 3, 'Efectos de un nivel que no existe')
            return 'Más daño'
        accolade = self.accolade = View(
            log=log, IsValid=True, GetID=44, GetNameNoTooltip='Los Lobos', GetAcclaimedKnight=who, GetObtainedAccoladeTypes=[obtained],
            GetAvailableLevelUpPoints=points, GetCurrentRankNumber=1, GetGlory=120, GetGloryForNextUnlock=300,
            BuildActiveEffectsForType=lambda t: 'Daño +10%', BuildNextRankEffectsForType=next_effects,
            GetComplexBarRankTooltip=lambda i: f'Tooltip {i}', GetHistory=[Obj(GetAcclaimedKnight=who, GetAcclaimedDate=Obj(GetString='3 sept 1075'))],
            effects={'DestroyAccolade': lambda: None})
        view = self.view = View(
            log=log, GetAccolade=accolade, IsRenaming=False, IsShowingHistory=False, HasAnyRelevantTraits=False, GetTraits=[],
            GetProgressBar=Obj(GetItems=items, GetIndexOfItem=lambda item: item.index), GetAccoladeSquireQuality='Buenos',
            GetAccoladeSquireQualityBreakdown='Base 10', LevelUpAccoladeType=lambda t: log.append(('mejorar', t.GetType.GetNameNoTooltip)))
        view.__dict__['effects'] = {'ToggleHistory': lambda: view.__dict__.update(IsShowingHistory=not view.IsShowingHistory),
                                    'OpenAttributeSelectorWindow': lambda: None, 'Close': lambda: None, 'ToggleRenaming': lambda: None}
        h = harness(self, av, self.CONTEXTS, self.DATACONTEXTS, **common(
            log, AccoladeView=view, GetNumberOfValidInteractionsWithFilter=lambda c, f: 2,
            ToggleFilteredCharacterInteractionMenu=lambda c, f: log.append(('menu', f))))
        h.e.values['aac_av_open'] = 'yes'
        h.claim()
        return h

    def test_reads_in_screen_order(self):
        h = self.build()
        self.assertEqual(h.speak(), 'Galardón: Los Lobos. Intro: cambiar el nombre.')
        self.assertIn('Caballero aclamado: Fiachnae de Ulster, proeza 9', h.speak('_down'))
        self.assertEqual(h.speak('_down'), 'Interacciones con el caballero aclamado: 2. Intro: abrirlas.')
        self.assertIn('Arquero, nivel 1 de 3. Ctrl+Intro: mejorar', h.speak('_down'))
        self.assertIn('Nivel siguiente: Más daño', h.speak('_shift_v', IsShiftDown=True))
        h.press('_ctrl_return', IsCtrlDown=True)
        self.assertEqual(self.log[-1], ('mejorar', 'Arquero'))
        texts = [h.speak('_down') for _ in range(9)]
        self.assertEqual(texts, [
            'Añadir un atributo. Intro: ver la lista.', 'Rango 1, gloria 120.', 'Atributos sin usar: 1.', 'Rango 1, alcanzado.',
            'Rango 2, sin alcanzar.', 'Escuderos: Buenos.', 'Historia del galardón. Intro: abrirla.', 'Retirar galardón: Ctrl+Intro.',
            'Volver a Caballeros. Intro.'])
        h.press('confirm')
        self.assertEqual(self.log[-2:], ['Close', ('knights',)])

    def test_top_level_never_reads_the_next_one(self):
        h = self.build(level=3)
        h.speak()
        for _ in range(3):
            text = h.speak('_down')
        self.assertIn('Arquero, nivel 3 de 3', text)
        self.assertNotIn('mejorar', text)
        h.press('_ctrl_return', IsCtrlDown=True)
        self.assertIn('No se puede mejorar', h.announce())

    def test_history_replaces_the_window_and_returns(self):
        h = self.build()
        h.speak()
        self.view.__dict__['IsShowingHistory'] = True
        h.settle()
        self.assertIn('Historia del galardón', h.speak())
        self.assertIn('Fiachnae, proeza 9. Caballero aclamado desde el 3 sept 1075', h.speak('_down'))
        self.assertEqual(h.speak('_down'), 'Volver al galardón. Intro.')
        h.press('confirm')
        h.settle()
        self.assertIn('Historia del galardón. Intro: abrirla', h.speak())


class AttributeTests(unittest.TestCase):
    def build(self):
        log = self.log = []
        good, bad = kind('Arquero'), kind('Jinete')
        good.__dict__['GetKnightValidForAccoladeTypeDesc'] = lambda accolade: ''
        bad.__dict__['GetKnightValidForAccoladeTypeDesc'] = lambda accolade: 'Necesita el rasgo Jinete'
        view = self.view = View(log=log, GetAccolade=Obj(
            IsValid=True, GetID=44, GetNameNoTooltip='Los Lobos', GetAvailableLevelUpPoints=1, MakeAddAccoladeTypeCommand=lambda t: t),
            GetSelectedType=Null(), GetOtherAttributes=[bad, good])
        view.__dict__.update(OnClick=lambda t: view.__dict__.update(GetSelectedType=t),
                             effects={'ConfirmSelection': lambda: None, 'Close': lambda: None})
        h = harness(self, ab, {'AccoladeAttributeSelectionView.GetOtherAttributes': 'AccoladeType'},
                    {'AccoladeAttributeSelectionView.GetAccolade': 'Accolade', 'AccoladeAttributeSelectionView.GetSelectedType': 'AccoladeType'},
                    **common(log, AccoladeAttributeSelectionView=view, IsValidCommand=lambda command: command.IsValid))
        h.e.values['aac_ab_open'] = 'yes'
        h.claim()
        return h

    def test_pick_and_confirm(self):
        h = self.build()
        self.assertEqual(h.speak(), 'Añadir un atributo a Los Lobos. Intro: elegir.')
        self.assertIn('Jinete, no disponible', h.speak('_down'))
        h.press('confirm')
        self.assertEqual(h.announce(), 'Necesita el rasgo Jinete.')
        self.assertIn('Arquero', h.speak('_down'))
        self.assertEqual(h.speak('_down'), 'Añadir atributo: elige antes un atributo.')
        h.speak('_up')
        h.press('confirm')
        self.assertEqual(h.announce(), 'Elegido: Arquero.')
        self.assertEqual(h.speak('_down'), 'Añadir atributo Arquero: Ctrl+Intro.')
        h.press('_ctrl_return', IsCtrlDown=True)
        self.assertEqual(self.log, ['ConfirmSelection'])


class SpeechTests(unittest.TestCase):
    """0.19.1, sesión d736b019: títulos dichos dos veces y motivo de un candidato."""

    @staticmethod
    def said(label, text, notice='category'):
        return CharacterSheetMessage('s', 1, 1, notice, False, 'c', 'scalar', -1, 0, label, '', text).speech

    def test_a_category_is_not_repeated_by_its_first_item(self):
        self.assertEqual(self.said('Knight Permissions', 'Knight Permissions. Set your rules'), 'Knight Permissions. Set your rules.')
        self.assertEqual(self.said('Knights', 'Knights: 6 of 7'), 'Knights: 6 of 7.')
        self.assertEqual(self.said('Create Accolade', 'Create Accolade. Select your Knight'), 'Create Accolade. Select your Knight.')
        self.assertEqual(self.said('Accolades', 'Knights and Accolades'), 'Accolades. Knights and Accolades.')
        self.assertEqual(self.said('Knight', 'Knights: 6 of 7'), 'Knight. Knights: 6 of 7.')

    def test_the_reason_drops_the_warning_icon(self):
        native = '\x15indent_newline:0 \x15!\x15indent_newline:6 \x16warning_icon! \x15X This character does not serve as a Knight\x15!'
        with voice_text.speaking('english'):
            text = clean_sheet_text(f'Fiachnae, prowess 9, not available: {native}, Ctrl+Enter: Recruit to Court')
        self.assertEqual(' '.join(text.split()).replace(' ,', ','),
                         'Fiachnae, prowess 9, not available: This character does not serve as a Knight, Ctrl+Enter: Recruit to Court')


class WindowTests(unittest.TestCase):
    def test_name_row_turns_on_the_typing_echo_in_both_languages(self):
        from main import is_typing
        import gui_text
        spanish = 'Escribe el nombre del galardón. Intro termina y Escape cancela'
        for window in ('create_accolade_sheet', 'accolade_sheet'):
            for text, language in ((spanish, 'spanish'), (gui_text.PHRASES[spanish], 'english')):
                with voice_text.speaking(language):
                    self.assertTrue(is_typing(Obj(window=window, name=text)), (window, language))
                    self.assertFalse(is_typing(Obj(window=window, name='Nombre: Los Lobos. Intro: cambiarlo')))

    def test_audit_and_ceded_enter(self):
        for module in (ac, av, ab):
            source = module.SHEET.announce_native((GAME / module.SOURCE).read_text(encoding='utf-8-sig'), GUI, BINDINGS)
            self.assertEqual(module.SHEET.audit(source, GUI, BINDINGS), [], module.__name__)
        source = ac.SHEET.announce_native((GAME / ac.SOURCE).read_text(encoding='utf-8-sig'), GUI, BINDINGS)
        create = next(b for b in parse(source).descendants() if b.kind == 'button_primary')
        self.assertIn('CreateAccoladeView.CanCreateAccolade, Or(Not(', create.get('enabled'))

    def test_adapted_windows(self):
        for module, view in ((ac, 'CreateAccoladeView'), (av, 'AccoladeView')):
            adapted = module.adapt_window((GAME / module.SOURCE).read_text(encoding='utf-8-sig'), 'sesion')
            self.assertEqual(adapted.count('focus_on_visible = yes'), 1)
            blocks = list(parse(adapted).descendants())
            closing = [b for b in blocks if b.get('enabled') == f'[Not({view}.IsRenaming)]']
            self.assertTrue(any(any(p.value == f'[{view}.Close]' for p in b.properties) for b in closing), view)
        adapted = ac.adapt_window((GAME / ac.SOURCE).read_text(encoding='utf-8-sig'), 'sesion')
        mirror = next(b for b in parse(adapted).descendants() if b.get('name') == 'aac_ac_candidate_mirror')
        self.assertEqual(mirror.get('datamodel'), '[MilitaryView.GetKnights]')


if __name__ == '__main__':
    unittest.main()
