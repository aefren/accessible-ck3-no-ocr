"""Colecciones vivas transaccionales con foco separado de la selección del juego."""
from __future__ import annotations

from dataclasses import dataclass, field
from collections import ChainMap
from collections.abc import Mapping
import re
import time

import voice_text


# Claves de voice_text de los nombres de las colecciones de Nueva partida (0.9.2).
LABELS = {'groups': 'label_groups', 'scenarios': 'label_scenarios', 'characters': 'label_characters'}

# Iconos de las descripciones: catálogos ICONS de voice_text_<idioma>.py (0.9.2), en el idioma del juego.
DESCRIPTION_ICONS = voice_text.Localized('ICONS')


def _describe_icon(match: re.Match[str], icons: Mapping[str, str] | None = None) -> str:
    meanings = DESCRIPTION_ICONS if icons is None else icons
    icon = match.group(1)
    if icon not in meanings:
        raise ValueError(f'Icono de descripción no reconocido: {icon}.')
    meaning = meanings[icon]
    label = re.escape(meaning)
    before, after = match.string[:match.start()], match.string[match.end():]
    # El efecto de estrés escribe el concepto junto al icono: «Ganas 20 [icono] de Estrés», «You gained [icon]20 Stress»
    # (voice_text_<idioma>.RULES['stress_after']; 0.7.6.1, sesión af1283c7).
    if icon.startswith('stress_') and voice_text.rule('stress_after').match(after):
        return ' '
    # El efecto nativo inserta el terreno entre «Ventaja» y su valor (voice_text_<idioma>.RULES).
    if icon == 'advantage_icon' and re.search(
            r'(?<!\w)' + label + voice_text.rule('advantage_terrain').pattern, before, re.IGNORECASE):
        return ' '
    # Comparar solo etiquetas completas contiguas, sin cruzar líneas ni
    # quitar repeticiones que pertenezcan al texto original del juego.
    if (re.search(r'(?<!\w)' + label + r'[ \t\xa0]*:?[ \t\xa0]*\Z', before, re.IGNORECASE)
            or re.match(r'[ \t\xa0]*' + label + r'(?!\w)', after, re.IGNORECASE)):
        return ' '
    rest = after.lstrip(' \t\xa0')
    # Una lista de iconos («A, B y C», «A, B and C») sigue sin punto: la conjunción continúa la frase (0.6.15).
    ending = ' ' if rest.startswith((':', ',', ';', '.', '!', '?')) or voice_text.rule('list_continues').match(rest) else '. '
    return ' ' + meaning + ending


@dataclass(frozen=True)
class CollectionRow:
    identity: str
    index: int
    visible: bool
    selected: bool
    enabled: bool
    status: str
    name: str
    description: str = ''


@dataclass(frozen=True)
class CollectionMessage:
    session: str
    window: str
    generation: int
    revision: int
    collection: str
    context: str
    kind: str
    intent: str
    count: int
    row: CollectionRow | None = None
    focus_identity: str = ''


# Formatos de texto del juego 1.20 (gui/preload/textformatting.gui y jomini/basetextformatting.gui) que no están en la
# lista histórica de _clean_description. Los más largos primero, para que «G» no corte «G_light».
GAME_TEXT_FORMATS = '|'.join(sorted('''
    B BER BOL D DIE1 DIE2 DIE3 ENC G G_light I M POE R SUCGLOW TS TUT TUT_KW UND XB Xlight Y Z alert_bold
    aptitude_average aptitude_excellent aptitude_good aptitude_poor aptitude_terrible attacker_color charioteer_blue
    clickable color_black color_blue_gray color_dark_blue color_dark_gray color_dark_green color_goldy_yellow
    color_gray color_green color_light_blue color_light_red color_porple color_red color_white color_yellow
    credits_entries credits_header credits_subheader credits_title date debug default_glow defender_color
    difficulty_very_hard editor_formatting emphasis explanation_link explanation_link_light_background flatulence
    flavor game_link help help_light_background highlight instruction light_background light_background_underline
    medium medium_glow mixed_value no_glow positive_value_toast same scheme_odds_abysmal scheme_odds_excellent
    scheme_odds_high scheme_odds_low scheme_odds_medium strong_glow tooltip_heading tooltip_heading_small
    tooltip_subheading trigger_inactive true_white value variable warning weak_glow zero_value
'''.split(), key=len, reverse=True))


