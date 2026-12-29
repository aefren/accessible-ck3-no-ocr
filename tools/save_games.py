"""Lectura de una partida guardada (SaveGameItem) común a las hojas de guardar y cargar (0.6.2).

Los textos de SaveGameItem son CUTF8String: Concatenate y las comparaciones esperan CString y el juego
descarta la expresión sin registrar nada (sonda 0.3.2 de la rama retirada del menú de pausa, docs/sonda-menu-pausa-0.3.2.md),
de modo que pasan por GetString_CUTF8String. Las claves de localización de la ventana (LOAD_SAVE_ITEM_DATE…) son plantillas
con SaveGameItem y se montan aquí con sus funciones, como las de Ver guerra (docs/guerras-diplomacia-0.6.md).
"""
from __future__ import annotations

from shortcut_diagnostics import join

ITEM = 'SaveGameItem'


def cut(expression: str) -> str:
    return f'GetString_CUTF8String({expression})'


def optional(condition: str, text: str) -> str:
    return f"Select_CString({condition}, {text}, '')"


def no_achievements(item: str = ITEM) -> str:
    """El trofeo tachado de la fila: por las reglas de la partida o por otro motivo (dos iconos, nunca a la vez)."""
    return f'Or({item}.HasAchievementBlockingGameRules, Not({item}.CanGetAchievements))'


def flags(item: str = ITEM) -> str:
    """Marcas de la partida, cada una tras una coma: Ironman, nube, multijugador, lo que impide cargarla y sin logros."""
    return join([
        optional(f'{item}.IsIronmanSave', "', Ironman'"),
        optional(f'{item}.IsCloudSave', "', en la nube'"),
        optional(f'{item}.IsMultiplayer', "', multijugador'"),
        optional(f'Not({item}.IsValid)', "', no válida, puede cerrar el juego'"),
        optional(f'{item}.HasMissingDLCs', "', faltan DLC'"),
        optional(f'{item}.HasMissingMods', "', faltan mods'"),
        optional(f'{item}.IsDifferentVersion', "', otra versión del juego'"),
        optional(no_achievements(item), "', sin logros'")])


def row(item: str = ITEM, selected: bool = False) -> str:
    """«Nombre del archivo, jugador, marcas»; con «selected», «, elegida»."""
    parts = [cut(f'{item}.GetName'), "', '", cut(f'{item}.GetPlayerName')]
    if selected:
        parts.append(optional(f'{item}.IsSelected', "', elegida'"))
    parts.append(flags(item))
    return join(parts)


def detail(item: str = ITEM) -> str:
    """Lo que enseña la ventana de cargar de la partida elegida: personaje, título, casa, fechas, versión y avisos.

    0.18.6: jugadores de una partida multijugador, partida no válida, reglas que bloquean los logros y el aviso de que
    cargarla los desactivaría (partida con logros y otra suma de comprobación del juego). Los avisos son los del juego.
    """
    return join([
        "'Jugador: '", cut(f'{item}.GetPlayerName'),
        optional(f'{item}.HasValidCharacterToShow', join(["'. Casa: '", cut(f'{item}.GetHouseName')])),
        "'. Título: '", cut(f'{item}.GetTitleName'),
        "'. Fecha: '", f'{item}.GetDate.GetString',
        "'. Última vez jugada: '", f'{item}.GetLastPlayed',
        "'. Versión: '", cut(f'{item}.GetVersionName'),
        optional(f'{item}.HasMissingDLCs', join(["'. '", f'{item}.GetMissingDLCInfo'])),
        optional(f'{item}.HasMissingMods', join(["'. '", f'{item}.GetMissingMods'])),
        optional(f'{item}.IsMultiplayer', join(["'. Jugadores: '", f'IntToString({item}.GetNumberOfPlayers)'])),
        optional(f'Not({item}.IsValid)', join(["'. '", "Localize('LOAD_INVALID_TOOLTIP')"])),
        f"Select_CString({item}.CanGetAchievements, '. Con logros', '. Sin logros')",
        optional(f'{item}.HasAchievementBlockingGameRules', join(["'. '", f'{item}.GetAchievementBlockingGameRulesInfo'])),
        optional(f'And({item}.CanGetAchievements, Not(IsGameChecksumOk))',
                 join(["'. '", "Localize('GAME_CHECKSUM_CHANGED_FROM_SAVE_FILE')"])),
        "'.'"])
