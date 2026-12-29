Accessible CK3 (No OCR) {version}

Crusader Kings III accessibility for blind players with a screen reader, using the keyboard only. It is experimental.

Instrucciones en español: LEEME.txt.

Language. CK3 text stays in the game’s language. The mod’s instructions and announcements use Spanish when CK3 is in Spanish and English otherwise. The installer uses English.


REQUIREMENTS

- 64-bit Windows and a screen reader supported by Prism, such as NVDA, ZDSR or JAWS.
- Crusader Kings III {game_version} from Steam.


INSTALL

1. Unzip the package into a folder of your own, for example in Documents. Do not put it inside the game folder.
2. Close CK3.
3. Run install.bat. It looks for the game in your Steam libraries, checks that it is version {game_version}, copies the mod into the game's mod folder (inside Documents) and enables it. It takes about 20 seconds. When it finishes it says the result and waits for you to press a key.

If something fails, it says so in a line that starts with "Error:":

- If CK3 is running, close it and try again. The installer does not close it.
- If your copy of CK3 is outside the {game_version} series, it says which version the mod is for and which one you have, and installs nothing. You have to wait for a version of the mod for your game version.
- If you have the exact patch used to build the mod and a game file is not the one the mod expects, it names the file and installs nothing. Verify the integrity of the game files in Steam and try again.
- If the game is not in a Steam library, tell it where it is. In File Explorer, with this folder open, press Alt+D, type cmd and press Enter. In the console, type this command with your path:
  install.bat -GameRoot "D:\Games\Crusader Kings III"
  start.bat accepts the same option.


PLAY

With your screen reader running, run start.bat. It starts CK3 and the companion program, which is what talks to your screen reader.

Do not start the game from Steam or from the Paradox launcher: the companion would not start and you would hear nothing.


TUTORIAL

If New Game announces the scenario summary, press Up and then Enter on Start Tutorial. In the welcome dialog, use Up and Down to choose a character. Ctrl+Enter starts the tutorial. China requires All Under Heaven.

When a lesson is announced, press Ctrl+Shift+T. On steps with hints, use Up and Down to find “With the mod” for keyboard hints. If a lesson asks you to open a tooltip inside another tooltip, press Enter on “Continue without the mouse”. Escape returns focus to the game.


UNINSTALL

Close CK3 and run uninstall.bat. It removes the mod and disables it. Your saves and your other mods are kept.

Keep this folder while you use the mod: start.bat and uninstall.bat need it.


UPDATING THE MOD

Unzip the new package into another folder, close CK3 and run its install.bat. It replaces the previous version. Then you can delete the old folder.


AFTER A CK3 PATCH

install.bat and start.bat accept other patches in the {game_version} series. Speech or keyboard controls may be affected by game changes. Other series require an updated mod.


MORE INFORMATION

The documentation is in the documents folder: in English in documents\english and in Spanish in documents\spanish.

- documents\english\STATUS.md: what works today, what is missing and the known bugs.
- documents\english\KEYS.md: the keys, window by window.
- If something goes wrong, save the logs before playing again, because start.bat empties them. They are in Documents\Paradox Interactive\Crusader Kings III: aac-dev-logs\current\reader.jsonl, logs\debug.log and logs\error.log, and the crashes folder if the game closed suddenly.
- start.bat also empties console_history.txt, in that same Crusader Kings III folder. CK3 stores every message of the mod there and never trims it, so it could grow beyond 1 GB. If you type your own console commands, their history is lost too.
- To report a bug, open an issue at https://github.com/aefren/accessible-ck3-no-ocr/issues (you need a free GitHub account). Say which window you had open, which key you pressed and what you heard, and attach the logs. Before attaching logs, review the copy and remove personal information. Logs may include paths with your Windows user name, text sent to your screen reader and characters typed when naming a save.
- LICENSE and documents\english\THIRD-PARTY-NOTICES.md: the licenses of the mod and of the components it includes.
