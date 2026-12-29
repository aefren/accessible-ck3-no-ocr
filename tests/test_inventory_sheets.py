"""0.21.0: inventario y detalle de un artefacto."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'companion'), str(ROOT / 'tests')]
from build_mod import GAME  # noqa: E402
import artifact_details_sheet as ad  # noqa: E402
import campaign_sheets  # noqa: E402
import character_sheet  # noqa: E402
import inventory_sheet as inv  # noqa: E402
from gui_source import parse  # noqa: E402
from sheet_harness import Obj, number  # noqa: E402
from test_main_tab_sheets import BINDINGS, SESSION  # noqa: E402
from test_realm_windows import HUD, Base, Calls  # noqa: E402


class NoObject:
    """Un objeto que falta (artefacto de una casilla vacía, dueño): leer otra cosa que IsValid o IsLocalPlayer es un fallo."""
    IsValid = IsLocalPlayer = False


def who(name, mine=False, **values) -> Calls:
    return Calls(**{**dict(IsValid=True, IsLocalPlayer=mine, GetUINameNoTooltip=name, GetID=7, HasRoyalCourt=False, MakeScope=Obj(Var=lambda key: Obj(GetValue=0, IsSet=False)), log=[], actions={}), **values})


ME = who('Ylva', mine=True)


def artifact(name, ident, kind='Arma', rarity='famosa', court=False, owner=ME, equip=True, benefit=True, low=False, **values) -> Obj:
    base = dict(IsValid=True, GetNameNoTooltip=name, GetID=ident, GetRarity=rarity, GetRarityAndSlotType=f'{kind} {rarity}',
                GetRarityAndType=f'Espada {rarity}', IsDurabilityLow=low, ShouldDecay=True, GetYearsUntilDecay=30, GetDurability=60, GetMaxDurability=100,
                HasCanBenefit=not benefit, CanBenefitPlayer=benefit, GetCanBenefitPlayerDesc='Ser católico', GetModifierEffects='Proeza +4',
                GetFallbackEffects='Proeza +1', CanPlayerEquip=equip, GetCanPlayerEquipDesc='Eres menor de edad', IsCourtArtifact=court,
                IsInventoryArtifact=not court, GetOwner=owner, GetDesc='Una hoja antigua', GetDurabilityTooltip='Se deteriora')
    return Obj(**{**base, **values})


class InventoryTests(Base):
    module = inv
    contexts = {inv.SORTED: 'Artifact', inv.CLAIMS: 'ArtifactClaim'}
    datacontexts = {**{inv.slot(key): 'InventorySlot' for key in inv.SLOTS}, 'InventorySlot.GetArtifact': 'Artifact',
                    inv.SELECTED: 'InventorySlot', inv.NEW_ARTIFACTS: 'LocalPlayerNewArtifacts', 'ArtifactClaim.GetArtifact': 'Artifact',
                    "GetDecisionWithKey('commission_artifact_decision')": 'Decision'}

    def make(self, mine=True, equip=True, claims=()):
        """Una espada equipada, otra en el cofre, una corona sin poner y un trono de la corte."""
        owner = ME if mine else who('Harald')
        sword = artifact('Colmillo', 1, owner=owner, low=True)
        spare = artifact('Astilla', 2, owner=owner, equip=equip, benefit=False)
        crown = artifact('Diadema', 3, 'Corona', owner=owner)
        throne = artifact('Trono de roble', 4, 'Trono', court=True, owner=owner)
        self.items = [sword, spare, crown, throne]
        self.worn = {'weapon': sword}
        self.selected = None
        names = dict(crown='Corona', journal='Diario', regalia='Regalia', weapon='Arma', armor='Armadura', brooch='Broche',
                     trinket_1='Baratija', trinket_2='Baratija', trinket_3='Baratija')
        fits = {'weapon': (sword, spare), 'crown': (crown,)}
        test = self

        class Slot(Obj):
            def __getattr__(self, name):
                if name == 'IsEmpty':
                    return self.key not in test.worn
                if name == 'GetArtifact':
                    return test.worn.get(self.key) or NoObject()
                raise AttributeError(f'Atributo no simulado: {name}')
        self.slots = {key: Slot(key=key, GetName=name, GetType=key, CanHoldArtifact=lambda a, key=key: a in fits.get(key, ()))
                      for key, name in names.items()}
        nothing = Obj(CanHoldArtifact=lambda a: False, GetType=None)
        inventory = Obj(GetSlot=self.slots.__getitem__, IsEquipped=lambda a: a in self.worn.values(),
                        GetNumOfArtifactInCategory=lambda category: 3, HasAnyInventoryArtifact=True, HasAnyCourtArtifact=True,
                        HasArtifactsOfSlotType=lambda kind: kind in fits)

        def toggle(s):
            self.selected = None if self.selected is s else s
            self.log.append(('casilla', s.key))
        self.view = Calls(
            GetCharacter=owner, GetSortedArtifacts=self.items, IsSelectedSlot=lambda s: s is self.selected, OnClickSlot=toggle,
            ToggleSelectedSlot=toggle, IsSlotAvailable=lambda s: s.key != 'trinket_3', GetSlotAvailabilityTooltip=lambda s: 'Falta un rasgo',
            Unequip=lambda a: self.log.append(('quitar', a.GetNameNoTooltip)), GetArtifactClaimsList=Obj(GetClaims=list(claims)),
            OnClickArtifact=lambda a: self.log.append(('clic', a.GetNameNoTooltip)), GetArtifactOnClickTooltip=lambda a: 'Equipar el artefacto',
            IsArtifactSortOrderDescending=True, log=self.log, live={
                'HasSelectedSlot': lambda: self.selected is not None, 'GetSelectedSlot': lambda: self.selected or nothing},
            actions={'ClearSelectedSlot': lambda: setattr(self, 'selected', None), 'Close': 'cerrar', 'ToggleArtifactSortOrder': 'orden'})
        new = Obj(IsNewArtifact=lambda a: a is spare, RemoveNewArtifact=lambda a: self.log.append(('visto', a.GetID)))
        decision = Obj(IsShownForPlayer=True, IsPossibleForPlayer=False, GetTitleForPlayer='Encargar artefacto', GetShortDescForPlayer='Cuesta oro')
        return self.sheet(InventoryView=self.view, Inventory=inventory, AccessLocalPlayerCachedData=Obj(AccessNewArtifacts=new),
                          GetDecisionWithKey=lambda key: decision,
                          GreaterThanOrEqualTo_int32=lambda a, b: number(a) >= number(b))

    def page(self, h, times=1):
        for _ in range(times):
            line = h.speak('zoom_in')
        return line

    def test_nine_slots(self):
        h = self.make()
        lines = self.read(h)
        self.assertEqual(len(lines), 9)
        self.assertEqual(lines[0], 'Corona: vacía. Intro: ver los que caben.')
        self.assertEqual(lines[3], 'Arma: Colmillo, famosa, durabilidad baja. Intro: ver los que caben. Ctrl+Intro: quitarlo.')
        self.assertEqual(lines[8], 'Baratija 3: vacía. No disponible, Mayús+V lee el motivo.')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True), 'Falta un rasgo')
        h.press('confirm')
        self.assertEqual(h.announce(), 'No disponible. Mayús+V lee el motivo.')
        self.assertEqual(self.log, [])

    def test_home_and_end_in_every_category(self):
        """0.21.1: una sola tecla atendida en cada categoría, también en la de artefactos, que ya las tenía."""
        h = self.make()
        h.speak()
        self.assertTrue(h.speak('_end').startswith('Baratija 3'))
        self.assertTrue(h.speak('_home').startswith('Corona'))
        self.page(h)
        self.assertTrue(h.speak('_end').startswith('Diadema'))           # con el cursor en una fila de la lista
        self.assertTrue(h.speak('_home').startswith('Todos los artefactos'))
        self.page(h)
        self.assertTrue(h.speak('_end').startswith('Trono de roble'))
        self.assertTrue(h.speak('_home').startswith('Artefactos de exposición'))

    def test_slot_detail_and_unequip(self):
        h = self.make()
        h.speak()
        self.go(h, 'Arma')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True), 'Proeza +4. Durabilidad: 60 de 100, se rompe en 30 años')
        self.assertEqual(self.ctrl(h), 'Quitando Colmillo.')
        self.assertEqual(self.log, [('quitar', 'Colmillo')])

    def test_slot_filters_the_list_and_moves_there(self):
        h = self.make()
        h.speak()
        self.go(h, 'Arma')
        h.press('confirm')
        h.settle()
        self.assertIn('Solo los que caben en Arma. Intro: detalles. Ctrl+Intro: equipar o quitar. Intro aquí: ver todos', h.speak())
        self.assertEqual(self.read_down(h), ['Colmillo, Arma famosa, equipado, durabilidad baja.', 'Astilla, Arma famosa, nuevo.'])
        h.speak('_home')
        h.press('confirm')                                               # quitar el filtro
        h.settle()
        self.assertIn('Todos los artefactos: 3', h.speak())
        self.assertEqual(len(self.read_down(h)), 3)                      # el trono es de la corte

    def read_down(self, h):
        lines = []
        while (line := h.speak('_down')) is not None and line not in lines:
            lines.append(line)
        return lines

    def test_artifact_details_and_equip(self):
        h = self.make()
        h.speak()
        self.assertIn('Artefactos. Todos los artefactos: 3', self.page(h))
        self.go(h, 'Astilla')
        self.assertIn('Si cumples los requisitos: Proeza +4. Requisitos: Ser católico. Si no cumples los requisitos: Proeza +1',
                      h.speak('_shift_v', IsShiftDown=True))
        h.press('confirm')
        self.assertEqual(self.log, [('artifact_details', 2), ('visto', 2)])
        self.log.clear()
        self.assertEqual(self.ctrl(h), 'Equipando Astilla.')
        self.assertEqual(self.log, [('clic', 'Astilla')])

    def test_refused_equip_says_why(self):
        h = self.make(equip=False)
        h.speak()
        self.page(h)
        self.go(h, 'Astilla')
        self.assertEqual(self.ctrl(h), 'Eres menor de edad.')
        self.assertEqual(self.log, [])

    def test_someone_else_cannot_be_changed(self):
        h = self.make(mine=False)
        lines = self.read(h)
        self.assertEqual((lines[0], lines[3]), ('Corona: vacía.', 'Arma: Colmillo, famosa, durabilidad baja. Intro: ver los que caben.'))
        h = self.make(mine=False)
        h.speak()
        self.go(h, 'Arma')
        self.assertEqual(self.ctrl(h), 'No es tu inventario.')
        self.page(h)
        self.go(h, 'Astilla')
        self.assertEqual(self.ctrl(h), 'No es tu inventario.')
        self.assertEqual(self.log, [])

    def test_court_claims_and_order(self):
        far = who('Emperador')
        claims = [Obj(GetArtifact=artifact('Lanza sagrada', 9, owner=far), IsHouseClaim=True, IsPersonalClaim=False),
                  Obj(GetArtifact=artifact('Cáliz', 10, owner=NoObject()), IsHouseClaim=False, IsPersonalClaim=True)]
        h = self.make(claims=claims)
        h.speak()
        self.assertIn('Artefactos de exposición', self.page(h, 2))
        self.assertEqual(h.speak('_down'), 'Trono de roble, Trono famosa.')
        self.assertIn('Lanza sagrada, Espada famosa, derecho de la casa, dueño: Emperador', self.page(h))
        self.assertIn('Cáliz, Espada famosa, derecho personal, sin dueño', h.speak('_down'))
        h.press('confirm')
        self.assertEqual(self.log[0], ('artifact_details', 10))
        self.assertIn('Orden de los artefactos: descendente', self.page(h))
        self.assertIn('Encargar artefacto. No disponible ahora; está en Decisiones, F9', h.speak('_down'))


class DetailsTests(Base):
    module = ad
    contexts = {'Artifact.GetHistory.GetEntries': 'HistoryEntry', ad.CLAIMANTS: 'ClaimantEntry'}
    datacontexts = {'Artifact.GetOwner': 'Character', 'Artifact.GetCreator': 'Character', 'Artifact.GetAssociatedTitle': 'Title'}

    def make(self, mine=True, claimed=False, owner=None, claimants=()):
        log = self.log
        interactions = dict(
            IsPlayerInteractionWithTargetArtifactValid=lambda key, a: mine, IsPlayerInteractionShown=lambda key: True,
            GetPlayerInteractionWithTargetArtifactTooltip=lambda key, a: 'Se pierde', GetPlayerInteractionTooltip=lambda key: 'Tenéis una tregua',
            OpenPlayerInteractionWithTargetArtifact=lambda key, a: log.append((key, a.GetID)), GetHouse=Obj(GetNameNoTooltip='Dunkeld'),
            IsPlayerInteractionValid=lambda key: key != 'declare_war_interaction', OpenPlayerInteraction=lambda key: log.append(key))
        owner = owner or who('Ylva' if mine else 'Harald', mine=mine, **interactions)
        item = self.item = artifact(
            'Colmillo', 1, owner=owner, GetHolySiteOwner=NoObject(), CanBeHolyRelic=False, HasCreator=False, GetCreator=NoObject(),
            GetAssociatedTitle=NoObject(), HasImminentHouseClaim=lambda c: False, GetYearsUntilHouseClaim=lambda c: 3, HasClaim=lambda c: claimed,
            MakeScope=Obj(ScriptValue=lambda key: 0), Custom=lambda key: {'DestroyOrSellArtifactLabel': 'Destruir artefacto'}.get(key, ''),
            GetReforgeOrRepairTooltip=lambda c: 'Cuesta 50 de oro', IsHolyRelicFor=lambda f: False, GetIsHolyRelicForDesc=lambda f: '',
            GetHistory=Obj(GetEntries=[Obj(GetTitle='3 de mayo de 1066', GetDescription='Obra de Weland para Harold')]))
        view = Calls(GetArtifact=item, GetClaimants=list(claimants), log=log, actions={'Close': 'cerrar'})
        return self.sheet(ArtifactDetailsView=view, Artifact=item, GetPlayer=Obj(IsValid=True, MakeScope=ME.MakeScope, GetFaith=Obj(GetNameNoTooltip='Asatru')),
                          GreaterThanOrEqualTo_int32=lambda a, b: number(a) >= number(b))

    def test_own_artifact(self):
        h = self.make()
        self.assertEqual(self.read(h), [
            'Colmillo. Espada famosa.', 'Dueño actual: Ylva.', 'Efectos. Proeza +4.',
            'Durabilidad: 60 de 100, se rompe en 30 años.', 'Descripción: Una hoja antigua.'])
        self.assertIn('Reparar o reforjar', h.speak('zoom_in'))
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True), 'Cuesta 50 de oro')
        self.assertEqual(h.speak('_down'), 'Destruir artefacto. Intro: abrir.')
        h.press('confirm')
        self.assertEqual(self.log, [('destroy_artifact_interaction', 1), 'cerrar'])     # el detalle no queda leyendo un artefacto destruido

    def test_owner_opens_the_character_sheet_and_closes_both_windows(self):
        h = self.make()
        h.speak()
        h.speak('_down')
        h.press('confirm')
        self.assertEqual(len(self.opened), 1)
        self.assertEqual(self.log, ['cerrar', ('cerrar', 'inventory')])

    def test_claimed_artifact(self):
        h = self.make(mine=False, claimed=True)
        h.speak()
        self.assertIn('Tienes derecho sobre él: robarlo. Intro: abrir', h.speak('zoom_in'))
        h.press('confirm')
        self.assertEqual(self.log, ['start_stealing_back_artifact'])
        self.assertIn('declarar la guerra, no disponible', h.speak('_down'))
        h.press('confirm')
        self.assertEqual(h.announce(), 'Tenéis una tregua.')
        self.assertEqual(self.log, ['start_stealing_back_artifact'])

    def test_history_and_claimants(self):
        army = lambda n: Obj(GetCurrentNumberOfSoldiers=n, GetSoldierCountString=str(n))
        person = Obj(IsCharacter=True, IsHouse=False, GetCharacter=Obj(GetUINameNoTooltip='Eadgar'), GetHouse=NoObject(), CanDeclareWarForClaim=False,
                     GetArmyComposition=army(0))
        house = Obj(IsCharacter=False, IsHouse=True, GetCharacter=NoObject(), CanDeclareWarForClaim=False, GetArmyComposition=army(1200),
                    GetHouse=Obj(GetNameNoTooltip='Godwin', GetHeadOfHouse=Obj(GetUINameNoTooltip='Harold')))
        h = self.make(claimants=[person, house])
        h.speak()
        h.speak('zoom_in')
        self.assertIn('Historia. 3 de mayo de 1066: Obra de Weland para Harold', h.speak('zoom_in'))
        self.assertIn('Personajes y casas con derechos: 2. Eadgar, no puede declarar la guerra', h.speak('zoom_in'))
        self.assertIn('Casa Godwin, cabeza: Harold, soldados: 1200', h.speak('_down'))

    def test_nobody_owns_it(self):
        interactions = dict(IsPlayerInteractionWithTargetArtifactValid=lambda key, a: False, IsPlayerInteractionShown=lambda key: False)
        missing = Obj(IsValid=False, IsLocalPlayer=False, **interactions)
        h = self.make(mine=False, owner=missing)
        self.item.__dict__['GetHolySiteOwner'] = Obj(IsValid=True, GetName='Roma')
        self.assertEqual(self.read(h)[1], 'Consagrado en un lugar sagrado: Roma.')

    def test_without_artifact_nothing_is_read(self):
        h = self.make()
        h.speak()
        self.item.__dict__.clear()
        self.item.__dict__.update(IsValid=False)
        self.assertFalse(h.evaluate(f'[{ad.SHEET.live}]'))


class WindowTests(unittest.TestCase):
    def test_generation_keeps_the_native_shortcuts_audited(self):
        for module in (inv, ad):
            with self.subTest(module=module.__name__):
                hud, _ = module.build(GAME, HUD, SESSION, BINDINGS)
                self.assertIn(module.SPEC.prefix + 'open', hud)

    def test_what_they_open_is_read_first(self):
        order = [s.focus for s in campaign_sheets.layer('dialog')]
        for child, parent in (('artifact_details', 'inventory'), ('interaction', 'artifact_details'), ('declare_war', 'inventory'),
                              ('war_choice', 'inventory'), ('interaction_choice', 'inventory')):
            self.assertLess(order.index(child), order.index(parent), (child, parent))

    def test_character_sheet_rows_use_the_native_calls(self):
        rows = {s.key: s for c in character_sheet.FIXED for s in c.segments if hasattr(s, 'action')}
        buttons = (GAME / 'game/gui/shared/buttons_icons.gui').read_text(encoding='utf-8-sig')
        self.assertIn("ToggleGameViewData( 'inventory', Character.GetID )", buttons)
        self.assertIn("ToggleGameViewData( 'inventory', ", rows['inventory'].action.action)
        self.assertIn(f"[{rows['lineage'].action.action}]", (GAME / 'game/gui/hud.gui').read_text(encoding='utf-8-sig'))

    def test_every_native_slot_is_read(self):
        source = (GAME / inv.SOURCE).read_text(encoding='utf-8-sig')
        native = [b.get('datacontext') for b in parse(source).descendants() if b.kind == 'widget_inventory_slot']
        self.assertEqual(sorted(native), sorted(f'[{inv.slot(key)}]' for key in inv.SLOTS))


if __name__ == '__main__':
    unittest.main()
