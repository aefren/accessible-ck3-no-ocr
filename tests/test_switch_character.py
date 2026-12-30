"""0.25.0: «Cambiar personaje» en la partida: salida siempre disponible, toma del foco, recorrido de la hoja y emisor único."""
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'companion'), str(ROOT / 'tests')]
import campaign_start  # noqa: E402
import event_accessibility  # noqa: E402
from gui_source import parse  # noqa: E402
import lobby_accessibility as lobby  # noqa: E402
import pause_menu_sheet  # noqa: E402
from protocol import Decoder  # noqa: E402
from sheet_harness import Obj, SheetHarness  # noqa: E402
from sheet_engine import gui_types, key_bindings, native_receivers  # noqa: E402
import switch_character_sheet as sw  # noqa: E402
from test_geography import GAME, SESSION, fixture  # noqa: E402
from test_gui_diagnostics import GuiEvaluator  # noqa: E402

GUI = GAME / 'game/gui'
SHEETS = {'sheets': {sw.WINDOW: sw.sheet_entry()}}


def read(name: str) -> str:
    return (GUI / name).read_text(encoding='utf-8-sig')


class InGameLobby(unittest.TestCase):
    """El vestíbulo como lo deja la partida: marcas viejas y widgets que no vuelven a recibir _show."""

    @classmethod
    def setUpClass(cls):
        source, _ = lobby.adapt_lobby(read('multiplayer_lobby.gui'), fixture(), SESSION)
        source, _ = campaign_start.adapt_lobby(source, SESSION)
        cls.source = campaign_start.finish_surface(source)
        cls.tree = parse(cls.source)
        types = lobby.adapt_types(read('multiplayer_types.gui'))
        types, _ = campaign_start.adapt_types(types, SESSION)
        cls.types = parse(campaign_start.finish_surface(types))
        cls.blocks = {b.get('name'): b for b in cls.tree.descendants() if b.get('name')}

    def setUp(self):
        self.e = GuiEvaluator()
        character = Obj(GetPlayable='playable', IsRuler=True, IsValid=True)
        self.view = Obj(HasSelectedPlayable=True, IsObserver=False, CanGoBack=True, CanControl=lambda c: True,
                        GetSelectedPlayable=Obj(GetCharacter=character))
        self.e.environment.update(
            GameIsMultiplayer=False, IsAltDown=False, IsCtrlDown=False, IsShiftDown=False, HasGameStartedForTheFirstTime=True,
            IsPauseMenuShown=True, IsGameViewOpen=lambda name: False, IsPreparationLobby=False, LobbyView=self.view, Character=character,
            PdxGuiWidget=Obj(TriggerAnimation=lambda name: None))
        # Registro del 31 de diciembre: «campaign» seguía siendo la ventana y el vestíbulo figuraba activo.
        self.stale = dict(aac_lobby_live='yes', aac_lobby_session=SESSION, aac_lobby_active='yes', aac_window='campaign',
                          aac_stack='campaign', aac_generation='ggg', aac_revision='rr', aac_campaign_focus='pause_menu',
                          aac_start_busy='yes', aac_geo_open='yes', aac_window_pending='', aac_lobby_helper='yes',
                          aac_pa_said='Switch Character', aac_pa_char='x', aac_sw_char='lobby', aac_sw_cursor='back')

    def ask(self, expression: str) -> bool:
        return bool(eval(expression.strip('[]') if expression.startswith('[') else expression, {'__builtins__': {}}, self.e.environment))

    def enabled(self, block) -> bool:
        return self.ask(block.get('enabled'))

    def cycle(self, count: int = 1, beat: bool = False) -> None:
        step = next(b for b in self.blocks['aac_lobby_claimer'].children if b.get('name') == 'aac_lobby_claimer_step')
        for _ in range(count):
            if beat:
                self.e.values.update(aac_campaign_beat='yes', aac_campaign_seen='yes')
            self.e.run(step)

    def observer(self, window: str = 'lobby') -> bool:
        return self.ask(self.blocks[f'aac_lobby_observer_{window}'].get('visible'))

    def enter(self) -> None:
        """La partida late, se abre el vestíbulo y calla: se toma el foco."""
        self.e.values.update(self.stale)
        self.cycle(3, beat=True)
        self.cycle(4)
        self.assertFalse(self.observer())
        self.cycle()
        self.assertTrue(self.observer())
        self.e.run(next(b for b in self.blocks['aac_lobby_observer_lobby'].children if b.get('name') == '_show'))

    def back(self):
        root = next(b for b in self.types.descendants() if b.kind == 'button_standard_back')
        return root

    def starts(self):
        return [b for b in self.types.descendants() if any(p.key == 'onclick' and p.value == '[LobbyView.Ready]' for p in b.properties)
                and not (b.get('name') or '').startswith('aac_')]

    def test_escape_works_with_the_marks_the_campaign_left(self):
        self.e.values.update(self.stale, aac_visible_rules='yes', aac_campaign_seen='yes')
        self.assertTrue(self.enabled(self.back()))
        self.view.CanGoBack = False
        self.assertFalse(self.enabled(self.back()))

    def test_escape_works_even_if_the_game_denies_having_started(self):
        self.e.environment['HasGameStartedForTheFirstTime'] = False
        self.e.values.update(self.stale, aac_campaign_seen='yes')
        self.assertTrue(self.enabled(self.back()))

    def test_native_start_works_until_the_sheet_takes_the_lobby(self):
        self.e.values.update(self.stale, aac_campaign_seen='yes')
        start, = self.starts()
        self.assertTrue(self.enabled(start))
        self.enter()
        self.assertFalse(self.enabled(start))
        self.e.environment['IsCtrlDown'] = True
        self.assertFalse(self.enabled(start))

    def test_each_opening_starts_the_rules_from_their_summary(self):
        self.e.values.update(aac_rules_focus='rows', aac_rules_saved='difficulty')      # de una Nueva partida anterior
        self.enter()
        self.assertEqual((self.e.values['aac_rules_focus'], self.e.values['aac_rules_saved']), ('summary', ''))

    def test_no_claim_while_the_campaign_beats_or_before_it_was_seen(self):
        self.e.values.update(self.stale)
        self.cycle(30, beat=True)
        self.assertEqual(self.e.values['aac_window'], 'campaign')
        self.assertNotEqual(self.e.values.get('aac_lobby_ingame'), 'yes')
        self.e.values.clear()
        self.e.values.update(self.stale, aac_window='lobby')
        self.cycle(30)
        self.assertEqual(self.e.values['aac_window'], 'lobby')
        self.assertNotEqual(self.e.values.get('aac_lobby_ingame'), 'yes')

    def test_claim_renews_the_state_and_announces_the_lobby(self):
        self.enter()
        v = self.e.values
        for name in ('aac_start_busy', 'aac_geo_open', 'aac_campaign_focus', 'aac_pa_said', 'aac_pa_char', 'aac_sw_char',
                     'aac_sw_cursor', 'aac_campaign_seen'):
            self.assertEqual(v[name], '', name)
        self.assertEqual((v['aac_lobby_ingame'], v['aac_lobby_active'], v['aac_window'], v['aac_stack']), ('yes', 'yes', 'lobby', 'lobby'))
        self.assertEqual(len(v['aac_sw_rollover']), 4095)
        self.assertIn(f'AACW1|{SESSION}|gggg|r|lobby|AAC_END|', v['aac_window_pending'])
        self.assertFalse(self.enabled(self.back()))   # hasta que el aviso sale, como en una partida nueva
        v['aac_window_pending'] = ''
        self.assertTrue(self.enabled(self.back()))
        self.assertTrue(self.ask(sw.LIVE))

    def test_escape_does_not_wait_for_the_announcement(self):
        self.e.values.update(self.stale)
        self.cycle(3, beat=True)
        self.cycle(5)
        self.assertEqual((self.e.values['aac_lobby_ingame'], self.e.values['aac_window']), ('yes', ''))
        self.assertTrue(self.enabled(self.back()))   # los observadores no han respondido
        for window, pending, expected in (('lobby', '', True), ('lobby', 'x', False), ('geography', '', False),
                                          ('lobby_character', '', False), ('rules', '', False), ('rules_preset', '', False)):
            self.e.values.update(aac_window=window, aac_window_pending=pending)
            self.assertEqual(self.enabled(self.back()), expected, (window, pending))

    def test_an_unanswered_claim_is_repeated(self):
        self.e.values.update(self.stale)
        self.cycle(3, beat=True)
        self.cycle(5)
        shown = []
        for _ in range(12):
            self.cycle()
            shown.append(self.observer())
        self.assertIn(False, shown)       # se ocultan otra vez…
        self.assertTrue(shown[shown.index(False) + 1])   # …y vuelven a mostrarse
        self.assertGreaterEqual(shown.index(False), 3)

    def test_the_lobby_is_not_taken_again_until_the_campaign_returns(self):
        self.enter()
        self.e.values['aac_start_busy'] = 'yes'
        self.cycle(30)
        self.assertEqual(self.e.values['aac_start_busy'], 'yes')
        self.assertEqual(self.e.values['aac_window'], 'lobby')
        self.cycle(1, beat=True)
        self.cycle(5)
        self.assertEqual(self.e.values['aac_start_busy'], '')

    def test_in_game_the_sheet_replaces_the_summary_and_the_confirm_guard(self):
        guard, map_key = self.blocks['aac_lobby_confirm_guard'], self.blocks['aac_geo_open']
        self.enter()
        self.e.values['aac_window_pending'] = ''
        self.assertFalse(self.enabled(guard))
        self.assertTrue(self.enabled(map_key))
        new = dict(aac_lobby_session=SESSION, aac_lobby_active='yes', aac_window='lobby', aac_window_pending='')
        self.e.values.clear()
        self.e.values.update(new)
        self.e.environment.update(HasGameStartedForTheFirstTime=False, IsPauseMenuShown=False)
        self.assertTrue(self.enabled(guard))
        self.assertTrue(self.enabled(map_key))
        self.assertFalse(self.ask(sw.LIVE))
        start, = self.starts()
        self.assertTrue(self.enabled(start))

    def test_new_game_back_keeps_waiting_for_the_announcement(self):
        self.e.environment.update(HasGameStartedForTheFirstTime=False, IsPauseMenuShown=False)
        self.e.values.update(aac_lobby_session=SESSION, aac_lobby_active='yes', aac_window='bookmarks', aac_window_pending='')
        self.assertFalse(self.enabled(self.back()))
        self.e.values['aac_window'] = 'lobby'
        self.assertTrue(self.enabled(self.back()))
        self.e.values['aac_geo_open'] = 'yes'
        self.assertFalse(self.enabled(self.back()))

    def test_ctrl_enter_context_in_the_game(self):
        for window in campaign_start.LOBBY_WINDOWS:
            with self.subTest(window=window):
                self.enter()
                self.e.values.update(aac_window=window, aac_window_pending='')
                self.assertTrue(self.ask(campaign_start.context(SESSION, window)))
                self.e.values['aac_lobby_ingame'] = ''
                self.assertFalse(self.ask(campaign_start.context(SESSION, window)))

    def test_sheet_messages_leave_through_the_only_emitter_with_padding(self):
        consoles = [b for b in self.tree.descendants() if b.kind in ('widget', 'state')
                    and any('ExecuteConsoleCommand' in p.value for p in b.properties)]
        owners = {b.get('name') if b.kind == 'widget' else b.parent.get('name') for b in consoles}
        self.assertEqual(owners, {'aac_lobby_bridge', 'aac_lobby_emitter'})
        self.enter()
        show = next(b for b in self.blocks['aac_lobby_emitter'].children if b.get('name') == '_show')
        v = self.e.values
        v[sw.OUTBOX] = f'help help AACSW1|{SESSION}|gggg|rr|x|AAC_END|'
        self.e.run(show)
        self.assertIn('AACW1', self.e.commands[-1])
        self.e.run(show)
        self.assertTrue(self.e.commands[-1].startswith('help help AACSW1|'))
        self.assertGreater(len(self.e.commands[-1]), 8192)
        self.assertEqual(v[sw.OUTBOX], '')
        self.e.run(show)
        self.assertIn('|claimed|started=1 pause=1 selected=1 observer=0 back=1 helper=1 |', self.e.commands[-1])

    def test_enter_has_a_single_receiver_and_ctrl_enter_is_the_start(self):
        self.enter()
        self.e.values['aac_window_pending'] = ''
        confirm = [b.get('name') for b in self.tree.descendants() if b.kind == 'button' and (b.get('name') or '').startswith('aac_sw_')
                   and any(p.key == 'shortcut' and p.value in ('confirm', 'confirm_2') for p in b.properties)]
        self.assertTrue(confirm)
        for name in confirm:
            self.assertIn('Not(IsCtrlDown)', self.blocks[name].get('enabled'))
            self.assertNotIn(campaign_start.SHORTCUT, [p.value for p in self.blocks[name].properties if p.key == 'shortcut'])


