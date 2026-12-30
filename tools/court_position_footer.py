"""Pie de un puesto de la corte (court_position_footer_vbox) como filas de una hoja (0.26.0).

Pedido del jugador (31 de diciembre de 2026, capturas de la ventana de pestes, situaciones y leyendas): el mod debe ser fiel a
lo que se ve. Al pie de Pestes está el médico personal, y al de Leyendas el cronista de la corte: el mismo tipo nativo de
window_court_positions.gui con otro puesto. La hoja no leía ninguno.

En pantalla: el nombre del puesto y de quien lo ocupa, con su salario; el retrato con su opinión; la aptitud, los efectos sobre el
señor y un botón redondo por tarea. Aquí, una fila por dato, en ese orden:

- «Médico personal: Áed ua Canannáin, opinión +65». Intro abre su ficha, como su retrato; Mayús+V lee el tooltip del puesto.
- El salario, la aptitud (Mayús+V: los efectos y su desglose) y los efectos.
- Cada tarea, activa o inactiva. Intro la activa o la desactiva con el comando del botón; Mayús+V, su tooltip.
- Vacante: «Médico personal: vacante». Intro abre el nombramiento, como el botón «más», si el puesto se puede cubrir.

Todo lo que lee CourtPosition o Character cuelga de sus datacontext y solo existe con el puesto ocupado (Scalar.lazy). La
ocupación se pregunta como en window_inventory.gui: GetCharacterEmployedAs('clave').IsValid.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import breakdown_parts
import list_text
from gui_expr import YES, signed
from sheet_engine import Act, NestedRows, Scalar, Sheet
from shortcut_diagnostics import join

SOURCE = 'game/gui/window_court_positions.gui'
TYPE, POSITION, TASK, PERSON = 'CourtPositionType', 'CourtPosition', 'CourtPositionTaskType', 'Character'
TOGGLE = f'{POSITION}.ToggleTaskCmd({TASK}.Self)'
APTITUDE_LIST = f'{POSITION}.GetAptitudeTooltip.GetSubValues'
COLUMNS = (list_text.Column('parts', breakdown_parts.TEXT, "'. '"),)
MARKERS = ('type court_position_footer_vbox = vbox', f'datacontext = "[GetPlayer.GetFirstEmployedOfType( {TYPE}.Self )]"',
           f'datacontext = "[{POSITION}.GetEmployee]"', f'text = "[{TYPE}.CalcTriggeredNameNoTooltip( GetPlayer.Self )]"',
           f'text = "[{POSITION}.GetEmployerSalaryText]"', f'tooltip = "[{POSITION}.GetEmployerSalaryBreakdownTooltip]"',
           f'enabled = "[Or( Character.IsValid, {TYPE}.CanHirePosition( GetPlayer ) )]"',
           f'datacontext = "[{POSITION}.GetAptitudeTooltip]"', f'text = "[{POSITION}.GetEmployerBonuses]"',
           f'visible = "[{TASK}.IsShown( GetPlayer )]"', f'visible = "[{POSITION}.IsActiveTask( {TASK}.Self )]"',
           f'onclick = "[PostCommand( {POSITION}.ToggleTaskCmd( {TASK}.Self ) )]"')


def part(label: str, value: str) -> str:
    """«. Etiqueta: valor», o nada si el juego no tiene ese texto (el tooltip nativo oculta la línea)."""
    return f"Select_CString(EqualTo_string({value}, ''), '', Concatenate('. {label}: ', {value}))"


# Tooltip del puesto (court_position_type_tooltip), con el que se pasa el ratón por el retrato.
TYPE_DETAIL = join([f'{TYPE}.CalcTriggeredDescription(GetPlayer.Self)', part('Efecto sobre el señor', f'{TYPE}.GetEmployerModifierDescription'),
                    f"Select_CString({TYPE}.HasLiegeRequirements, Concatenate('. Requisitos del señor: ', "
                    f"{TYPE}.GetLiegeRequirementDescriptionText), '')",
                    part('Salario', f'{TYPE}.GetEmployerSalaryTextFor(GetPlayer)'), part('Coste de revocación', f'{TYPE}.GetRevokeCostText'),
                    f"Select_CString({TYPE}.HasEmployeeRequirements, Concatenate('. Requisitos del puesto: ', "
                    f"{TYPE}.GetEmployeeRequirementDescriptionText), '')"])
# Tooltips de una tarea (court_position_task_icon_tooltip_widget), con el puesto ocupado y vacante. Las tareas del médico y del
# cronista no tienen modificadores de cortesanos (common/court_positions/tasks): esa línea no se pregunta.
# Sesión 1475c421: la descripción de la orden llega vacía y se oía «. Efecto sobre el señor…»; delante va el nombre de la tarea.
TASK_DETAIL = join([f'{TASK}.GetName',
                    f"Select_CString(EqualTo_string(GetCommandDesc({TOGGLE}), ''), '', Concatenate('. ', GetCommandDesc({TOGGLE})))",
                    part('Efecto sobre el señor', f'{TASK}.GetEmployerModifierDescription({POSITION}.Self)'),
                    part('Al iniciarse', f'{TASK}.GetOnStartEffectDesc({POSITION}.Self)'),
                    part('Efecto sobre el empleado', f'{TASK}.GetEmployeeModifierDescription'),
                    part('Al detenerse', f'{TASK}.GetOnEndEffectDesc({POSITION}.Self)'),
                    part('Coste', f'{TASK}.GetEmployerCostText({POSITION}.GetEmployer.Self)'), "'. '", f'{TASK}.GetDescription'])
VACANT_TASK_DETAIL = join([f'{TASK}.GetDescription', part('Efecto sobre el señor', f'{TASK}.GetEmployerModifierGenericDescription'),
                           part('Al iniciarse', f'{TASK}.GetOnStartEffectGenericDesc'),
                           part('Efecto sobre el empleado', f'{TASK}.GetEmployeeModifierDescription'),
                           part('Al detenerse', f'{TASK}.GetOnEndEffectGenericDesc'),
                           part('Coste', f'{TASK}.GetEmployerCostText(GetPlayer)')])


@dataclass(frozen=True)
class Footer:
    """El pie de una ventana: `key` identifica sus filas y `position` el puesto nativo. `shown`: cuándo lo enseña la ventana."""
    key: str
    position: str
    prefix: str             # el de las variables de la hoja
    shown: str = YES

    @property
    def type(self) -> str:
        return f"GetCourtPositionType('{self.position}')"

    @property
    def visible(self) -> str:
        native = f'{self.type}.IsShown(GetPlayer)'
        return native if self.shown == YES else f'And({self.shown}, {native})'

    @property
    def employed(self) -> str:
        return f"And({self.visible}, GetPlayer.GetCharacterEmployedAs('{self.position}').IsValid)"

    @property
    def vacant(self) -> str:
        return f"And({self.visible}, Not(GetPlayer.GetCharacterEmployedAs('{self.position}').IsValid))"

    @property
    def reader(self) -> str:
        return f'{self.prefix}{self.key}_apt'

    @property
    def contexts(self) -> tuple[str, str, str]:
        return self.type, f'GetPlayer.GetFirstEmployedOfType({TYPE}.Self)', f'{POSITION}.GetEmployee'

    # El desglose es del ocupante y de su nivel: si cambia uno de los dos se vuelve a leer.
    OWNER = join([f'UIntToString({PERSON}.GetID)', "'|'", f'{POSITION}.GetAptitudeText'])

    def segments(self) -> tuple:
        name = f'{TYPE}.CalcTriggeredNameNoTooltip(GetPlayer.Self)'
        held = dict(available=self.employed, context=self.contexts, lazy=True)
        breakdown = list_text.value(self.reader, self.OWNER, 'parts', "'Sin desglose'", "'No se pudo leer el desglose'")
        aptitude = join(["Localize('game_concept_aptitude')", "': '", f'{POSITION}.GetAptitudeText'])
        appoint = Act(f"ShowAppointCourtPositionIfNoEmployee(GetPlayer.GetID, '{self.position}')", enabled=f'{TYPE}.CanHirePosition(GetPlayer)',
                      reason=join(["'No disponible. '", f'{TYPE}.GetLiegeRequirementDescriptionText']), reread=False)
        tasks = f'{self.type}.GetTasks'
        task_shown = f'{TASK}.IsShown(GetPlayer)'
        toggle = Act(f'PostCommand({TOGGLE})', enabled=f'IsValidCommand({TOGGLE})',
                     reason=join(["'No disponible. '", f'{POSITION}.GetIsValidTaskDesc({TASK}.Self)']),
                     said=join([f"Select_CString({POSITION}.IsActiveTask({TASK}.Self), 'Desactivada: ', 'Activada: ')", f'{TASK}.GetName']))
        return (
            Scalar(self.key, join([name, "': '", f'{PERSON}.GetShortUINameNoTooltip', "', opinión '",
                                   signed(f'{PERSON}.GetOpinionOf(GetPlayer)')]), detail=TYPE_DETAIL, person=PERSON, **held),
            Scalar(f'{self.key}_salary', join(["'Salario: '", f'{POSITION}.GetEmployerSalaryText']),
                   detail=f'{POSITION}.GetEmployerSalaryBreakdownTooltip', **held),
            Scalar(f'{self.key}_aptitude', aptitude, detail=join([aptitude, part('Efecto sobre el señor', f'{POSITION}.GetEmployerBonuses'),
                                                                  "'. '", breakdown]), **held),
            # Sin efectos el juego oculta su texto: la fila lo dice, para no preguntar por ellos fuera del contexto del puesto.
            Scalar(f'{self.key}_effects', f"Select_CString(EqualTo_string({POSITION}.GetEmployerBonuses, ''), 'Sin efectos', "
                                          f'{POSITION}.GetEmployerBonuses)', **held),
            Scalar(f'{self.key}_vacant', join([name, "': vacante'"]), self.vacant, TYPE_DETAIL, action=appoint, context=self.type, lazy=True),
            NestedRows(f'{self.key}_tasks', tasks, join(["'Tarea: '", f'{TASK}.GetName', f"Select_CString({POSITION}.IsActiveTask("
                                                         f"{TASK}.Self), ', activa', ', inactiva')"]), None, detail=TASK_DETAIL,
                       # Los elementos de un modelo se crean aunque su lista no se vea: con el puesto vacante, la condición del
                       # propio puesto evita preguntar por la orden y el coste de un CourtPosition nulo.
                       context=self.contexts, visible=f'And({task_shown}, {POSITION}.IsValid)', action=toggle, numbered=False, lazy=True,
                       available=self.employed),
            # Vacante: los botones están apagados y sus tooltips son los genéricos.
            NestedRows(f'{self.key}_idle_tasks', tasks, join(["'Tarea: '", f'{TASK}.GetName', "', no disponible'"]), None,
                       detail=VACANT_TASK_DETAIL, visible=task_shown, numbered=False, lazy=True, available=self.vacant),
        )

    def readers(self, sheet: Sheet) -> str:
        """El desglose de la aptitud, leído solo con su fila enfocada; cuelga del puesto ocupado."""
        focused = f"And({sheet.live}, EqualTo_string({sheet.g('cursor')}, '{self.key}_aptitude'))"
        bound = ' '.join(f'datacontext = "[{context}]"' for context in self.contexts)
        return f'''widget = {{ name = {self.prefix}{self.key}_readers size = {{ 1 1 }} alwaystransparent = yes
        visible = "[{self.employed}]"
        widget = {{ size = {{ 1 1 }} alwaystransparent = yes {bound}
            {list_text.reader(self.reader, APTITUDE_LIST, self.OWNER, focused, COLUMNS)}
        }}
    }}'''

    @property
    def variables(self) -> tuple[str, ...]:
        return list_text.names(self.reader, COLUMNS)


def check(game: Path) -> None:
    source = (game / SOURCE).read_text(encoding='utf-8-sig')
    for marker in MARKERS:
        if marker not in source:
            raise ValueError(f'Estructura nativa del pie de un puesto de la corte no reconocida: {marker}')
