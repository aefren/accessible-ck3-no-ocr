"""0.21.0: linaje, convertirse a otra fe y personalizar un título."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'companion'), str(ROOT / 'tests')]
from build_mod import GAME  # noqa: E402
import campaign_sheets  # noqa: E402
import faith_conversion_sheet as fc  # noqa: E402
import faith_sheet  # noqa: E402
import lineage_sheet as li  # noqa: E402
import title_customization_sheet as tz  # noqa: E402
from gui_source import parse  # noqa: E402
from gui_text import PHRASES  # noqa: E402
import voice_text  # noqa: E402
from sheet_harness import Obj, number  # noqa: E402
from test_main_tab_sheets import BINDINGS, SESSION, candidate, listed_candidate  # noqa: E402
from test_realm_windows import HUD, Base, Calls, listing  # noqa: E402

NEW = (li, fc, tz)


class NoObject:
    """Un objeto que falta: leer de él otra cosa que IsValid es un fallo."""
    IsValid = False


def legacy(name, age, begin, end, style='Sabiduría') -> Obj:
    date = lambda year: Obj(GetYear=year, GetString=f'1 de enero de {year}') if year else NoObject()
    return Obj(GetCharacter=Obj(GetShortUINameNotMeNoTooltip=name, GetAge=age), GetStartDate=date(begin), GetEndDate=date(end),
               GetReignLength=f'{(end or begin) - begin} años', GetPrestigeLevel=2, GetPietyLevel=1,
               GetLifestyle=Obj(IsValid=True, GetName=style) if style else NoObject(), GetDread=0, GetFoundedHouse=NoObject(),
               GetFoundedFaith=NoObject(), WasCulturalHead=False, HasFoughtInWar=False, GetTotalNumberOfWars=0, GetActivitiesHosted=[],
               GetActivitiesAttended=[], GetNumActivitiesHosted=0, GetNumActivitiesAttended=0)


class LineageTests(Base):
    module = li
    contexts = {li.LEGACY: 'LegacyItem'}
    datacontexts = {li.CURRENT: 'LegacyItem'}

    def make(self, past, current):
        window = Calls(GetLegacy=past, GetPlayerHeir=Obj(IsValid=True, GetShortUINameNotMeNoTooltip='Ylva'), GetPlayerHeirLegacy=current,
                       log=self.log, actions={'Close': 'cerrar'})
        return self.sheet(SuccessionEventWindow=window, GetPrestigeLevelName=lambda n: f'Fama{n}', GetPietyLevelName=lambda n: f'Piedad{n}',
                          GetDefine=lambda a, b: 50, GreaterThanOrEqualTo_CFixedPoint=lambda a, b: number(a) >= number(b))

    def test_past_characters_and_you(self):
        h = self.make([legacy('Ragnar', 60, 1066, 1090), legacy('Bjorn', 40, 1090, 1101, style=None)], legacy('Ylva', 28, 1101, None))
        self.assertEqual(self.read(h), ['Ragnar, 60 años. Jugado: 1066 a 1090 (24 años). 1 de 2.', 'Bjorn, 40 años. Jugado: 1090 a 1101 (11 años).',
                                        'Ylva, 28 años. Eres tú.'])
        # El personaje actual no tiene fecha final: su detalle no la lee.
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True), 'Fama: Fama2. Devoción: Piedad1. Estilo de vida: Sabiduría')

    def test_first_character(self):
        h = self.make([], legacy('Ylva', 28, 1101, None, style=None))
        self.assertEqual(self.read(h), ['Aún no has jugado con otros personajes.', 'Ylva, 28 años. Eres tú.'])


class ConversionTests(Base):
    module = fc
    contexts = {f'{fc.LIST}.GetList': 'CharacterListItem'}
    datacontexts = {'CharacterListItem.GetCharacter': 'Character'}

    def make(self, can=True, vassals=1, missing=0, same=False, mandala=False):
        mine = Obj(GetNameNoTooltip='Asatru')
        faith = mine if same else Obj(GetName='Catolicismo', GetNameNoTooltip='Catolicismo', HasDoctrineByKey=lambda key: False)
        if same:
            mine.__dict__.update(GetName='Asatru', HasDoctrineByKey=lambda key: True)
        rite = Obj(GetName='Rito latino', GetNameNoTooltip='Rito latino', MakeScope='rito')
        window = Calls(GetFaith=faith, GetRite=rite, CanConvertFaithAndRite=can, GetConversionBlockers='' if can else 'No tienes piedad',
                       CalcPietyCost=300, CalcPietyMissing=missing, GetPietyCostDesc='Base: 300', GetHostilityLevel=2, log=self.log,
                       actions={'ConvertFaithAndRite': 'convertir', 'Close': 'cerrar'})
        row = listed_candidate(candidate('Harald', 5), self.log)
        row.__dict__.update(GetIndex=0, GetText=lambda key: {'acceptance': 'Se convertirá', 'acceptance_desc': 'Opinión +20'}[key])
        preview = Obj(GetVassalList=listing([row] * vassals), GetNumberOfVassals=vassals, GetNumberOfVassalsToConvert=vassals,
                      GetNumberOfSubordinates=0, GetNumberOfSubordinatesToConvert=0, IsSubordinateConversion=lambda i: False,
                      GetConversionActor=lambda i: Obj(GetTitledFirstName='Jarl Ivar'))
        scope = Obj(AddScope=lambda key, value: Obj(ScriptValue=lambda name: 0.35))
        player = Obj(IsValid=True, GetFaith=mine, MakeScope='yo',
                     GetGovernment=Obj(HasGovernmentFlag=lambda flag: mandala))
        return self.sheet(FaithConversionWindow=window, VassalConversionWindow=preview, GetPlayer=player, Rite=rite,
                          GetHostilityLevelName=lambda level: 'Hostil', GuiScope=Obj(SetRoot=lambda root: scope))

    def test_reads_and_converts_with_control_enter(self):
        h = self.make()
        self.assertEqual(self.read(h), [
            'Convertirse a la fe: Catolicismo. Ctrl+Intro: convertirse.', 'Coste total: 300 de piedad.', 'Tu antigua fe te considerará Hostil.',
            'Se convierten contigo tu sacerdote del reino y tu familia cercana. 1 de 1 vasallos se convertirán.',
            'Tu conocimiento de sus preceptos: 35%.'])
        with self.assertRaises(AssertionError):                          # Intro no convierte: ninguna fila lo recibe
            h.press('confirm')
        self.assertEqual(self.ctrl(h), 'Convertirse a la fe: Catolicismo.')
        self.assertEqual(self.log, ['convertir'])

    def test_blocked_says_why_and_does_nothing(self):
        h = self.make(can=False, missing=120, mandala=True)
        lines = self.read(h)
        self.assertEqual(lines[0], 'Convertirse a la fe: Catolicismo. No disponible: No tienes piedad.')
        self.assertEqual(lines[1], 'Coste total: 300 de piedad. Te faltan 120 de piedad.')
        self.assertIn('mandala', lines[-1])
        self.assertEqual(self.ctrl(h), 'No tienes piedad.')
        self.assertEqual(self.log, [])

    def test_own_faith_is_a_rite_change(self):
        self.assertTrue(self.make(same=True).speak().startswith('Convertirse al rito: Rito latino'))

    def test_vassals(self):
        h = self.make()
        h.speak()
        text = h.speak('zoom_in')
        self.assertIn('Vasallos y subordinados. Harald', text)
        self.assertIn('vasallo de Jarl Ivar. Se convertirá', text)
        self.assertIn('Opinión +20', h.speak('_shift_v', IsShiftDown=True))
        h = self.make(vassals=0)
        h.speak()
        self.assertIn('Sin vasallos ni subordinados', h.speak('zoom_in'))

    def test_faith_sheet_opens_it_with_the_native_condition(self):
        row = next(s for c in faith_sheet.CATEGORIES for s in c.segments if s.key == 'convert')
        source = (GAME / faith_sheet.SOURCE).read_text(encoding='utf-8-sig')
        button = next(b for b in parse(source).descendants() if b.get('name') == 'convert_rite')
        squeeze = lambda text: text.replace(' ', '')
        self.assertEqual(squeeze(button.get('visible')), squeeze(f'[{row.available}]'))
        self.assertEqual(squeeze(button.get('onclick')), squeeze(f'[{row.action.action}]'))


class CustomizationTests(Base):
    module = tz

    def make(self, can=True):
        self.window = Calls(GetTitle=Obj(GetNameNoTooltip='Ducado de Kent', GetKey='d_kent'), GetTitleNameText='Kent', GetAdjectiveText='',
                            UsesDefiniteForm=False, CanClickFinish=can, GetCanClickFinishText='' if can else 'El nombre es demasiado corto',
                            log=self.log, actions={'OnClickFinish': 'terminar', 'Close': 'cerrar', 'ToggleUsesDefiniteForm':
                                                   lambda: self.window.__dict__.update(UsesDefiniteForm=not self.window.UsesDefiniteForm)})
        return self.sheet(TitleCustomizationWindow=self.window)

    def finish(self, h):
        h.e.values[tz.FIN] = 'end'
        h.step(next(b for b in parse(tz.watcher()).children if b.get('name') == 'aac_tz_watch'))
        h.settle()

    def test_reads_everything(self):
        h = self.make()
        self.assertEqual(self.read(h), [
            'Personalizar Ducado de Kent.', 'Nombre: Kent. Intro: cambiarlo.', 'Adjetivo: vacío. Intro: cambiarlo.',
            'Nombre corto: desactivado. Intro: activar.',
            'El escudo y el color del mapa se quedan como están: aún no se pueden cambiar con el teclado.',
            'Terminar. Ctrl+Intro; el juego pide confirmación.'])

    def test_type_each_field(self):
        h = self.make()
        h.speak()
        for field, prompt, edit, after in (
                ('name', 'Escribe el nombre del título. Intro o Escape terminan.', dict(GetTitleNameText='Cantia'), 'Nombre: Cantia. Intro: cambiarlo.'),
                ('adjective', 'Escribe el adjetivo del título. Intro o Escape terminan.', dict(GetAdjectiveText='cantio'),
                 'Adjetivo: cantio. Intro: cambiarlo.')):
            with self.subTest(field=field):
                h.speak('_down')
                h.press('confirm')
                h.settle()
                self.assertEqual(h.e.values[tz.EDIT], field)
                self.assertEqual(h.speak(), prompt)
                for key in ('_down', '_up', 'confirm'):                  # las teclas son del campo
                    with self.assertRaises(AssertionError):
                        h.press(key)
                self.assertEqual(self.ctrl(h), 'Termina antes de escribir con Intro o Escape.')
                self.window.__dict__.update(edit)
                self.finish(h)
                self.assertEqual((h.e.values[tz.EDIT], h.e.values[tz.FIN]), ('', ''))
                self.assertEqual(h.speak(), after)
        self.assertEqual(self.log, [])

    def test_short_name_and_finish(self):
        h = self.make()
        for _ in range(3):
            h.speak('_down')
        h.press('confirm')
        self.assertTrue(self.window.UsesDefiniteForm)
        self.assertEqual(h.speak(), 'Nombre corto: activado. Intro: desactivar.')
        h.press('_ctrl_return', IsCtrlDown=True)
        self.assertEqual(self.log, ['terminar'])

    def test_finish_refused_says_why(self):
        h = self.make(can=False)
        h.speak()
        self.assertEqual(self.ctrl(h), 'El nombre es demasiado corto.')
        self.assertEqual(self.log, [])

    def test_native_fields_only_show_while_typing(self):
        adapted = tz.adapt_window((GAME / tz.SOURCE).read_text(encoding='utf-8-sig'), SESSION)
        boxes = [b for b in parse(adapted).descendants() if b.kind == 'editbox_standard_with_label']
        self.assertEqual([b.get('visible') for b in boxes], [f"[{tz.writing('name')}]", f"[{tz.writing('adjective')}]"])
        for box in boxes:
            inner = next(b for b in box.descendants() if b.get('ontextedited'))
            self.assertEqual((inner.get('focus_on_visible'), inner.get('onreturnpressed'), inner.get('oneditingfinished')),
                             ('yes', f'[{tz.END}]', f'[{tz.END}]'))
        closing = [b for b in parse(adapted).descendants() if b.get('enabled') and any(
            p.key == 'onclick' and p.value == '[TitleCustomizationWindow.Close]' for p in b.properties)]
        self.assertIn(f'[Not({tz.EDITING})]', [b.get('enabled') for b in closing])

    def test_typing_echo_in_both_languages(self):
        from main import is_typing
        for noun in ('nombre', 'adjetivo'):
            spanish = f'Escribe el {noun} del título. Intro o Escape terminan'
            for text, language in ((spanish, 'spanish'), (PHRASES[spanish], 'english')):
                with voice_text.speaking(language):
                    self.assertTrue(is_typing(Obj(window='title_customization_sheet', name=text)), (noun, language))


class WindowTests(unittest.TestCase):
    def test_generation_keeps_the_native_shortcuts_audited(self):
        for module in NEW:
            with self.subTest(module=module.__name__):
                hud, files = module.build(GAME, HUD, SESSION, BINDINGS)
                self.assertIn(module.SHEET.root_widget, next(iter(files.values())) if isinstance(files, dict) else files)
                self.assertIn(module.SPEC.prefix + 'open', hud)

    def test_a_child_window_is_read_before_the_one_that_opens_it(self):
        order = [s.focus for s in campaign_sheets.layer('dialog')]
        for child, parent in (('game_dialog', 'title_customization'), ('title_customization', 'title'), ('faith_conversion', 'faith')):
            self.assertLess(order.index(child), order.index(parent), (child, parent))


if __name__ == '__main__':
    unittest.main()