class CampaignSideTests(unittest.TestCase):
    def test_the_hud_beats_always_and_marks_the_campaign_only_with_focus(self):
        source = event_accessibility.campaign(read('hud.gui'), SESSION)
        focus = next(b for b in parse(source).descendants() if b.get('name') == 'aac_campaign_focus_state')
        step = next(b for b in focus.children if (b.get('name') or '').endswith('_step'))
        lines = [p for p in step.properties if re.search(r"Set\('aac_(campaign_beat|campaign_seen|lobby_ingame)'", p.value) or 'aac_return_main' in p.value]
        self.assertEqual(len(lines), 4)
        e = GuiEvaluator()
        e.environment.update(HasGameStartedForTheFirstTime=True, GameHasMultiplePlayers=False)
        for owner, expected in (('', ('yes', '', 'yes')), ('yes', ('yes', 'yes', ''))):
            e.values.clear()
            e.values.update(aac_campaign_owner=owner, aac_lobby_ingame='yes', aac_return_main='yes')
            for line in lines:
                eval(line.value[1:-1], {'__builtins__': {}}, e.environment)
            self.assertEqual(tuple(e.values[k] for k in ('aac_campaign_beat', 'aac_campaign_seen', 'aac_lobby_ingame')), expected)
            self.assertEqual('aac_return_main' in e.values, not owner)      # Escape no salió al menú principal

    def test_enter_on_the_pause_menu_row_opens_the_view(self):
        row = next(i for c in pause_menu_sheet.SHEET.categories for i in c.segments if i.key == 'switch')
        self.assertEqual(row.action.action, 'PauseMenu.SwitchCharacter')

    def test_companion_reads_the_sheet_on_the_lobby_surface(self):
        decoder = Decoder(SESSION, {}, **SHEETS)
        wire = f'help help AACSW1|{SESSION}|gg|r|category|0|character|scalar|-1|0|AAC_CATEGORY|Switch Character|AAC_TAB||AAC_TEXT|1080|AAC_END|'
        item, = decoder.feed(('Running console command: ' + wire + ' xx').encode())
        self.assertEqual((item.surface, item.path), ('lobby', ('lobby',)))


