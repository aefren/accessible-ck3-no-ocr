"""Cola de construcción (build_queue_window, window_build_queue.gui) con el motor de hojas (1.13.1, AACBQ1)."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'companion'), str(ROOT / 'tests')]
from build_mod import GAME  # noqa: E402
from gui_source import parse  # noqa: E402
from sheet_engine import key_bindings  # noqa: E402
from sheet_harness import Obj, number  # noqa: E402
from test_main_tab_sheets import Logged, environment, harness  # noqa: E402
import build_queue_sheet as bq  # noqa: E402

W, I, R = 'BuildQueueWindow', 'QueueOrConstructionItem', 'BuildQueueReserveItem'
CONTEXTS = {f'{W}.GetActiveConstructionItems': I, f'{W}.GetQueuedItems': I, f'{W}.AccessReserves': R}
LOC = {'BUILD_QUEUE_WINDOW_TITLE': 'Construcciones', 'ACTIVE_LABEL': 'Activa', 'QUEUE_LABEL': 'Cola', 'RESERVES_LABEL': 'Reserva', 'NONE': 'Ninguna',
       'BUILD_QUEUE_NO_ITEMS': 'Cuando pongas una obra en cola, aparecerá aquí',
       'QUEUE_EXPLANATION': 'Las obras en cola empiezan cuando se cumplen los requisitos',
       'RESERVES_EXPLANATION': 'Lo reservado no se gasta en empezar obras'}


def item(log: list, what: str, active: bool = False, kind: str = 'building', position: int = 1, cancel: bool = True) -> Logged:
    """Una obra: los objetos de los otros tipos son nulos, como en el juego (cada tipo tiene su productor)."""
    values = dict(GetWhatTextNoTooltip=what, IsActiveConstruction=active, IsDomicile=kind == 'domicile',
                  IsDistrict=kind == 'district', GetHolding=Obj(GetNameNoTooltip='Dún Pádraig'),
                  GetConstructingProgress=45, GetConstructionEndDate=Obj(GetTimeToDate='3 meses'),
                  GetLocalQueuePosition=position, GetDetailsTooltip='Falta oro', CanCancel=cancel,
                  GetCancelTooltip='No se puede cancelar', GetDomicile=None, GetDomicileBuildingType=None, GetDistrict=None)
    if kind == 'domicile':
        values.update(GetDomicile=Obj(GetName='Campamento'), GetDomicileBuildingType=Obj(GetTierNumber=2))
    if kind == 'building':
        values['GetDistrict'] = Obj(GetType=Obj(GetNameNoTooltip='Distrito del castillo'))
    return Logged(**values, log=log, actions={'OnClick': ('select', what), 'OnCancelClick': ('cancel', what)})


class BuildQueueSheetTests(unittest.TestCase):
    def setUp(self):
        self.log, self.opened, self.reserved = [], [], 0
        self.active = [item(self.log, 'Murallas 2', active=True)]
        self.queued = [item(self.log, 'Distrito de la ciudad', kind='district'),
                       item(self.log, 'Establo', kind='domicile', position=2, cancel=False)]
        reserve = Obj(GetCategoryName='Oro', IsAmountReserved=lambda value: number(value) == self.reserved,
                      OnValueChangeButtonClick=lambda value: self.log.append(('reserve', number(value))))
        self.window = Obj(GetActiveConstructionItems=self.active, GetQueuedItems=self.queued, AccessReserves=[reserve])
        env = environment(('build_queue',), self.opened)
        env.update(Localize=lambda key: LOC.get(key, key), IsDataModelEmpty=lambda model: not list(model),
                   CloseGameView=lambda view: self.log.append(('close', view)))
        self.h = harness(self, bq, CONTEXTS, BuildQueueWindow=self.window, **env)

    def test_native_window_generates(self):
        gui = GAME / 'game/gui'
        bindings = key_bindings((gui / 'shortcuts.shortcuts').read_text(encoding='utf-8-sig'))
        source = (GAME / bq.SOURCE).read_text(encoding='utf-8-sig')
        self.assertEqual(bq.SHEET.audit(source, gui, bindings), [])
        generated = bq.SHEET.announce_native(bq.adapt_window(source, 'test'), gui, bindings)
        parse(generated)
        self.assertIn('AACBQ1', generated)

    def test_opening_follows_the_native_visibility(self):
        h = self.h
        self.assertTrue(h.evaluate(bq.SPEC.raw))
        # Con una ventana derecha abierta (la vista de condado, F2…F8) la cola no se ve: la hoja tampoco se abre.
        self.assertFalse(h.evaluate(bq.SPEC.raw, IsRightWindowOpen=True))
        self.assertFalse(h.evaluate(bq.SPEC.raw, IsGameViewOpen=lambda view: view in ('build_queue', 'barbershop')))

    def test_active_and_queued_constructions(self):
        h = self.h
        h.claim()
        active = 'Murallas 2. Distrito del castillo en Dún Pádraig. En construcción, 45%. Tiempo restante: 3 meses. Ctrl+Intro: cancelar.'
        self.assertEqual(h.speak(), 'Construcciones. Activa: 1. Cola: 2.')
        self.assertEqual(h.speak('_down'), active)
        self.assertEqual(h.speak('zoom_in'), 'Cola. Distrito de la ciudad. Distrito nuevo en Dún Pádraig. '
                                             'En cola, puesto 1 en su posesión. Ctrl+Intro: cancelar. 1 de 2.')
        self.assertEqual(h.speak('_shift_v', IsShiftDown=True), 'Esperando para empezar la obra: Falta oro')
        self.assertEqual(h.speak('_down'), 'Establo. Campamento, nivel 2. En cola, puesto 2 en su posesión.')
        self.assertEqual(h.speak('_down'), 'Las obras en cola empiezan cuando se cumplen los requisitos.')
        self.assertEqual(h.speak('zoom_out'), 'Activa. Construcciones. Activa: 1. Cola: 2.')

    def test_enter_is_the_native_click_and_ctrl_enter_cancels(self):
        h = self.h
        h.claim()
        h.speak()
        h.speak('_down')
        h.press('confirm')
        # La vista de condado no tapa la cola (no es una ventana derecha): tras el clic nativo, la cola se cierra.
        self.assertEqual(self.log, [('select', 'Murallas 2'), ('close', 'build_queue')])
        h.press('_ctrl_return', IsCtrlDown=True)
        self.assertEqual(h.announce(), 'Construcción cancelada.')
        self.assertEqual(self.log[-1], ('cancel', 'Murallas 2'))
        h.speak('zoom_in')
        h.speak('_down')
        # El botón nativo está deshabilitado: se dice su tooltip y no se cancela.
        h.press('_ctrl_return', IsCtrlDown=True)
        self.assertEqual(h.announce(), 'No se puede cancelar.')
        self.assertEqual(self.log[-1], ('cancel', 'Murallas 2'))

    def test_empty_queue_without_active_constructions(self):
        self.active.clear()
        self.queued.clear()
        h = self.h
        h.claim()
        self.assertEqual(h.speak(), 'Construcciones. Activa: 0. Cola: 0.')
        self.assertEqual(h.speak('_down'), 'Construcciones. Activa: 0. Cola: 0.')
        self.assertEqual(h.speak('zoom_in'), 'Cola. Cuando pongas una obra en cola, aparecerá aquí.')
        self.assertEqual(h.speak('zoom_in'), 'Reserva. Oro: Ninguna. Intro: reservar 100. 1 de 1.')

    def test_reserve_cycles_through_the_native_buttons(self):
        h = self.h
        h.claim()
        h.speak()
        h.speak('zoom_in')
        self.assertEqual(h.speak('zoom_in'), 'Reserva. Oro: Ninguna. Intro: reservar 100. 1 de 1.')
        h.press('confirm')
        self.assertEqual(h.announce(), 'Reserva: 100.')
        self.assertEqual(self.log, [('reserve', 100)])
        self.reserved = 500
        self.assertEqual(h.speak('_up'), 'Oro: 500. Intro: reservar Ninguna.')
        h.press('confirm')
        self.assertEqual(self.log[-1], ('reserve', 0))
        self.assertEqual(h.speak('_down'), 'Lo reservado no se gasta en empezar obras.')


if __name__ == '__main__':
    unittest.main()