# 0.10.4 (sesiones dd376a37, e5b52e49 y 6239b007, ciclo dinástico; 235bb3c9, personajes de «A Never-Waning Moon»):
# la limpieza solo retiraba enlaces, formatos e iconos de listas cerradas y rechazaba el texto entero ante cualquier
# otro; cada tipo nuevo costaba una prueba del jugador (SITUATION_SUBREGION, OBLIGATION_LEVEL, GLOSSARY, «G;»…). Ahora
# sigue la gramática del motor en todas las superficies (eventos, Nueva partida, controles, hojas, provincias, reloj):
# - un enlace es «U+0015 ONCLICK:TIPO,args » o «U+0015 TOOLTIP:TIPO,args »: metadatos delante de la etiqueta visible;
# - un formato es «U+0015 nombre » (o encadenado, «L;V; »): CK3 lee el nombre hasta el espacio y no lo enseña;
# - un icono que el catálogo no nombra se dice con su clave («catalyst_icon», «Catalyst»);
# - lo que quede suelto se retira: nunca se descarta el texto entero, porque una opción sin leer no se puede elegir.
# Lo que no está catalogado se anota en `unrecognized` y main.py lo escribe en reader.jsonl (markup_unrecognized).
LINK = re.compile(r'\x15(?:ONCLICK|TOOLTIP):([A-Za-z][A-Za-z0-9_]*)(?:,[^\s\x15]*)?[ \t]+')
_NAME = r'[A-Za-z_][A-Za-z0-9_]*(?::[^\s\x15;!]+)?'
FORMAT = re.compile(r'\x15(?!(?:ONCLICK|TOOLTIP):)(' + _NAME + r'(?:;' + _NAME + r')*);?[ \t]*')
ICON = re.compile(r'([\x16@])([A-Za-z0-9_]+)((?::[A-Za-z0-9_]*)*)!')
LEFTOVER = re.compile(r'\x15(?:ONCLICK|TOOLTIP):\S*[ \t]*|\x15(?!!)|\x16(?![A-Za-z0-9_]+(?::[A-Za-z0-9_]*)*!)|[\x00-\x08\x0b\x0c\x0e-\x14\x17-\x1f]')
# Tabla de enlaces de ck3.exe 1.21.1.1 y 1.21.2, sin cambios (cadenas «TIPO,» junto a tag_clickable_callbacks.cpp) más los observados con otra
# forma. Solo sirve para anotar los nuevos en el registro, no para rechazar.
LINK_TYPES = frozenset('''
    ACCOLADE ACCOLADE_TYPE ACTIVITY ACTIVITY_TYPE AI_CONSTRUCTION_SCORE AI_PERSONALITY ARMY ARTIFACT BUILDING
    BUILDING_INSTANCE CHARACTER CONFEDERATION_TYPE COURT_AMENITIES_SETTING COURT_POSITION COURT_POSITION_TYPE COURT_TYPE
    CULTURE CULTURE_ERA CULTURE_INNOVATION CULTURE_PILLAR CULTURE_TRADITION DECISION DISTRICT DOCTRINE DOMICILE_BUILDING
    DYNASTY DYNASTY_HOUSE DYNASTY_PERK EPIDEMIC FACTION FAITH FOCUS GAME_CONCEPT GAME_TRAIT GEOGRAPHICAL_REGION GLOSSARY
    GOVERNMENT_TYPE GREAT_PROJECT HC HOLDING HOLY_ORDER HOLY_SITE HOUSE HOUSE_RELATION_LEVEL HOUSE_UNITY_STAGE
    INSPIRATION LANDED_TITLE LAW LEASE_CONTRACT_TYPE LEGEND LIFESTYLE LM MEN_AT_ARMS_TYPE NICKNAME OBLIGATION_LEVEL PERK
    PROVINCE PUPPET_TYPE RELIGION RELIGION_FAMILY RITE RITE_TYPE ROAD ROAD_TIER SCALED_STATIC_MODIFIER SCHEME
    SCHEME_AGENT_SLOT_TYPE SCHEME_TYPE SECRET SECRET_TYPE SITUATION SITUATION_PARTICIPANT_GROUP_TYPE
    SITUATION_PHASE_TYPE SITUATION_SUBREGION SITUATION_SUB_REGION SPECIFIC_MEN_AT_ARMS_TYPE STATIC_MODIFIER STRUGGLE
    STRUGGLE_PHASE SUBJECT_CONTRACT_GROUP TASK_CONTRACT TAX_SLOT_OBLIGATION TENET TERRAIN TITLE TITLE_TYPE
    TRADE_GOOD_CATEGORY_TYPE TRADE_GOOD_TYPE TRADE_MARKET TRADE_ROUTE TRAVEL_OPTION TRAVEL_PLAN VASSAL_STANCE WAR
'''.split())
KNOWN_FORMATS = frozenset(GAME_TEXT_FORMATS.split('|')) | frozenset('''
    S difficulty_easy difficulty_medium difficulty_hard alert_trial positive_value negative_value bold italic weak P N V
    EMP low high T F L E X font:TitleFont
'''.split())
unrecognized: set[str] = set()