LOC = {'FRONTEND_SWITCH_CHARACTER': 'Cambiar personaje', 'lobby_tab_character': 'Personaje', 'lobby_tab_landless_rulers': 'Gobernantes sin tierras',
       'GAME_RULES': 'Reglas de juego', 'IRONMAN_ENABLED': 'Ironman activado', 'IRONMAN_DISBLED': 'Ironman desactivado',
       'JOMINI_MULTIPLAYER_GUI_START': 'Empezar', 'JOMINI_MULTIPLAYER_GUI_SESSION_BACK': 'Volver', 'RULER_DESIGNER_OPEN': 'Crea tu gobernante',
       'MULTIPLAYER_LOBBY_CHOOSE_RANDOM_CHARACTER': 'Personaje aleatorio', 'JOMINI_MULTIPLAYER_GUI_OBSERVE': 'Observar',
       'JOMINI_MULTIPLAYER_GUI_DISABLE_OBSERVE': 'Dejar de observar', 'JOMINI_MULTIPLAYER_GUI_HOST_BUTTON': 'Abrir para multijugador',
       'MULTIPLAYER_GUI_CLICK_TO_SELECT': 'Haz clic en un gobernante', 'FRONTEND_OBSERVER_DESC': 'Observas la partida',
       'MULTIPLAYER_LOBBY_PLAYED_BY_YOU': 'Tu personaje', 'DLC_ENABLED_SHORT': 'Activado', 'DLC_DISABLED_SHORT': 'No activado',
       'lobby_landless_government_filter': 'Filtro', 'any_filter_option': 'Todos'}
