"""0.15.0: ventana de sucesión y elección de otro destino (window_succession_event.gui, AACSU1)."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'companion'), str(ROOT / 'tests')]
from build_mod import GAME  # noqa: E402
import campaign_sheets  # noqa: E402
import event_accessibility  # noqa: E402
import succession_sheet as su  # noqa: E402
from gui_source import parse  # noqa: E402
from sheet_harness import Obj, SheetHarness, number  # noqa: E402
from test_main_tab_sheets import BINDINGS, GUI, SESSION, environment  # noqa: E402

W = su.W
CONTEXTS = {su.INHERITED: 'Title', su.LOST: su.LOST_ITEM, f'{su.LOST_ITEM}.GetTitles': 'Title', f'{W}.GetLegacy': 'LegacyItem',
            f'{W}.GetMainDestinyCharacters': su.DC, su.RANDOM: su.DC, su.INTEREST_MODEL: 'ValueBreakdown'}
DATACONTEXTS = {f'{W}.GetDeadCharacterLegacy': 'LegacyItem', f'{su.DEAD}.GetDynasty': 'Dynasty', f'{su.DC}.GetCharacter': 'Character',
                su.BREAKDOWN: 'ValueBreakdown'}


def character(name: str, ident: int, age: int = 28, relation: str = '', **values) -> Obj:
    base = dict(GetShortUINameNotMeNoTooltip=name, GetUINameNoTooltip=name, GetID=ident, IsValid=True, IsAlive=True, GetAge=age,
                IsAtWar=False, HasLandedTitles=False, GetPlayerHeir=Obj(IsValid=True), GetSuccessionRelation=lambda dead: relation,
                Custom=lambda key: 'difícil' if key == 'CharacterDifficulty' else key)
    return Obj(**{**base, **values})


NOBODY = Obj(IsValid=False)       # leer cualquier otro dato de quien no existe falla la prueba: en el juego puede cerrarlo


def date(year: int) -> Obj:
    return Obj(GetYear=year, GetString=f'1 de enero de {year}')


def legacy(who: Obj, start: int, end: int, lifestyle: str | None = None, **values) -> Obj:
    base = dict(GetCharacter=who, GetStartDate=date(start), GetEndDate=date(end), GetReignLength=f'{end - start} años',
                GetPrestigeLevel=2, GetPietyLevel=1, GetLifestyle=Obj(IsValid=True, GetName=lifestyle) if lifestyle else NOBODY,
                GetFoundedHouse=NOBODY, GetFoundedFaith=NOBODY, WasCulturalHead=False, GetDread=0, HasFoughtInWar=False,
                GetTotalNumberOfWars=0, GetActivitiesHosted=[], GetActivitiesAttended=[], GetNumActivitiesHosted=0,
                GetNumActivitiesAttended=0)
    return Obj(**{**base, **values})


class Window(Obj):
    """SuccessionEventWindow: leer una acción sin argumentos la ejecuta, como un onclick."""
    ACTIONS = ('Close', 'ConfirmSelectDestinyCharacter', 'GoToObserver', 'ChooseNewCharacter', 'GoToMenu')

    def __getattr__(self, name):
        if name in self.ACTIONS:
            self.log.append(name)
            return None
        if name == 'ToggleSelectDestinyOpen':
            self.log.append(name)
            self.IsSelectDestinyOpen = not self.IsSelectDestinyOpen
            return None
        raise AttributeError(f'Atributo no simulado: {name}')


class SuccessionTests(unittest.TestCase):
    def setUp(self):
        self.log = []
        self.dead = character('Harald', 1, 61, IsAlive=False, MakeScope=Obj(Var=lambda key: Obj(IsSet=False)))
        self.heir = character('Ylva', 2, 28, 'hija', IsAtWar=True)
        self.window = Window(
            log=self.log, IsSuccession=True, IsLineage=False, IsSelectDestinyOpen=False, IsEndDateReached=False, GetHeader='Has muerto',
            GetDeadDesc='Harald murió en paz', GetHeirDesc='Ylva sube al trono', GetDeadCharacter=self.dead, GetPlayerHeir=self.heir,
            GetDeadCharacterLegacy=legacy(self.dead, 1066, 1090), GetContinueAsCharacter=self.heir, HasSelectDestinyCharacters=True,
            CanChangeCharacter=True, GetExitName='Volver al menú principal', GetExitTooltip='Sales de la partida',
            GetInheritedTitles=[], GetLostTitles=[], HasLostTitles=False, GetNumberOfLostTitles=0, GetLegacy=[],
            GetMainDestinyCharacters=[], GetRandomDestinyCharacters=[], GetFavoriteChildCharacter=None,
            GetSelectedDestinyCharacter=Obj(GetTypeName='', GetCharacter=NOBODY), IsSelectedDestinyCharacterRandom=False)

    def open(self, sheet=su.SHEET):
        env = environment((), [], ObjectsEqual=lambda a, b: a is b, DataModelHasItems=bool,
                          DataModelFirst=lambda model, count: model[:number(count)], GetDefine=lambda *_: 50,
                          GreaterThanOrEqualTo_CFixedPoint=lambda a, b: number(a) >= number(b),
                          GetPrestigeLevelName=lambda level: f'fama {level}', GetPietyLevelName=lambda level: f'devoción {level}',
                          PdxGuiTriggerAllAnimations=lambda name: self.log.append(name), **{W: self.window})
        env['GetPlayer'].GetGovernment = Obj(IsType=lambda kind: False)
        h = SheetHarness(self, sheet, SESSION, CONTEXTS, DATACONTEXTS, environment=env,
                         decoder={'sheets': {sheet.window: campaign_sheets.manifest_entry(su.SPEC, su.contract())}})
        h.hud = parse(su.SHEET.hud_widgets(SESSION))      # el juego solo lleva un HUD, el de la primera variante
        h.e.values.update(aac_su_open='yes')
        h.claim()
        self.assertEqual(h.e.values['aac_campaign_focus'], 'succession')
        return h

    def read(self, h):
        lines = [h.speak()]
        while True:
            line = h.speak('_down')
            if line is None or line == lines[-1]:
                return lines
            lines.append(line)

    def read_interest(self, h):
        for stage in ('_mark', '_reset', '_row', '_complete'):
            for block, context in h.live():
                for state in block.children:
                    if state.kind == 'state' and state.get('name') == su.INTEREST + stage:
                        h.execute(state, **context)

    def test_death_with_heir(self):
        h = self.open()
        self.assertEqual(self.read(h), [
            'Has muerto. Harald murió en paz.', 'Ylva sube al trono.', 'Harald, 61 años. Jugado: 1066 a 1090 (24 años).',
            'Puedes seguir jugando como Ylva, 28 años, hija, en guerra.', 'Continuar como Ylva: Ctrl+Intro.',
            'SUCCESSION_EVENT_WINDOW_SELECT_DESTINY.'])
        # Continuar es la animación nativa, la que cierra la ventana al terminar; nunca Intro a secas.
        h.press('_up')
        self.assertEqual(h.publish().speech, 'Continuar como Ylva: Ctrl+Intro.')
        h.press('_ctrl_return', IsCtrlDown=True)
        self.assertEqual((self.log, h.announce()), (['ruler_transition_reset'], 'Continuar como Ylva.'))

    def test_retired_deposed_and_end_date(self):
        self.dead.MakeScope = Obj(Var=lambda key: Obj(IsSet=key == 'retired_as_house_head'))
        self.dead.IsAlive = True
        self.assertEqual(self.read(self.open())[:3], [
            'SUCCESSION_EVENT_WINDOW_HEADING_RETIRED.', 'Ylva sube al trono.', 'Harald, 61 años. Jugado: 1066 a 1090 (24 años).'])
        self.window.__dict__.update(IsEndDateReached=True, GetHeader='Fin')
        lines = self.read(self.open())
        self.assertEqual(lines[:2], ['Fin.', 'Se ha alcanzado la fecha de finalización del juego. GameOverMessageInterfaceDuration '
                                             'GameOverMessageInterfaceSplendor. GameOverMessageNotableAchievements.'])

    def test_without_heir_nothing_of_the_heir_is_read(self):
        """Sin heredero, sus datos no se evalúan (NOBODY no los tiene) y los tres botones del juego son filas."""
        self.dead.GetDynasty = Obj(GetName='Ynglinge', GetNumberOfMembers=12, GetPrestigeLevelName='Ilustre', GetDynastyHouses=[1, 2])
        self.window.__dict__.update(GetPlayerHeir=NOBODY, GetContinueAsCharacter=NOBODY, GetHeader='Fin de partida', GetPlayedLength='80 años', GetStartDate=date(1010),
                                    GetEndDate=date(1090), GetNumberOfPlayed=3)
        h = self.open()
        self.assertEqual(self.read(h)[3:], [
            'Sin heredero: tu linaje se ha extinguido tras 80 años. Ynglinge, 1010 a 1090. Miembros: 12, jugados: 3. Ilustre. Casas: 2.', 'SUCCESSION_EVENT_WINDOW_CHANGE_CHARACTER.',
            'SUCCESSION_EVENT_WINDOW_OBSERVER.', 'Volver al menú principal.'])
        h.press('_ctrl_return', IsCtrlDown=True)
        self.assertEqual((self.log, h.announce()), ([], 'No hay heredero con el que continuar.'))
        h.press('_up')
        h.press('confirm')
        self.assertEqual(self.log, ['GoToObserver'])

    def test_titles_and_lineage(self):
        title = lambda name: Obj(GetNameNoTooltip=name)  # noqa: E731
        self.window.__dict__.update(
            GetInheritedTitles=[title('Reino de Suecia'), title('Condado de Uppland')], HasLostTitles=True, GetNumberOfLostTitles=1,
            GetLostTitles=[Obj(GetHeir=character('Sten', 5), GetTitles=[title('Ducado de Gotland')])],
            GetLegacy=[legacy(character('Erik', 9, 70), 1010, 1066, 'Gobierno', HasFoughtInWar=True, GetTotalNumberOfWars=4,
                              GetActivitiesHosted=[1], GetNumActivitiesHosted=1), legacy(self.dead, 1066, 1090)])
        h = self.open()
        h.speak()
        lines = [h.speak('zoom_in')]
        lines += [h.speak('_down') for _ in range(5)]
        self.assertEqual(lines, [
            'Títulos. SUCCESSION_INHERITED_TITLES: 2.', 'Reino de Suecia.', 'Condado de Uppland.',
            'Títulos perdidos en la sucesión: 1.', 'Sten, títulos: 1.', 'Ducado de Gotland.'])
        self.assertEqual(h.speak('zoom_in'), 'Linaje. Erik, 70 años. Jugado: 1010 a 1066 (56 años). 1 de 2.')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True),
                         'Jugado entre 1 de enero de 1010 y 1 de enero de 1066. Fama: fama 2. Devoción: devoción 1. Estilo de vida: '
                         'Gobierno. Guerras: 4. Actividades celebradas: 1')
        self.assertEqual(h.speak('_down'), 'Harald, 61 años. Jugado: 1066 a 1090 (24 años).')

    def test_lineage_view_outside_succession(self):
        """El linaje consultado en vida: ni gobernante caído ni botones; solo su título, los títulos y la lista."""
        self.window.__dict__.update(IsSuccession=False, IsLineage=True, GetDeadCharacterLegacy=NOBODY, GetDeadCharacter=NOBODY,
                                    GetContinueAsCharacter=NOBODY)
        h = self.open()
        self.assertEqual(self.read(h), ['Linaje de Ylva.'])
        h.press('_ctrl_return', IsCtrlDown=True)
        self.assertEqual((self.log, h.announce()), ([], 'Esta ventana solo muestra el linaje. Escape la cierra.'))

    def destiny(self):
        dc = lambda kind, who, tip='': Obj(GetTypeName=kind, GetCharacter=who, GetTypeTooltip=tip)  # noqa: E731
        interest = Obj(GetSubValuesDescending=[Obj(GetName=n) for n in ('Genio', 'Pretendiente', 'Joven', 'Rico')])
        self.son = character('Sten', 5, 19, 'hijo', GetDestinyScriptedValueBreakdown=lambda key, dead, heir: interest)
        favourite = character('Astrid', 6, 30, HasLandedTitles=True,
                              GetDestinyScriptedValueBreakdown=lambda key, dead, heir: Obj(GetSubValuesDescending=[]))
        # El juego oculta el hueco sin personaje.
        self.main = [dc('Aventurero', self.son, 'Alguien sin tierras'), dc('Vacío', NOBODY), dc('Rival', favourite)]
        self.random = [dc('Alguien joven', character('Secreto', 7), 'Un joven cualquiera'), dc('Alguien viejo', NOBODY)]

        def select(item):
            chosen = self.window.GetSelectedDestinyCharacter is item
            self.log.append(item.GetTypeName)
            self.window.GetSelectedDestinyCharacter = Obj(GetTypeName='', GetCharacter=NOBODY) if chosen else item
            self.window.GetContinueAsCharacter = self.heir if chosen else item.GetCharacter
            self.window.IsSelectedDestinyCharacterRandom = item in self.random and not chosen
        self.window.__dict__.update(IsSelectDestinyOpen=True, GetMainDestinyCharacters=self.main, SelectDestinyCharacter=select,
                                    GetRandomDestinyCharacters=self.random, GetFavoriteChildCharacter=favourite)

    def test_choose_destiny(self):
        self.destiny()
        h = self.open(su.DESTINY_SHEET)
        self.assertEqual(h.speak(), 'choose_destiny_header_text.')
        self.assertIsNone(h.speak('_down'))          # espera a los aspectos interesantes
        self.read_interest(h)
        sten = 'Aventurero: Sten, 19 años, hijo. will_become_adventurer. Dificultad: difícil. Aspectos interesantes: Genio, Pretendiente, Joven.'
        self.assertEqual(h.publish().speech, sten)
        self.assertIsNone(h.speak('_down'))
        self.read_interest(h)
        self.assertEqual(h.publish().speech, 'Rival: Astrid, 30 años, tu descendiente favorito, con tierras. Dificultad: difícil. '
                                             'Aspectos interesantes: ninguno.')
        self.assertEqual([h.speak('_down') for _ in range(5)], [
            'SUCCESSION_EVENT_WINDOW_RANDOM_DESTINY.', 'Alguien joven.', 'Alguien viejo, no disponible.',
            'Elige antes un destino.', 'SUCCESSION_EVENT_WINDOW_CANCEL_SELECT_DESTINY.'])
        h.press('_ctrl_return', IsCtrlDown=True)
        self.assertEqual((self.log, h.announce()), ([], 'Elige antes un destino.'))

    def test_selecting_toggles_and_confirms(self):
        self.destiny()
        h = self.open(su.DESTINY_SHEET)
        h.speak()
        h.press('_down')
        self.read_interest(h)
        h.publish()
        h.press('confirm')
        self.assertEqual((self.log, h.announce()), (['Aventurero'], 'Elegido: Sten, 19 años.'))
        h.press('_ctrl_return', IsCtrlDown=True)
        self.assertEqual((self.log[-1], h.announce()), ('ConfirmSelectDestinyCharacter', 'Continuar como Sten.'))
        h.press('confirm')
        self.assertEqual((self.log[-1], h.announce()), ('Aventurero', 'Quitado: Sten, 19 años.'))

    def test_random_destiny_never_names_the_character(self):
        self.destiny()
        h = self.open(su.DESTINY_SHEET)
        h.speak()
        h.press('_down')
        h.press('_down')
        h.press('_down')
        h.press('_down')
        self.assertEqual(h.publish().speech, 'Alguien joven.')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True), 'Un joven cualquiera')
        h.press('confirm')
        self.assertEqual((self.log, h.announce()), (['Alguien joven'], 'Elegido: Alguien joven.'))
        h.press('_ctrl_return', IsCtrlDown=True)
        self.assertEqual(h.announce(), 'Continuar como Alguien joven.')
        self.assertNotIn('Secreto', str(h.e.values))

    def test_going_back_returns_to_the_first_window(self):
        self.destiny()
        h = self.open(su.DESTINY_SHEET)
        h.speak()
        for _ in range(7):
            h.press('_down')
        self.assertEqual(h.publish().speech, 'SUCCESSION_EVENT_WINDOW_CANCEL_SELECT_DESTINY.')
        h.press('confirm')
        self.assertEqual((self.log, self.window.IsSelectDestinyOpen), (['ToggleSelectDestinyOpen'], False))
        # La primera variante recoge el foco con los mismos valores y vuelve a hablar.
        first = self.open()
        first.e.values.update({**h.e.values, 'aac_su_open': 'yes'})
        first.hud_pulse()
        first.settle()
        self.assertEqual(first.publish().speech, 'Has muerto. Harald murió en paz.')
        # Con la elección cerrada solo queda viva la primera variante, y al revés.
        self.assertFalse(h.evaluate(f'[{su.VARIANTS[1][2]}]'))
        self.assertTrue(h.evaluate(f'[{su.VARIANTS[0][2]}]'))

    def test_both_roots_carry_a_sheet_over_the_event_guards(self):
        _, windows = su.build(GAME, (GUI / 'hud.gui').read_text(encoding='utf-8-sig'), SESSION, BINDINGS)
        text = windows['gui/window_succession_event.gui']
        tree = parse(text)
        for root, _, _ in su.VARIANTS:
            block = next(b for b in tree.children if b.get('name') == root)
            self.assertLessEqual({'aac_su_beat', 'aac_su_confirm0'}, {b.get('name') for b in block.descendants()})
        # Todos los botones nativos con Intro o que cambian de ventana ceden mientras la hoja tiene el foco.
        guard = su.SHEET.ceded_guard()
        native = [b for b in tree.descendants() if not (text[b.opening:b.closing].split('name = ', 1)[-1][:7]).startswith('aac_')
                  and any(p.key == 'onclick' and p.value.strip('"') in su.CEDED for p in b.properties)]
        self.assertEqual(len(native), 7)
        for button in native:
            self.assertIn(guard, button.get('enabled'))
        # El módulo de eventos escribe el mismo archivo después: añade su guarda sin tocar la hoja.
        self.assertIn('gui/window_succession_event.gui', event_accessibility.read_contract()['outputs'])
        blocked = event_accessibility.block_background(text, 'gui/window_succession_event.gui')
        self.assertIn('aac_su_beat', blocked)
        self.assertLess(len(max(text.split('"')[1::2], key=len)), 32 * 1024)


if __name__ == '__main__':
    unittest.main()