def _icon_name(key: str) -> str:
    words = re.sub(r'^icon_|_icon$', '', key).replace('_', ' ').strip() or key
    return words[0].upper() + words[1:]


def _format(match: re.Match[str]) -> str:
    for name in match.group(1).split(';'):
        if (name not in KNOWN_FORMATS and name.lower() not in KNOWN_FORMATS
                and not re.fullmatch(r'(?:indent_newline|size):[0-9]+', name)):
            unrecognized.add('format:' + name)
    return ''


def _link(match: re.Match[str]) -> str:
    if match.group(1) not in LINK_TYPES:
        unrecognized.add('link:' + match.group(1))
    return ''


def _leftover(match: re.Match[str]) -> str:
    unrecognized.add('leftover:' + match.group(0).strip().encode('unicode_escape').decode('ascii')[:60])
    return ' '


def _clean_description(value: str, icons: Mapping[str, str] | None = None) -> str:
    # Sigue siendo un error lo que el motor no resolvió: no hay etiqueta que leer.
    if any(c in value for c in '[]$'):
        raise ValueError('Descripción de colección sin resolver.')
    meanings = DESCRIPTION_ICONS if icons is None else icons
    value = LINK.sub(_link, value)
    value = FORMAT.sub(_format, value)
    # Capa sobre el catálogo, que es perezoso y sigue el idioma del juego (voice_text.Localized): no se copia.
    extra: dict[str, str] = {}
    for _, key, _ in set(ICON.findall(value)):
        if key != 'aptitude' and key not in meanings:
            unrecognized.add('icon:' + key)
            extra[key] = _icon_name(key)
    if extra:
        meanings = ChainMap(extra, meanings)
    # Los parámetros de un icono («foo:3») no cambian lo que significa; la aptitud se retira más abajo.
    value = ICON.sub(lambda m: m.group(0) if m.group(2) == 'aptitude' else m.group(1) + m.group(2) + '!', value)
    value = LEFTOVER.sub(_leftover, value)
    # Cierres de formato («U+0015 !») y formatos con almohadilla de los textos sin convertir.
    value = re.sub(r'(?:#|\x15)(?:!|(?:difficulty_(?:easy|medium|hard)|indent_newline:[0-9]+|alert_trial|positive_value|negative_value|bold|italic|weak|P|N|V|EMP|low|high|T|F|L|E|S|X)(?=[ \t\r\n]|$)[ \t]*)',
                   '', value, flags=re.IGNORECASE)
    # Las etiquetas pueden estar dentro de enlaces y estilos: expandir los
    # iconos después de retirar esos metadatos permite detectar duplicados.
    # «Un sitio en la corte» (0.6.23, sesión 91a14fd2): «es \x16aptitude:3:inherit_color!media». El icono de aptitud lleva
    # el nivel como parámetro y el juego escribe el nombre después: se retira el icono.
    value = re.sub(r'\x16aptitude:[0-9]+(?::[A-Za-z_]+)*!', '', value)
    value = re.sub(r'(?:\x16|@)([A-Za-z0-9_]+)!', lambda match: _describe_icon(match, meanings), value)
    # Run 70cfe571 (0.3.10): la fecha corta del juego acaba en espacio duro y se oía «1066 .».
    value = re.sub(r'[ \t\xa0]+([:;,]|\.(?!\.))', r'\1', value)
    if any(ord(c) < 32 and c not in '\r\n\t' for c in value):
        raise ValueError('Descripción de colección con caracteres de control.')
    paragraphs = [re.sub(r'[ \t]+', ' ', paragraph).strip()
                  for paragraph in re.split(r'(?:\r?\n){2,}', value)]
    return '\n\n'.join(paragraph for paragraph in paragraphs if paragraph)