NATIVE_LIST = f"DataModelFirst( {sw.LIST}.GetList, '(int32){sw.LIMIT}' )"


def ruler(name: str, ident: int, **values) -> Obj:
    nobody = Obj(IsValid=False, IsSelected=False, GetUINameNotMeNoTooltip='', GetAge=0, GetUINameNoTooltip='')
    house = Obj(GetBaseNameNoTooltip='Cheinnselaig', IsValid=True)
    government = Obj(IsValid=True, GetNameNoTooltip='Feudal', GetName='Feudal', GetAdjective='feudal', IsType=lambda key: False, HasMechanic=lambda key: False)
    base = dict(GetUINameNotMeNoTooltip=name, GetUINameNoTooltip=name, GetNameNoTooltip=name, GetID=ident, GetAge=55, IsValid=True, IsLocalPlayer=False,
                GetPlayable='playable', IsRuler=True, HasDynasty=True, GetHouse=house, GetDynastyHouse=house, GetDynasty=house, HasLandedTitles=True,
                HasDomicile=False, GetDomicile=Obj(GetType=Obj(IsDomicileType=lambda kind: False)), IsLegitimateMemberOfHouse=True, GetDynastyHeadRelationFrame=lambda flag: 9, GetDynastyHeadTooltip='Cabeza de la dinastía',
                GetPrimaryTitle=Obj(GetNameNoTooltip='Petty Kingdom of Meath', IsValid=True), GetGovernment=government,
                GetCapitalLocation=Obj(GetNameNoTooltip='Dublín'), GetRite=Obj(GetAdjectiveNoTooltip='Insular', GetNameNoTooltip='Insular'),
                GetFaith=Obj(GetAdjectiveNoTooltip='Insular', GetNameNoTooltip='Insular'), GetCulture=Obj(GetNameNoTooltip='Irish'),
                GetLiege=nobody, GetPlayerHeir=Obj(IsValid=True, GetUINameNotMeNoTooltip='Domnall', GetUINameNoTooltip='Domnall', GetAge=20),
                HasDifficultyInfo=False, GetDifficultyInfoText='', CanDesignNobleFamily=False, IsSelected=False, GetVassalContract=Obj(IsRightfulLiege=True),
                GetHealthIconFrame=4, GetHealth=5, GetHealthInfo='', IsDeadAndValid=False, GetCourt=[1, 2, 3], GetTraitIndices=[])
    return Obj(**{**base, **values})


