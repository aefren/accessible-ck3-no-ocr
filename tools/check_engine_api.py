"""Comprueba que las funciones de la GUI generada existen en el ck3.exe instalado (0.9.0).

Tras un parche, una función retirada o renombrada no hace fallar la generación: la expresión queda muda en el juego y
solo lo dice error.log. Los nombres de las funciones de datos están en el ejecutable como texto (los cortos, como
valores inmediatos), así que se buscan como subcadena. Sobre las funciones que usa la propia GUI de CK3 1.21.1 el método
encuentra 5125 de 5138. Se aceptan además las macros de game/data_binding y los GetX('clave') de cada base de datos,
que el motor genera sin texto propio. Limitación: comprueba nombres, no a qué tipo pertenecen (en 0.9.0 pasó
HoldingTypeItem.CanConstructBuilding, que existe en otro tipo y CK3 1.21 rechazó al cargar).

Segunda comprobación, la aridad: si la GUI nativa llama a Tipo.Función siempre con argumentos y el mod la llama sin
ellos, o al revés, el motor la rechaza al cargar (0.9.0: HoldingTypeItem.GetTooltip( GetPlayer.Self ) y
HoldingView.GetHoldingUnderConstructionTooltip( GetPlayer.Self )). La prueba definitiva sigue siendo error.log tras
arrancar: CK3 carga toda la GUI en el menú y anota allí cada función desconocida (pdx_data_factory).

Tercera comprobación (0.18.1): las funciones que el juego no usa en su GUI ni en su localización. Existir no basta:
CharacterListItem.GetProwessSkill existe y cerró CK3 al leer su valor. Las de VETTED ya las usaba el mod antes de 0.18.1; una
nueva se rechaza hasta buscar otra que el juego sí use o probarla en una partida y añadirla. Mira nombres, no tipos.

Cuarta comprobación (0.31.0): las vistas que abre, cierra o mira el mod (OpenGameViewData('law_change', …)). Su nombre es un texto,
no una función: CK3 1.21 cambió «succession_law_change» por «law_change» y la fila no abría nada, con un solo «unknown game view» en
error.log al pulsarla.

Uso: python -B tools/check_engine_api.py <carpeta de una generación>
Lista cada nombre que falta con los archivos del mod (tools/*.py) que lo usan; termina con código 1 si alguno lo usa el
propio mod (no solo el original del juego copiado en la generación).
"""
from __future__ import annotations
import argparse
from pathlib import Path
import re
import sys

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))

import build_mod  # noqa: E402

EXPRESSION = re.compile(r'\[([^\[\]"]*)\]')
NAME = re.compile(r'\.\s*([A-Za-z_]\w+)|\b([A-Za-z_]\w+)\s*\(')
# 1.21.2: también las funciones globales sin argumentos ni punto, como PostCommand( GetToggleCompanionAICommand ): el
# patrón anterior solo veía «.Nombre» y «Nombre(», y esa función retirada pasó la comprobación.
BARE = re.compile(r'(?<![.\w])([A-Z]\w+)(?!\s*[.(\w])')
# Funciones que el juego construye o resuelve sin texto propio en el ejecutable (comprobadas a mano).
KNOWN: frozenset[str] = frozenset()

# Funciones sin uso nativo que el mod ya usaba en 0.17.3. 0.30.0: TrimFrontChars, con su código revisado en ck3.exe 1.21.2: recorre dos
# cadenas, sin objetos del juego, igual que TrimBackChars, que sí usa el juego (docs/enlaces-de-los-mensajes-0.30.0.md).
VETTED = frozenset('''AccessActivePage AddTradeMarketToRoute Add_float GetAllGeographicalRegions GetArmyCompositionString GetBookmarkGroup
    GetDiplomacySkill GetExtraIconText GetFirstNameBase GetInfluenceLevel GetInteractionDescription GetIntrigueSkill GetIsValidTaskDesc
    GetLearningSkill GetMAATooltip GetNextPhaseProgressDesc GetNextUpgradeCostBreakdown GetParent GetRawShortcut
    GetRejectEffectDescription GetShortcut GetStackSizeString GetStewardshipSkill GetString_CVector2i GetTotalPerksCount GetTotalSoldiers
    GetTruncatedSupplyChange GetUnlockedPerkCountForTrack GetViewerAlliesCount GetViewerTotal GetY_CVector2i HasDuration
    HasInteractionDescription HasRejectEffectDescription HasSelectedLaw HasTitle HasUnlockTrait IsAltDown IsCenterWindowOpen
    IsCountyTask IsCourtTask IsFullScreenWindowOpen IsInteractionConfirmationWindowOpen IsMapInteractionConfirmationWindowOpen
    IsRightSubwindowOpen IsRightWindowNoSidebarOpen NOP RemoveTradeMarketFromRoute RouteContainsTradeMarket Subtract_float UIntToString
    TrimFrontChars UsesMutuallyExclusiveTitles'''.split())


def used_names(payload: Path) -> dict[str, set[str]]:
    result: dict[str, set[str]] = {}
    for path in payload.rglob('*'):
        if path.suffix not in ('.gui', '.yml', '.txt'):
            continue
        text = path.read_text(encoding='utf-8-sig', errors='replace')
        relative = path.relative_to(payload).as_posix()   # fuera del bucle: calcularla por nombre costaba minuto y medio
        for expression in EXPRESSION.findall(text):
            expression = re.sub(r"'[^']*'", "''", expression)   # los textos entre comillas no son funciones
            names = [dotted or called for dotted, called in NAME.findall(expression)] + BARE.findall(expression)
            for name in names:
                if name[0].isupper():
                    result.setdefault(name, set()).add(relative)
    return result