def parse_collection(payload: bytes, session: str, *, version: int = 3,
                     contracts: dict[str, dict] | None = None) -> CollectionMessage | None:
    if version not in (3, 4):
        raise ValueError('Versión de colección inválida.')
    parts = payload.decode('utf-8', errors='strict').split('|', 15)
    if len(parts) != 16:
        raise ValueError(f'Campos AAC{version} inválidos.')
    if version == 4:
        sid, window, gen, rev, collection, context, kind, intent, count, identity, index, visible, selected, enabled, status, text = parts
        if text.count('|AAC_DESCRIPTION|') != 1:
            raise ValueError('Encuadre de texto AAC4 inválido.')
        name, description = text.split('|AAC_DESCRIPTION|')
    else:
        sid, window, gen, rev, collection, context, kind, intent, count, identity, index, visible, selected, enabled, status, name = parts
        description = ''
    if sid != session:
        return None
    contract = (contracts or {}).get(collection)
    if not ((window == 'bookmarks' and collection in LABELS) or
            (version == 4 and contract is not None and window == contract.get('window'))):
        raise ValueError('Ventana o colección AAC3 inválida.')
    if not re.fullmatch('g{1,4096}', gen) or not re.fullmatch('r{1,4096}', rev):
        raise ValueError('Secuencia AAC3 inválida.')
    if kind not in ('begin', 'row', 'end', 'error', 'navigate') or not (
        bool(re.fullmatch('[UD]{1,4096}', intent)) if kind == 'navigate' else intent in ('stay', 'up', 'down')
    ):
        raise ValueError('Operación AAC3 inválida.')
    if not count.isdecimal() or not 0 <= int(count) <= 256:
        raise ValueError('Tamaño AAC3 fuera de contrato.')
    if not re.fullmatch(r'[A-Za-z0-9_:.-]+', context):
        raise ValueError('Contexto AAC3 inválido.')
    row = None
    focus_identity = ''
    if version == 4 and kind in ('end', 'navigate') and contract and contract.get('focus') == 'engine':
        if identity and (not re.fullmatch(r'[A-Za-z0-9_:.-]+', identity) or identity not in contract['identities']):
            raise ValueError('Foco de colección ajeno al contrato.')
        focus_identity, identity = identity, ''
    if kind == 'row':
        if not index.isdecimal() or not 0 <= int(index) < int(count):
            raise ValueError('Índice AAC3 fuera de la colección.')
        if any(value not in ('yes', 'no') for value in (visible, selected, enabled)):
            raise ValueError('Estados AAC3 inválidos.')
        if not re.fullmatch(r'[A-Za-z0-9_:.-]+', identity):
            raise ValueError('Identidad AAC3 inválida.')
        if any(c in name for c in '[]$') or any(ord(c) < 32 for c in name):
            raise ValueError('Nombre AAC3 sin resolver o con caracteres de control.')
        description = _clean_description(description)
        if visible == 'no' and (name or description or enabled == 'yes'):
            raise ValueError('Una fila oculta no debe revelar texto ni disponibilidad.')
        if visible == 'yes' and not name.strip():
            raise ValueError('Fila visible sin nombre.')
        row = CollectionRow(identity, int(index), visible == 'yes', selected == 'yes', enabled == 'yes', status, name, description)
    elif any((identity, index, visible, selected, enabled, status, name, description)):
        raise ValueError('Metadatos inesperados en límite AAC3.')
    return CollectionMessage(sid, window, len(gen), len(rev), collection, context, kind, intent, int(count), row, focus_identity)


@dataclass(frozen=True)
class CollectionView:
    message: CollectionMessage
    identity: str
    name: str
    description: str
    state: str
    source: str


@dataclass
class Transaction:
    begin: CollectionMessage
    rows: dict[int, CollectionRow] = field(default_factory=dict)
    invalid: str = ''
    started: float = field(default_factory=time.monotonic)