class SheetTests(unittest.TestCase):
    def setUp(self):
        self.tab, self.calls = 'character', []
        self.murchad = ruler("Petty King Murchad 'the Honest'", 7, IsLocalPlayer=True)
        camp = Obj(GetType=Obj(GetNameNoTooltip='Campamento', IsDomicileType=lambda kind: False), GetLocation=Obj(GetNameNoTooltip='Kildare'))
        hereward = ruler('Hereward', 9, HasDomicile=True, GetDomicile=camp)
        self.items = [Obj(GetCharacter=hereward, IsSelectable=True, GetUnselectableReason='', OnClick=lambda key: self.calls.append('elegir 9'))]
        self.view = Obj(HasSelectedPlayable=True, IsObserver=False, CanGoBack=True, GetGoBackToolTip='Vuelve al menú',
                        GetSelectedPlayable=Obj(GetCharacter=self.murchad), CanControl=lambda c: True, GetControlToolTip=lambda c: 'Empieza la partida',
                        CanTryStartRulerDesigning=lambda c: False, GetTryStartRulerDesigningDesc=lambda c: 'Solo en una partida nueva',
                        ToggleObserve=None, IsHost=True)
        listing = Obj(IsBuildingList=False, NumberOfShownCharacters=1, GetTotalNumber=40, GetList=self.items)
        dlc = Obj(GetDlc=Obj(GetName='Tours & Tournaments', IsEnabled=True, GetDesc='Viajes'))
        helper = Obj(GetCharacterList=listing, GetDlcCollection=Obj(GetDlcs=[dlc]), CanTryStartLandlessDesigning=lambda c, k: False,
                     GetTryStartLandlessDesigningDesc=lambda c, k: 'No se puede')
        tabs = Obj(IsTabSet=lambda key: self.tab == key, SetTabByKey=lambda key: setattr(self, 'tab', key))
        rule = Obj(GetRule=Obj(GetName='Dificultad'), GetSetting=Obj(GetName='Normal'))
        env = dict(LobbyView=self.view, GetLobbyHelper=helper, PdxGuiTabs=tabs, HasDlcFeature=lambda key: True, IsIronmanEnabled=False,
                   GetCurrentDate=Obj(GetString='26 May, 1080'), CanGetAchievements=False, AccessGameRules='rules',
                   JominiGameRules=Obj(AccessNamedGameRule=lambda key: rule), GuiGameRule=rule, CanMakeMerchantCharacter=False,
                   CanMakeLandlessCharacter=True, CanMakeNobleFamilyCharacter=False, JominiIsHostOrLocal=True, HasHostError=False,
                   IsLandlessMerchant=lambda c: False, IsBetterPlayedWithTGP=lambda c: False, DataModelFirst=lambda model, count: model[:int(count[7:])],
                   SelectLocalization=lambda condition, yes, no: LOC.get(yes if condition else no, yes if condition else no),
                   Localize=lambda key: LOC.get(key, key), GameIsMultiplayer=False, GetPlayer=Obj(IsValid=True),
                   OpenGameRules=None, SetRandomPlayableObserverCharacter=None,
                   CloseGameView=lambda key: None, Character=self.murchad)
        self.h = SheetHarness(self, sw.SHEET, SESSION, {NATIVE_LIST: 'CharacterListItem', 'GetLobbyHelper.GetDlcCollection.GetDlcs': 'DlcItem'},
                              {sw.CHARACTER: 'Character', 'CharacterListItem.GetCharacter': 'Character'}, environment=env, decoder=SHEETS)
        self.h.e.values.update({'aac_lobby_ingame': 'yes', sw.HELPER: 'yes', 'aac_window': 'lobby', 'aac_window_pending': '',
                                'aac_generation': 'g', 'aac_revision': 'r', 'aac_traits_state': 'ready', sw.FILTER: 'Todos'})
        self.mirrors = parse(sw.mirrors())

    def mirror(self) -> None:
        for block in self.mirrors.children:
            for inner, context in self.h.walk(block, {}):
                if (inner.get('name') or '').endswith('_cycle'):
                    self.h.step(inner, context)

    def open(self) -> str:
        self.mirror()
        self.h.settle()
        # Rasgos ya leídos (lobby_traits tiene sus propias pruebas): valiente, para la generación y la persona actuales.
        self.h.e.values.update(aac_traits_owner=self.h.e.values['aac_generation'] + '/7/0', aac_traits_names='Valiente. ',
                               aac_traits_details='Valiente. No teme a nada. ')
        return self.h.speak()

    def walk(self) -> list[str]:
        """Baja hasta que la fila se repite."""
        rows = []
        while True:
            said = self.h.speak('_down')
            if rows and said == rows[-1]:
                return rows
            rows.append(said)
            self.assertLess(len(rows), 60)

    def actions(self) -> list[str]:
        button, = [b for b, c in self.h.live() if b.kind == 'button' and any(p.value == 'confirm' for p in b.properties if p.key == 'shortcut')
                   and self.h.evaluate(b.get('enabled'), **c)]
        return [p.value for p in button.properties if p.key == 'onclick' and 'GetVariableSystem' not in p.value]

    def test_opens_with_the_view_the_date_the_character_and_the_way_out(self):
        self.assertEqual(self.open(), "Cambiar personaje. 26 May, 1080. Elegido: Petty King Murchad 'the Honest', 55 años. Ctrl+Intro: empezar con "
                                      'el personaje elegido. G: elegir en el mapa. Escape: volver a la partida.')
        for back, player in ((False, True), (True, False)):      # sin vuelta, o tras morir sin heredero
            self.view.CanGoBack = back
            self.h.e.environment['GetPlayer'] = Obj(IsValid=player)
            self.assertTrue(self.h.speak('_alt_v', IsAltDown=True).endswith('G: elegir en el mapa.'))

    def test_character_rows_follow_the_window(self):
        self.open()
        rows = self.walk()
        starts = ['Personaje, pestaña, seleccionada', 'Gobernantes sin tierras, pestaña', "Petty King Murchad 'the Honest', 55 años. Tu personaje",
                  'Heredero: Domnall', 'Rasgos: Valiente', 'Rito: Insular', 'Cultura: Irish', 'Casa: Cheinnselaig', 'Petty Kingdom of Meath', 'Gobierno: ']
        self.assertEqual(len(rows), len(starts), rows)
        for row, start in zip(rows, starts):
            self.assertTrue(row.startswith(start), (row, start))

    def test_without_a_character_it_says_how_to_choose_one(self):
        self.view.HasSelectedPlayable = False
        self.assertIn('Ningún personaje elegido', self.open())
        self.assertEqual(self.walk()[-1], 'Haz clic en un gobernante. G: elegir en el mapa.')
        with self.assertRaises(ValueError):   # una fila que solo se lee: Intro no hace nada
            self.actions()

    def test_game_rows_name_state_difficulty_designers_and_start(self):
        self.open()
        first = self.h.speak('zoom_in')
        self.assertTrue(first.startswith('Reglas de juego. Reglas de juego, tecla Alt+R'), first)
        rows = self.walk()
        self.assertEqual(rows[0], 'Ironman desactivado. Logros no disponibles.')
        self.assertEqual(rows[1], 'Dificultad: Normal.')
        self.assertEqual(rows[2], 'Crea tu gobernante, no disponible, solo con el ratón.')
        self.assertIn('Crear un aventurero sin tierras, no disponible, solo con el ratón.', rows)
        self.assertEqual(rows[-1], 'Empezar, tecla Control Intro.')

    def test_enter_opens_the_rules_and_the_random_character(self):
        self.open()
        self.h.speak('zoom_in')
        # GuiEvaluator no llama a las órdenes sin paréntesis: se comprueba la acción del único receptor de Intro.
        self.assertEqual(self.actions(), ['[OpenGameRules]'])
        self.h.speak('zoom_in')
        self.assertEqual(self.actions(), ['[SetRandomPlayableObserverCharacter]'])
        self.h.speak('_down')
        self.assertEqual(self.actions(), ["[CloseGameView( 'find_title' )]", '[LobbyView.ToggleObserve]'])

    def test_choosing_another_character_moves_the_cursor_and_reads_it(self):
        self.open()
        self.h.settle()
        self.view.GetSelectedPlayable = Obj(GetCharacter=ruler('Earl Domnall', 8))
        self.mirror()
        self.h.settle()
        said = self.h.speak()
        self.assertTrue(said.startswith('Cambiar personaje. Earl Domnall, 55 años'), said)

    def test_landless_tab_opens_its_list_and_enter_selects(self):
        self.open()
        self.h.settle()
        self.h.speak('_down')
        self.assertEqual(self.h.speak('_down'), 'Gobernantes sin tierras, pestaña.')
        self.h.press('confirm')
        self.assertEqual(self.tab, 'landless_rulers')
        self.h.settle()
        self.assertEqual(self.h.speak(), 'Gobernantes sin tierras. 1 personajes de 40.')
        self.assertEqual(self.h.speak('_down'), 'Filtro: Todos, solo con el ratón.')
        row = self.h.speak('_down')
        self.assertTrue(row.startswith('Hereward, 55 años, salud '), row)
        self.assertIn('Campamento: Kildare. Seguidores: 3', row)
        self.h.press('confirm')
        self.assertEqual(self.calls, ['elegir 9'])

    def test_landless_list_is_not_reachable_from_the_character_tab(self):
        self.open()
        titles = [self.h.speak('zoom_in').split('.')[0] for _ in range(2)]
        self.assertEqual(titles, ['Reglas de juego', 'Otros botones'])

    def test_home_and_end_go_to_the_extremes_and_repeat_reads_again(self):
        opening = self.open()
        self.assertTrue(self.h.speak('_end').startswith('Gobierno: '))
        self.assertIn(self.h.speak('_home').rstrip('.'), opening)
        self.assertIn(self.h.speak('_alt_v', IsAltDown=True).rstrip('.'), opening)

    def test_a_ruler_chosen_in_the_regions_is_read_once_on_return(self):
        """Sesión d7807172: se oía la fecha y, 0,14 s después, el elegido."""
        self.open()
        self.h.settle()
        self.assertIsNone(self.h.speak())
        values = self.h.e.values
        away = next(b for b in parse(sw.widgets(SESSION)).descendants() if b.get('name') == sw.P + 'away')
        self.assertFalse(self.h.evaluate(away.get('visible')))
        values.update(aac_geo_open='yes', aac_window='lobby_character')
        self.assertTrue(self.h.evaluate(away.get('visible')))
        cycle, = [b for b in away.children if b.kind == 'widget']
        self.mirror()
        self.h.step(cycle)
        self.view.GetSelectedPlayable = Obj(GetCharacter=ruler('Earl Domnall', 8))
        self.mirror()      # los espejos siguen con las regiones abiertas
        self.h.step(cycle)
        values.update(aac_geo_open='', aac_window='lobby', aac_generation=values['aac_generation'] + 'g', aac_revision='r')
        self.assertTrue(self.h.speak().startswith('Cambiar personaje. Earl Domnall, 55 años'))
        self.h.settle()
        self.assertIsNone(self.h.speak())

    def test_no_cycle_that_reads_the_game_starts_when_the_lobby_is_created(self):
        """Un widget oculto ejecuta su ciclo al crearse, y el vestíbulo de una partida nueva nace sin personaje."""
        born = [b for b in parse(sw.widgets(SESSION)).descendants() if b.kind == 'state' and b.get('trigger_on_create') == 'yes']
        self.assertEqual({b.get('name') for b in born},
                         {*sw.VARIABLES_ONLY, 'aac_traits_reset', 'aac_traits_clock'})   # lobby_traits: igual que en la ficha
        for name in sw.VARIABLES_ONLY:
            state = next(b for b in born if b.get('name') == name)
            step = next(b for b in state.parent.children if b.get('name') == state.get('next'))
            for prop in step.properties:
                self.assertIsNone(re.search(r'(GetSelectedPlayable|\bCharacter|GetLobbyHelper)\.', prop.value), prop.value[:200])

    def test_the_cycles_that_open_the_sheet_have_two_ways_to_start(self):
        tree = parse(sw.widgets(SESSION))
        cycles = [b for b in tree.descendants() if b.kind == 'widget' and (b.get('name') or '').endswith('_cycle')]
        self.assertEqual(len(cycles), 5)
        for block in cycles:
            wait = next(b for b in block.children if (b.get('name') or '').endswith('_wait'))
            self.assertEqual(wait.get('trigger_when'), block.get('visible'), block.get('name'))
            self.assertIn('aac_lobby_ingame', block.get('visible'))
            shown = next(b for b in block.children if b.get('name') == '_show')
            self.assertTrue(shown.get('next').endswith('_step'))
        writers = [b.get('name') for b in cycles if f"Set('{sw.READY}'" in str([p.value for c in b.children for p in c.properties])]
        self.assertEqual(writers, [sw.P + 'mirror_person_cycle', sw.P + 'mirror_nobody_cycle'])

    def test_multiplayer_help_does_not_ask_localize_for_the_lobby(self):
        self.view.GetOpenMultiplayerToolTip = 'Abre la partida a otros'
        self.h.e.environment['CanGetAchievements'] = True
        self.open()
        for key in ('zoom_in', 'zoom_in', '_down', '_down'):
            row = self.h.speak(key)
        self.assertTrue(row.startswith('Abrir para multijugador'), row)
        self.assertEqual(self.h.speak('_shift_v', IsShiftDown=True), 'Abre la partida a otros ACHIEVEMENTS_WILL_BE_DISABLED_MULTIPLAYER')

    def test_other_rows_and_dlc(self):
        self.open()
        self.h.speak('zoom_in')
        self.assertEqual(self.h.speak('zoom_in'), 'Otros botones. Personaje aleatorio.')
        self.assertEqual(self.walk(), ['Observar.', 'Abrir para multijugador, solo con el ratón.',
                                       'Volver, tecla Escape. Vuelve a la partida.', 'Tours & Tournaments, Activado.'])

    def test_sheet_is_silent_outside_the_in_game_lobby(self):
        for name, value in (('aac_lobby_ingame', ''), (sw.HELPER, ''), ('aac_geo_open', 'yes'), ('aac_window', 'geography'),
                            ('aac_window_pending', 'x'), ('aac_visible_rules', 'yes')):
            before = self.h.e.values.get(name, '')
            self.h.e.values[name] = value
            self.assertEqual([b.get('name') for b, _ in self.h.live() if b.kind == 'button'], [], name)
            self.h.e.values[name] = before