def game_names(game: Path) -> set[str]:
    """Nombres de la GUI del juego y de sus macros (game/data_binding: ActivityTypeHasCooldown, TenetPopularityIs…)."""
    names: set[str] = set()
    for path in [*(game / 'game/gui').rglob('*.gui'), *(game / 'game/data_binding').glob('*.txt')]:
        names.update(re.findall(r'[A-Za-z_]\w+', path.read_text(encoding='utf-8-sig', errors='replace')))
    return names


def never_used(payload: Path, game: Path) -> list[str]:
    """Funciones de la generación que el juego no usa en ningún .gui, macro ni texto, y que no están en VETTED."""
    names = set(used_names(payload)) - VETTED - game_names(game)
    for path in (game / 'game/localization/english').rglob('*.yml'):
        names -= set(re.findall(r'[A-Za-z_]\w+', path.read_text(encoding='utf-8-sig', errors='replace')))
    return sorted(names)


CALL = re.compile(r'\b([A-Z]\w*)\.([A-Z]\w*)(\s*\(\s*(\)?))?')


def arities(paths) -> dict[tuple[str, str], set[str]]:
    """Tipo.Función → formas de llamada: 'none' (sin paréntesis), 'empty' (()) o 'args'."""
    result: dict[tuple[str, str], set[str]] = {}
    for path in paths:
        for kind, name, paren, close in CALL.findall(path.read_text(encoding='utf-8-sig', errors='replace')):
            result.setdefault((kind, name), set()).add('none' if not paren else 'empty' if close else 'args')
    return result


def arity_mismatches(payload: Path, game: Path) -> list[tuple[str, str]]:
    native = arities([*(game / 'game/gui').rglob('*.gui'), *(game / 'game/localization/english').rglob('*.yml'),
                      *(game / 'game/data_binding').glob('*.txt')])
    used = arities(p for p in payload.rglob('*') if p.suffix in ('.gui', '.yml', '.txt'))
    bad = []
    for key, forms in sorted(used.items()):
        expected = native.get(key)
        if not expected:
            continue
        if (expected == {'args'} and forms - {'args'}) or ('args' not in expected and 'args' in forms):
            bad.append(key)
    return bad


def database_getter(name: str, exe: bytes) -> bool:
    """GetX('clave') se genera a partir de la base de datos de X (CXDatabase) y no está como texto: GetFaithType,
    GetGeographicalRegion o GetBookmarkGroup existen aunque su nombre no aparezca en el ejecutable."""
    if name.startswith('GetAll') and name.endswith('s'):
        # 1.21.2 (ahora que se ven los nombres sin paréntesis): GetAllGeographicalRegions, la lista de toda la base de datos.
        return exe.find(f'{name[6:-1]}Database'.encode()) >= 0
    return name.startswith('Get') and exe.find(f'{name[3:]}Database'.encode()) >= 0


VIEW_CALL = re.compile(r"\b(?:Open|Toggle|Close|Is)GameView(?:Data|Open)?\(\s*'([^'{}]+)'")


def missing_views(payload: Path, exe: bytes) -> dict[str, list[str]]:
    """Vistas usadas en la generación cuyo nombre no está en el ejecutable como texto completo."""
    found: dict[str, set[str]] = {}
    for path in payload.rglob('*.gui'):
        for view in VIEW_CALL.findall(path.read_text(encoding='utf-8-sig', errors='replace')):
            found.setdefault(view, set()).add(path.relative_to(payload).as_posix())
    return {view: sorted(files) for view, files in sorted(found.items()) if b'\0' + view.encode() + b'\0' not in exe}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('payload', type=Path)
    parser.add_argument('--game', type=Path, default=build_mod.GAME)
    args = parser.parse_args()
    exe = (args.game / 'binaries/ck3.exe').read_bytes()
    known = game_names(args.game)
    sources = {p.name: p.read_text(encoding='utf-8') for p in TOOLS.glob('*.py') if p.name != Path(__file__).name}
    missing = 0
    used = used_names(args.payload)
    for name, files in sorted(used.items()):
        if name in KNOWN or name in known or exe.find(name.encode()) >= 0 or database_getter(name, exe):
            continue
        modules = sorted(k for k, text in sources.items() if re.search(rf'\b{name}\b', text))
        if not modules:
            continue   # texto en español o un nombre del original copiado, no del mod
        missing += 1
        print(f'{name}: {", ".join(modules)} ({", ".join(sorted(files)[:3])})')
    print(f'{missing} funciones del mod no existen en {args.game / "binaries/ck3.exe"}.')
    wrong = 0
    for kind, name in arity_mismatches(args.payload, args.game):
        modules = sorted(k for k, text in sources.items() if re.search(rf'\b{name}\b', text))
        if modules:
            wrong += 1
            print(f'{kind}.{name}: argumentos distintos de la GUI nativa ({", ".join(modules)})')
    print(f'{wrong} funciones del mod con argumentos distintos de la GUI nativa.')
    unused = [name for name in never_used(args.payload, args.game) if exe.find(name.encode()) >= 0]
    for name in unused:
        print(f'{name}: el juego no la usa nunca; sin comprobar en una partida ({", ".join(sorted(used[name])[:3])})')
    print(f'{len(unused)} funciones del mod sin uso en el juego y sin comprobar.')
    views = missing_views(args.payload, exe)
    for view, files in views.items():
        print(f'{view}: vista desconocida ({", ".join(files[:3])})')
    print(f'{len(views)} vistas del mod no existen en el juego.')
    return 1 if missing or wrong or unused or views else 0


if __name__ == '__main__':
    raise SystemExit(main())