class CollectionStore:
    def __init__(self, session: str, contract: dict[str, dict[str, object]]) -> None:
        self.session = session
        self.contract = contract
        self.transaction: Transaction | None = None
        self.watermark = (0, 0)
        self.window = ''
        self.positions: dict[tuple[str, str], tuple[str, int]] = {}
        self.collections: dict[tuple[str, str], tuple[CollectionRow, ...]] = {}
        self.selections: dict[str, str] = {}
        self.errors: list[str] = []
        self.navigation_key: tuple[int, str, str] | None = None
        self.navigation_count = 0
        # Sección anunciada por última vez (colección y contexto): una recarga de la misma no se anuncia.
        self.section: tuple[str, str] | None = None

    def observe(self, session: str, window: str, generation: int, revision: int) -> None:
        if session != self.session or (generation, revision) < self.watermark:
            return
        if generation > self.watermark[0] or window != self.window:
            self.transaction = None
            self.collections.clear()
            self.navigation_key = None
            self.section = None
        # La ventana suspendida conserva identidad; los datos se reconstruyen
        # en otra generación antes de restaurar una posición.
        if window == 'main':
            self.positions.clear()
            self.selections.clear()
        self.window = window
        self.watermark = (generation, revision)
        if self.transaction and (generation, revision) > (self.transaction.begin.generation, self.transaction.begin.revision):
            self.transaction = None

    def _view(self, m: CollectionMessage, name: str, description: str, state: str,
              identity: str = '') -> CollectionView:
        source = str(self.contract[m.collection]['source'])
        return CollectionView(m, identity or 'aac_collection_' + m.collection, name, description, state, source)

    def _label(self, collection: str) -> str:
        return str(self.contract[collection].get('label', voice_text.t(LABELS[collection]) if collection in LABELS else collection))

    def accept(self, m: CollectionMessage) -> CollectionView | None:
        if m.session != self.session or m.collection not in self.contract:
            return None
        stamp = (m.generation, m.revision)
        if stamp < self.watermark or (self.window not in ('', m.window) and m.generation <= self.watermark[0]):
            return None
        spec = self.contract[m.collection]
        if m.window != spec.get('window', 'bookmarks'):
            return None
        if m.context not in spec['contexts']:
            if m.kind == 'begin' and stamp > self.watermark:
                self.observe(m.session, m.window, *stamp)
                self.errors.append('Contexto de colección ajeno al contrato.')
                return self._view(m, self._label(m.collection), voice_text.t('collection_context'), 'error')
            return None
        if m.kind == 'begin':
            if stamp <= self.watermark:
                return None
            self.observe(m.session, m.window, *stamp)
            self.transaction = Transaction(m)
            self.navigation_key = None
            # 0.10.4 (sesión 235bb3c9): «Loading collection. You can change section…» se repetía al entrar en cada
            # sección y tras cada Intro. Al cambiar de sección se dice solo su nombre; al recargar la misma, nada: la
            # fila que llega después ya lo dice todo.
            if self.section == (m.collection, m.context):
                return None
            self.section = (m.collection, m.context)
            return self._view(m, self._label(m.collection), '', 'loading')
        if m.kind == 'navigate':
            key = (m.collection, m.context)
            if (stamp <= self.watermark or self.transaction is not None
                    or self.navigation_key != (m.generation, *key) or m.count != self.navigation_count):
                return None
            self.observe(m.session, m.window, *stamp)
            rows = self.collections.get(key, ())
            if not rows:
                return self._view(m, self._label(m.collection), voice_text.t('collection_empty'), 'empty')
            if spec.get('focus') == 'engine':
                return self._engine_focus(m, rows)
            position = self.positions[key][1]
            for step in m.intent:
                position = max(0, min(len(rows) - 1, position + (1 if step == 'D' else -1)))
            return self._focused(m, rows, position)
        tx = self.transaction
        if tx is None:
            return None
        b = tx.begin
        if (m.generation, m.revision, m.collection, m.context, m.intent, m.count) != (b.generation, b.revision, b.collection, b.context, b.intent, b.count):
            return None
        if m.kind == 'row':
            assert m.row is not None
            row = m.row
            if row.index in tx.rows:
                tx.invalid = voice_text.t('invalid_index')
            if row.visible and (row.status != 'known' or row.identity not in spec['identities']):
                tx.invalid = voice_text.t('invalid_identity')
            if row.visible and m.collection == 'characters' and not row.identity.startswith(m.context + ':'):
                tx.invalid = voice_text.t('invalid_scenario_character')
            members = spec.get('members', {})
            if row.visible and members and row.identity not in members.get(m.context, []):
                tx.invalid = voice_text.t('invalid_group_scenario')
            if row.visible and any(r.visible and r.identity == row.identity for r in tx.rows.values()):
                tx.invalid = voice_text.t('invalid_duplicate')
            tx.rows[row.index] = row
            return None
        self.transaction = None
        key = (m.collection, m.context)
        if m.kind == 'error' or tx.invalid or set(tx.rows) != set(range(m.count)):
            reason = tx.invalid or voice_text.t('collection_incomplete')
            self.errors.append(reason)
            self.collections.pop(key, None)
            return self._view(m, self._label(m.collection), voice_text.t('retry_section', reason), 'error')
        rows = tuple(tx.rows[i] for i in range(m.count) if tx.rows[i].visible)
        selected = tuple(row.identity for row in rows if row.selected)
        if m.collection in ('groups', 'scenarios') and rows and len(selected) != 1:
            reason = voice_text.t('selection_ambiguous')
            self.errors.append(reason)
            self.collections.pop(key, None)
            return self._view(m, self._label(m.collection), voice_text.t('collection_unavailable', reason), 'error')
        if selected:
            previous = self.selections.get(m.collection, '')
            if previous and previous != selected[0]:
                dependent = {'groups': {'scenarios', 'characters'},
                             'scenarios': {'characters'}}.get(m.collection, set())
                self.positions = {position_key: value for position_key, value in self.positions.items()
                                  if position_key[0] not in dependent}
            self.selections[m.collection] = selected[0]
        self.collections[key] = rows
        self.navigation_key = (m.generation, *key)
        self.navigation_count = m.count
        if not rows:
            self.positions.pop(key, None)
            return self._view(m, self._label(m.collection), voice_text.t('collection_empty'), 'empty')
        if spec.get('focus') == 'engine':
            return self._engine_focus(m, rows)
        old_id, old_index = self.positions.get(key, ('', 0))
        position = next((i for i, row in enumerate(rows) if row.identity == old_id), None)
        changed = bool(old_id) and position is None
        if position is None:
            position = 0
        elif m.intent != 'stay':
            position = max(0, min(len(rows) - 1, position + (1 if m.intent == 'down' else -1)))
        notice = voice_text.t('focus_moved') if changed else ''
        return self._focused(m, rows, position, notice)

    def _engine_focus(self, m: CollectionMessage, rows: tuple[CollectionRow, ...]) -> CollectionView:
        position = next((i for i, row in enumerate(rows) if row.identity == m.focus_identity), None)
        if position is None:
            self.errors.append('Foco del motor ausente de la colección visible.')
            return self._view(m, self._label(m.collection), voice_text.t('focus_unavailable'), 'error')
        return self._focused(m, rows, position)

    def _focused(self, m: CollectionMessage, rows: tuple[CollectionRow, ...], position: int,
                 notice: str = '') -> CollectionView:
        row = rows[position]
        self.positions[(m.collection, m.context)] = (row.identity, position)
        self.section = (m.collection, m.context)
        state = voice_text.t('selected') if row.selected else voice_text.t('not_selected')
        # 0.10.4 (sesión 235bb3c9): «Available» sobraba, se da por hecho; solo se dice lo que no se puede elegir.
        action = (str(self.contract[m.collection].get('instruction', voice_text.t('press_enter_select')))
                  if row.enabled else voice_text.t('unavailable') + '. ' + voice_text.t('cannot_select'))
        metadata = voice_text.t('collection_row', notice, state, action)
        # La posición («1 of 5») va al final, tras la descripción, para no cortarla al pasar de un personaje a otro.
        position_text = voice_text.t('collection_position', position + 1, len(rows))
        description = '\n\n'.join(part for part in (metadata, row.description, position_text) if part)
        return self._view(m, row.name, description, 'complete', row.identity)

    def expire(self, now: float | None = None) -> CollectionView | None:
        tx = self.transaction
        if tx is None or (time.monotonic() if now is None else now) - tx.started < 12:
            return None
        self.transaction = None
        self.collections.pop((tx.begin.collection, tx.begin.context), None)
        self.errors.append('Tiempo de espera agotado al recibir la colección.')
        return self._view(tx.begin, self._label(tx.begin.collection),
                          voice_text.t('collection_timeout'), 'error')
