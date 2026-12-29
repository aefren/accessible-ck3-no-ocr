"""Caballeros y galardones (knight_view, AACKN1): la ventana entera en 0.19.0; lista y permisos desde 0.4.4."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'companion'), str(ROOT / 'tests')]
from build_mod import GAME  # noqa: E402
import knights_sheet as kn  # noqa: E402
from sheet_engine import key_bindings  # noqa: E402
from sheet_harness import Obj  # noqa: E402
from test_courtier_item import courtier  # noqa: E402
from test_main_tab_sheets import Logged, environment, harness, player  # noqa: E402

GUI = GAME / 'game/gui'
BINDINGS = key_bindings((GUI / 'shortcuts.shortcuts').read_text(encoding='utf-8-sig'))
LOC = {'KNIGHTS_VIEW_FORCE': 'Obligar', 'KNIGHTS_VIEW_ALLOW': 'Permitir', 'KNIGHTS_VIEW_FORBID': 'Prohibir',
       'KV_HEADER': 'Caballeros', 'KV_HEADER_ACCOLADES': 'Caballeros y galardones', 'KNIGHT_EFFECTIVENESS': 'Eficacia: 200%',
       'KNIGHT_PERMISSIONS_SHORT': 'Permisos', 'KNIGHT_PERMISSIONS_TITLE': 'Permisos de caballero',
       'YOUR_KNIGHT_PERMISSIONS': 'Fija tus reglas', 'MINIMUM_PROWESS': 'Destreza mínima', 'DYNASTY_HOUSE': 'Casa',
       'game_concept_vassals': 'Vasallos', 'FAMILY_RELATIONS_KP': 'Familia y relaciones', 'game_concept_player_heir': 'Heredero',
       'LOCKED_ACCOLADE_SLOT_INFO': 'Se desbloquea con innovaciones', 'CHARACTER_RESET_FILTERS': 'Predeterminados',
       'CANNOT_FORBID_ACCLAIMED_KNIGHT': 'No puedes prohibirle a un caballero aclamado'}
CONTEXTS = {'MilitaryView.GetKnights': 'Character', 'MilitaryView.GetCharacter.GetAccolades': 'Accolade',
            kn.SLOTS.datamodel: 'Character', "GetNullCharacterDataModel('(int32)1')": 'Character',
            'KnightsView.GetHouseFilterOptions': 'KnightPermissionHouseFilterOption',
            'KnightsView.GetVassalFilterOptions': 'KnightPermissionVassalFilterOption'}
DATACONTEXTS = {'Accolade.GetAcclaimedKnight': 'Character', 'GetPlayer.GetCulture': 'Culture', 'Culture.GetMartial': 'CulturePillar',
                "GetDecisionWithKey('invite_knights_decision')": 'Decision',
                "GetDecisionWithKey('recruit_from_nomadic_capital_decision')": 'Decision'}


def knight(name, ident, state='default', acclaimed=False, guest=False, serving=False, prowess=12, **values):
    return courtier(name, ident, **{**dict(
        GetNameNoTooltip=name, GetRelationToString=lambda other: 'Tu cortesano', GetSkill=lambda skill: prowess, GetProwess=prowess,
        IsAcclaimedKnight=acclaimed, IsKnight=serving, IsGuest=guest, IsKnightForced=state == 'forced',
        IsKnightDefault=state == 'default', IsKnightDisallowed=state == 'disallowed', GetPlayableFrameTooltip='',
        IsPlayerInteractionValid=lambda key: True, IsPlayerInteractionShown=lambda key: True,
        GetPlayerInteractionName=lambda key: 'Reclutar', GetPlayerInteractionTooltip=lambda key: 'Emplear en la corte',
        OpenPlayerInteraction=lambda key: None), **values})


class Permissions(Obj):
    """Permisos con sus casillas; leer una acción sin argumentos la ejecuta, como un onclick."""

    def __getattr__(self, name):
        if name.startswith('ToggleAllow'):
            key = 'GetAllow' + name.removeprefix('ToggleAllow')
            self.__dict__[key] = not self.__dict__[key]
            self.__dict__['IsDefault'] = False
            return None
        if name == 'ResetToDefault':
            self.__dict__.update({f'GetAllow{flag}': True for flag in kn.FLAGS}, GetMinProwess=0, IsDefault=True)
            return None
        raise AttributeError(f'Atributo no simulado: {name}')

    def AdjustMinProwess(self, amount):
        self.__dict__.update(GetMinProwess=max(0, self.GetMinProwess + int(amount.removeprefix('(int32)'))), IsDefault=False)


class KnightsTests(unittest.TestCase):
    def build(self, slots=1, free=1, accolades=(), knights=None, dlc=True, candidates=True, invite=True):
        self.log, self.opened = [], []
        log = self.log
        self.knights = knights or [knight('Bjorn', 2, serving=True), knight('Ulf', 3, 'forced', acclaimed=True)]
        owner = Obj(Custom=lambda key: 'Caballeros válidos', GetNumAccoladeSlots=slots, GetNumAccolades=len(accolades),
                    GetNumFreeAccoladeSlots=free, GetAccolades=list(accolades), GetNumAccoladeSlotsBreakdown='Base 1', GetID=1)
        view = Obj(GetKnights=self.knights, GetCharacter=owner,
                   SetKnightForced=lambda c: log.append(('forced', c.GetNameNoTooltip)),
                   SetKnightDisallowed=lambda c: log.append(('disallowed', c.GetNameNoTooltip)),
                   SetKnightDefault=lambda c: log.append(('default', c.GetNameNoTooltip)))
        self.permissions = Permissions(GetMinProwess=0, IsDefault=True, GetHouseFilterIndex=1, GetVassalFilterIndex=0,
                                       **{f'GetAllow{flag}': True for flag in kn.FLAGS})
        option = lambda name: Obj(GetName=name, GetDescription='')
        knights_view = Logged(GetKnightPermissions=self.permissions, HasCachedPotentialAcclaimedKnights=candidates,
                              GetAccoladeSlotTooltip=lambda who: 'Crear galardón. Coste: 100 de prestigio',
                              GetHouseFilterOptions=[option('Todas'), option('Solo tu casa')],
                              GetVassalFilterOptions=[option('Todos'), option('Ninguno')], log=log, actions={'Close': ('close',)})
        decision = lambda key: Obj(IsShownForPlayer=invite and key == 'invite_knights_decision', IsPossibleForPlayer=True,
                                   GetTitleForPlayer='Invitar caballeros', GetDescriptionForPlayer='Busca caballeros', Self=key)
        env = environment((), self.opened, MilitaryView=view, KnightsView=knights_view, GetKnightCount=lambda c: 2,
                          GetKnightLimit=lambda c: 6, GetDataModelSize=len, GetDecisionWithKey=decision,
                          GetKnightLimitBreakdown=lambda who: 'Base 3, título 3', GetDefine=lambda group, key: '(int32)5',
                          NotZero=bool, ObjectsEqual=lambda a, b: a is b, OpenGameViewData=lambda name, data: log.append((name, data)),
                          GetPlayer=player(IsValid=True, GetPlayerHeir=None, GetCulture=Obj(MakeScope=None, GetNameNoTooltip='Irlandesa', GetMartial=Obj(GetNameNoTooltip='Solo hombres')),
                                           GetFaith=Obj(HasDoctrine=lambda kind: True), GetRite=Obj()),
                          HasDlcFeature=lambda key: dlc if key == 'accolades' else True,
                          GetScriptedGui=lambda key: Obj(IsShown=lambda scope: False),
                          GuiScope=Obj(SetRoot=lambda root: Obj(End=None)),
                          GetDoctrineType=lambda key: Obj(IsVisible=True))
        env['Localize'] = lambda key: LOC.get(key, key)
        env['SelectLocalization'] = lambda condition, yes, no: yes if condition else no
        self.h = harness(self, kn, CONTEXTS, DATACONTEXTS, **env)
        self.h.e.values['aac_kn_open'] = 'yes'
        self.h.claim()
        return self.h

    def to_category(self, h):
        h.press('zoom_in')
        return h.speak()

    def test_accolade_row_reads_the_whole_picture(self):
        h = self.build()
        self.assertEqual(h.e.values['aac_campaign_focus'], 'knights')
        self.assertEqual(h.speak(), 'Caballeros y galardones.')
        self.assertEqual(h.speak('_down'), 'Galardones: 0 de 1.')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True), 'Límite de galardones: 1. Base 1')
        self.assertIn('Galardón sin asignar, hay candidatos. Intro: crear galardón', h.speak('_down'))
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True), 'Crear galardón. Coste: 100 de prestigio')
        # Los otros cuatro huecos de la imagen, bloqueados.
        locked = [h.speak('_down') for _ in range(4)]
        self.assertTrue(all('Galardón bloqueado' in text for text in locked), locked)
        h.press('confirm')
        self.assertEqual(h.announce(), 'Se desbloquea con innovaciones.')
        self.assertEqual(self.log, [])

    def test_free_slot_opens_create_accolade_and_closes_this_window(self):
        h = self.build(candidates=False)
        h.speak()
        h.speak('_down')
        self.assertIn('Galardón sin asignar. Intro: crear galardón', h.speak('_down'))
        h.press('confirm')
        self.assertEqual(self.log, [('create_accolade_view', 1), ('close',)])

    def test_granted_accolade_opens_its_window(self):
        accolade = Obj(GetAcclaimedKnight=knight('Ulf', 3, acclaimed=True), GetNameNoTooltip='El Oso', GetCurrentRankNumber=2,
                       GetAvailableLevelUpPoints=1, BuildActiveRankEffects='Moral +5', GetID=44)
        h = self.build(free=0, accolades=(accolade,))
        h.speak()
        self.assertEqual(h.speak('_down'), 'Galardones: 1 de 1.')
        self.assertIn('Galardón: El Oso, Ulf, rango 2, atributos sin usar: 1', h.speak('_down'))
        h.press('confirm')
        self.assertEqual(self.log, [('accolade_view', 44), ('close',)])

    def test_without_the_expansion_or_slots(self):
        h = self.build(dlc=False)
        self.assertEqual(h.speak(), 'Caballeros.')
        self.assertEqual(h.speak('_down'), 'Caballeros.')
        h = self.build(slots=0, free=0)
        self.assertEqual(h.speak(), 'Caballeros.')
        self.assertEqual(h.speak('_down'), 'Galardones: 0 de 0.')
        self.assertEqual(h.speak('_down'), 'Se desbloquea con innovaciones.')

    def test_list_and_permissions(self):
        h = self.build()
        h.speak()
        self.assertIn('Caballeros: 2 de 6', self.to_category(h))
        self.assertEqual(h.speak('_down'), 'Eficacia: 200%.')
        self.assertEqual(h.speak('_down'), 'Invitar caballeros.')
        h.press('confirm')
        self.assertEqual(self.log.pop(), ('decision_detail', 'invite_knights_decision'))
        self.assertEqual(h.speak('_down'), 'Permisos. Intro: abrirlos.')
        self.assertEqual(h.speak('_down'), 'Caballeros válidos: 2.')
        self.assertIn('Bjorn, Tu cortesano, sirve ahora, proeza 12, Permitir marcado, opinión ', h.speak('_down'))
        # Mayús+V: el tooltip del botón del permiso marcado y el retrato.
        self.assertTrue(h.speak('_shift_v', IsShiftDown=True).startswith('KNIGHTS_VIEW_TITLE_BY_PROWESS_TT'))
        h.press('_ctrl_return', IsCtrlDown=True)
        self.assertEqual(self.log, [('forced', 'Bjorn')])
        self.assertEqual(h.announce(), 'Obligar: Bjorn.')
        self.assertIn('Ulf, Tu cortesano, caballero aclamado, proeza 12, Obligar marcado', h.speak('_down'))
        # Aclamado: no se le puede prohibir; de Obligar vuelve a Permitir.
        h.press('_ctrl_return', IsCtrlDown=True)
        self.assertEqual(self.log[-1], ('default', 'Ulf'))
        h.press('confirm')
        self.assertEqual(self.opened, [3])

    def open_permissions(self, h):
        h.speak()
        self.to_category(h)
        for _ in range(3):
            text = h.speak('_down')
        self.assertEqual(text, 'Permisos. Intro: abrirlos.')
        h.press('confirm')
        h.settle()
        return h.speak()

    def test_permission_panel_opens_reads_changes_and_closes(self):
        h = self.build()
        self.assertIn('Permisos de caballero. Fija tus reglas', self.open_permissions(h))
        self.assertIn('knight_permissions', h.e.values)
        self.assertEqual(h.speak('_down'), 'Destreza mínima: 0. Intro: sumar 1. Ctrl+Intro: restar 1.')
        h.press('_ctrl_return', IsCtrlDown=True)
        self.assertEqual(h.announce(), 'La proeza mínima ya es 0.')
        h.press('confirm')
        h.settle()
        self.assertEqual(h.speak(), 'Destreza mínima: 1. Intro: sumar 1. Ctrl+Intro: restar 1.')
        h.speak('_down')
        self.assertEqual(h.speak('_down'), 'Casa: Solo tu casa.')
        self.assertEqual(h.speak('_down'), 'Vasallos: Todos.')
        self.assertEqual(h.speak('_down'), 'Familia y relaciones.')
        self.assertEqual(h.speak('_down'), 'Heredero: marcado.')
        h.press('confirm')
        h.settle()
        self.assertEqual(h.speak(), 'Heredero: sin marcar.')
        self.assertFalse(self.permissions.GetAllowPlayerHeir)
        # Cerrar devuelve al botón, también si lo cierra la F nativa.
        h.e.values.pop('knight_permissions')
        h.settle()
        self.assertIn('Permisos, hay filtros activos. Intro: abrirlos', h.speak())

    def test_every_permission_row_reads(self):
        h = self.build()
        self.open_permissions(h)
        texts = []
        for _ in range(40):
            text = h.speak('_down')
            if texts and (text is None or text == texts[-1]):
                break
            texts.append(text)
        self.assertEqual(sum(': marcado' in t for t in texts), len(kn.FLAGS), texts)
        self.assertEqual(texts[-1], 'Cerrar los permisos. Intro.')

    def test_audit(self):
        source = kn.SHEET.announce_native((GAME / kn.SOURCE).read_text(encoding='utf-8-sig'), GUI, BINDINGS)
        self.assertEqual(kn.SHEET.audit(source, GUI, BINDINGS), [])


if __name__ == '__main__':
    unittest.main()