class SourceTests(unittest.TestCase):
    def test_enter_reaches_only_multiplayer_windows_or_the_ceded_start(self):
        """Sin el guardián de Intro, una fila sin acción no debe accionar un botón nativo (atajo heredado de button_primary)."""
        bindings = key_bindings(read('shortcuts.shortcuts'))
        single = []
        for name in ('multiplayer_lobby.gui', 'multiplayer_types.gui'):
            source = read(name)
            for block, shortcut in native_receivers(parse(source), gui_types(GUI), source):
                clicks = ' '.join(p.value for p in block.properties if p.key == 'onclick')
                multiplayer = 'IsPreparationLobby )' in (block.get('visible') or '') and 'Not(' not in block.get('visible')
                multiplayer |= any(window in clicks for window in ('JominiPasswordPopup', 'PlayerJoinRequest', 'OosWindow', 'MultiplayerSetupWindow'))
                if bindings.get(shortcut) == 'return' and not multiplayer and 'PlayerIsHost' not in (block.get('visible') or ''):
                    single.append(clicks)
        self.assertEqual(len(single), 1, single)
        self.assertIn('[LobbyView.Ready]', single[0])

    def test_a_changed_native_lobby_is_refused(self):
        source = read('multiplayer_lobby.gui')
        for marker in sw.MARKERS:
            with self.assertRaises(ValueError):
                sw.adapt(source.replace(marker, ''))

    def test_rows_without_action_say_so(self):
        rows = {i.key: i for c in sw.CATEGORIES for i in c.segments}
        self.assertEqual({k for k, i in rows.items() if getattr(i, 'action', None)},
                         {'tab_character', 'tab_landless', 'rules', 'random', 'observe'})
        for key in ('design', 'design_merchant', 'design_adventurer', 'design_noble', 'design_republic', 'multiplayer', 'landless_filter'):
            self.assertIn('solo con el ratón', rows[key].text)


if __name__ == '__main__':
    unittest.main()
