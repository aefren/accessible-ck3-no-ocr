# Accessible CK3 (No OCR): what works today and what is missing

Mod version: **0.31.2 experimental**. Game version: **Crusader Kings III 1.21.x**. Status reviewed on 2 January 2027.

This document tries to be honest: it says what the mod already lets you do with a screen reader, what cannot be done yet, and the known bugs. The keys for each window are in [KEYS.md](KEYS.md). Spanish version: `ESTADO.md`.

**Language.** CK3 text stays in the game’s language. The mod’s instructions and announcements use Spanish when CK3 is in Spanish and English otherwise. The installer uses English.

## What it is

Accessible CK3 (No OCR) makes Crusader Kings III playable with a screen reader and the keyboard alone. It is developed by a blind person, who is also the one who tests it.

It has two parts:

- **The mod**: adapts the game's windows so they can be browsed with the keyboard. It reads the game's real texts, tooltips and buttons, and presses the same buttons a mouse click would. It does not simplify the game or decide for you: requirements, costs, confirmations and chances are kept.
- **The companion program**: runs alongside the game and sends to your screen reader what the mod tells it.

It uses no OCR, no image recognition, no artificial intelligence during play and no internet connection. It does not use the mouse either, with two exceptions explained below.

More than 70 in-game windows and panels have their own reading, plus the main menu, New Game and the pause menu. The project started on 23 September 2026.

## Before you start: requirements and limits

- **64-bit Windows** and a **screen reader**. The companion uses Prism to detect readers such as NVDA, ZDSR and JAWS. Start only the reader you want to use. The player confirmed in-game speech with NVDA. Other screen readers still need testing with this version. Output on a physical braille display still needs testing.
- **CK3 1.21.x from Steam.**
- **DLC**: the mod is developed and tested with these 13 DLC: The Royal Court, Tours and Tournaments, Roads to Power, All Under Heaven, Khans of the Steppe, The Northern Lords, The Fate of Iberia, Legacy of Persia, Friends and Foes, Wards and Wardens, Garments of the Holy Roman Empire, Fashion of the Abbasid Court and Elegance of the Empire. It has not been tested with Legends of the Dead, Silk & Silver, By God Alone, Coronations or Wandering Nobles: the game works with them, but the windows and events they add may not be read. Cosmetic, art, building and music packs do not change what the mod reads.
- **Always start with `start.bat`**, with your screen reader already running, not from Steam or the Paradox launcher. Otherwise the companion does not start and you will hear nothing.
- **Single player only.** In multiplayer the mod does nothing.
- **Language.** CK3 text stays in the game’s language. The mod’s instructions and announcements use Spanish when CK3 is in Spanish and English otherwise. The installer uses English.
  The player has tested the main menu, New Game, the China tutorial, Dynastic Cycle events, F1 and the county view in English, among other features. Most testing was in Spanish.
- **Ironman, achievements and other mods**: not checked, and nothing is promised. The mod replaces many game windows, so it is likely to clash with other interface mods.
- **Memory**: in the developer's measurements, CK3 uses about 9 GB in a campaign with the mod, against about 8 GB without it.
- **The two mouse exceptions**: the game only lets you station men-at-arms with a click on the map, and change the appearance of a message with a click on its list. In those cases, when you ask for it with the keyboard, the companion makes that click on what you chose, checks the result and tells you, including if it fails. Then it puts the pointer back.
- **It is experimental**: there may be bugs and the occasional game crash. Further down you will find which logs help to track them down.

## Install, play and uninstall

The usual way is the release package: a zip with `install.bat`, `start.bat` and `uninstall.bat`. It carries everything it needs, so there is nothing else to install. Its `README.txt` file repeats these steps.

1. Unzip it into a folder of your own, for example in Documents, not inside the game folder. Keep that folder while you use the mod: `start.bat` and `uninstall.bat` need it.
2. Close CK3 and run `install.bat`. It looks for the game in your Steam libraries, checks that it belongs to the 1.21.x series, copies the mod into the game's mod folder (inside Documents) and enables it. It takes about 20 seconds. When it finishes it says the result and waits for you to press a key.
3. To play, start your screen reader and run `start.bat`. It starts CK3 and the companion.
4. To uninstall, close CK3 and run `uninstall.bat`. It removes the mod and disables it. Your saves and your other mods are kept.

The installer's messages are in English (since 0.10.0), whatever the language of the game or of Windows. If something fails, it says so in a line that starts with "Error:". The most likely cases:

- **CK3 is running**: close it; the installer does not close it.
- **A game version outside 1.21.x**: it says which version the mod is for and which one you have, and installs nothing. You have to wait for a version of the mod for your game version.
- **A file differs on the exact patch used to build the mod**: it names the file. Verify the integrity of the game files in Steam and try again.
- **The game is not in a Steam library**: tell it the folder. In File Explorer, with the package folder open, press Alt+D, type `cmd` and press Enter; in the console, type `install.bat -GameRoot "D:\Games\Crusader Kings III"` with your path. `start.bat` accepts the same option.

**Updating the mod**: unzip the new package into another folder and run its `install.bat`, which replaces the previous version. Then you can delete the old folder.

After a CK3 update, `start.bat` accepts other 1.21.x patches. Changes to the game may affect speech or keyboard controls. For other series, such as 1.22.x, you need an updated mod.

**From source code**, like the developer, you need Python 3 (tested with 3.12) with numpy and Pillow. `dev_install.bat` generates the mod from your copy of CK3, because the repository contains no game files, and takes about two minutes; if nothing in the generator or the game changes afterwards, it reuses the generated mod and only copies it, in about 30 s. `dev_prepare.bat` generates it without installing, also with the game open. After that you use `start.bat` (or `dev_start.bat`, which starts the game in debug mode) and `dev_uninstall.bat`.

## How the status of each feature is shown

- **Tested**: the developer has used it in a campaign with a screen reader and it worked.
- **Partly tested**: the main part was tested; some specific action could not be tested yet (it says which).
- **Unconfirmed** means the feature is implemented but still awaits confirmation with a screen reader. A log can show that text was sent without establishing that it was heard.

### Note about game version 1.21

Version 0.14.0 resumed the 0.x series after 1.13.0. Its package was built with CK3 1.21.2. Installation and launch accept 1.21.x patches. Other patches may change how windows work.

Much of the screen reader testing took place on CK3 1.20. F1, Tips, marriage and activities were tested again on 1.21. On 1.21.2 the player confirmed navigation in the county and construction views, opening a market, the empty construction queue and part of the China tutorial. Domicile, knights, inventory and the ledger still need a closer review. Earlier tests of F3, naming children, hired troops, trade and interactions do not cover every patch change.

### What you hear for a window the mod does not read

If you hear “Game window not read yet”, the next Enter may go to the game. Try Escape to go back. Some unsupported windows may open without a warning.

## What you can already do

### Main menu and saved games

- **Tested**: browsing the main menu by sections: the menu, the Character of the Week, social media, DLC and version, with the game's tooltips.
- **Tested**: Continue the last campaign.
- **Unconfirmed**: the notice that the campaign has not started loading 15 seconds after pressing Continue.
- **Tested**: Load Game and Settings from the main menu.
- The other menu options (multiplayer, achievements, encyclopedia, credits, account) and the Start and Game Rules buttons of the Character of the Week **are only read**: the mod does not let you activate them yet.

### Starting a new campaign

- **Tested**: reading and closing the tutorial welcome. In 1.13.8 the player reopened it with Up then Enter from the New Game summary and started the China tutorial with Ctrl+Enter.
- **Tested**: choosing the date, scenario and featured character, with their full sheet (traits, skills, lineage, history, companions) and tooltips.
- **Fixed in 0.10.4, unconfirmed**: the featured characters of "A Never-Waning Moon" (Japan, 1066) said "Collection incomplete or not available"; their descriptions are now read. Each item now says its name, whether it is selected, the action, the description and, at the end, its position ("1 of 5"), so the position no longer interrupts the description. "Available" is no longer said (only "Unavailable" when it applies), and "Loading collection" is gone: entering a section says only its name, and reloading the same section after Enter says nothing.
- **Tested**. Browse regions, kingdoms, duchies and counties and select a playable holder. Shift+V selects the holder when reading their details. There is no general list of landless characters.
- **Tested**: reading, changing and applying the Game Rules. Rule categories and presets are not adapted.
- **Tested**: viewing the DLC list (read only, as in the game).
- **Unconfirmed**: changing the difficulty and turning Ironman on or off.
- **Tested**: starting the campaign.

### In the campaign: time, map and notices

- **Tested**: checking the date, speed and pause; speed and pause changes are announced.
- **Tested**: the resource summary: gold with its balance, prestige and fame level, piety and devotion level, renown, soldiers, domain limit and more.
- **Tested**. Move between neighbouring counties, check culture, faith and ruler and return to the capital. Alt+X keeps the last focus after closing the view. Up to ten clockwise slots include read-only sea zones. There is no free map cursor.
- **Tested**: Tips and Alerts, with a third category for diplomatic offers and battle results. "New tip", "New alert" and "New diplomatic notice" are announced.
- **Unconfirmed** (new in 1.13.2): ten alerts that were read as a technical key, such as "action_being_raided_label", now say their name: being raided, nominate a successor, nomadic authority, house ambition, republic tier, company purpose and size, escaping to another realm, and the two great project attacks, which read the game's tooltip. The Ulster log shows the corrected raid alert. Confirmation of all ten with a screen reader is pending.
- **Tested**: the game's notices that appear and disappear on their own (those in the middle of the screen and those in the message log) are read when they appear, and the Message Log keeps the last 75 to read them again.
- **Partly tested** (new in 0.30.0): going through the links and portraits of a message in the log with Right and Left, and opening them with Enter. Characters, titles, holdings, cultures, houses, dynasties and artifacts open. Not tested: opening a holding, a culture, a dynasty and an artifact.
- **Partly tested** (new in 0.30.1): opening the links of a message to a market, a faith, a rite, an epidemic and a legend. The market opens and is read. Not tested: returning from it with Escape, and the others. A doctrine or a tenet opens your Personal Beliefs in its tab, as in the game. A rite opens if it is the one of the message, yours or the main rite of your faith. Links to a trade good, a decision, a holy site, a region or a situation are read but do not open; no message that uses them has been found.
- **Partly tested** (0.27.0 to 0.27.3): Message Settings (M). Reading the groups and each message, with its appearance and its pause, works in a game. So does changing the appearance with Left and Right, since 0.27.3. Searching, toggling the pause, resetting and applying have not been tested yet.
- **Tested**: the outliner: pinned characters, armies, holdings, domicile and titles.
- **Tested**: anyone's interaction menu, with its categories, its difficulty and the reason for unavailable ones.
- **Partly tested.** The mod reads lessons and tips. In CK3 1.21.2, 282 of 538 steps have an extra keyboard hint or a note about a limitation. “Continue without the mouse” is available in the three nested tooltip steps. The player confirmed that the China tutorial worked with a screen reader. Full walkthroughs of all three tutorials remain unverified. [Tutorial controls](KEYS.md#starting-the-tutorial).
- **Tested** (new in 0.20.0): search for a title by name (V), open it, go back to the list and go to its county on the map.

### Events, proposals and confirmations

- **Tested**: events are read in full: title, description, options (also unavailable ones) and their consequences. You can check the characters involved, with their opinion, and open their sheet. It also works with event chains and with the hold court event.
- **Partly tested** (fixed in 0.10.4): the events of a situation (China's dynastic cycle, the Christian Church, Guelphs and Ghibellines, the Great Steppe). Their description could not be read; it now also reads the situation block after the narration: which group you are in, the era or phase with its explanation, and your movement. Also, any event with an unknown link, format or icon is read instead of staying silent. Tested with China's dynastic cycle ("Tension" and "Advancement"); the other situations have not been tested yet.
- **Tested**: naming a newborn child, with the game's suggestions.
- **Tested**: proposals another character sends you (alliance, marriage, call to war, joining a war…), with their letter, effects and answers. **Escape no longer rejects a proposal by accident.**
- **Partly tested** (new in 0.28.0): the marriage proposal you receive, in full. The opinion and the icons of the three portraits, the children, the relation between houses and each side's prestige are read. Not tested yet: the inbreeding figure (fixed in 0.28.1) and a proposal with congenital traits or an alliance.
- **Tested**: the game's confirmations ("Are you sure you want to…?").

### Characters (F1)

- **Tested**: any character's sheet: identity, opinion of you with its breakdown, traits, skills, faith and culture, family and key people with their portrait icons (hostage, with hooks, heir…), realm and resources, titles, rights, diplomacy, modifiers and deaths, and location (direction and number of counties from your capital).
- **Partly tested**: the character's memories. They are read with their dates. Not tested: reversing the order and copying them to the clipboard.
- **Tested**: going from one sheet to another and back to the previous one.
- **Tested**: the family's empty slots: find a spouse, find a concubine, educate a child, offer a ward or a guardian.
- **Partly tested**: the realm neighbours menu: the rulers around your realm, with their direction and soldiers. Neighbours by land are tested. The list by sea and the “at war” notice are **unconfirmed**.
- **Unconfirmed**: the detailed Diplomacy view.
- **Partly tested** (new in 0.21.0): the inventory, yours and other characters', and the details of an artifact with its history. Not tested: equipping, unequipping and the actions on an artifact.
- **Tested** (new in 0.21.0): the lineage, with a single character played.
- **Partly tested**: lifestyle and a child's education focus. Unlocking a perk works. Not tested: resetting perks and choosing a child's focus.
- **Tested**: a character's wars, including other people's, and the war overview.
- **Not read yet**: the new rows of the sheet in 1.21 (merchants, trading posts, company).

### House and dynasty

- **Tested**: house and dynasty, with their members, legacies (also unlocking them) and the history of relations between houses.
- **Unconfirmed**: house aspiration, house unity and other houses.
- **Tested** in 1.20: the domicile (Japanese estate): buildings, upgrades and construction. In 1.21 the window changed and has not been reviewed.

### Your realm (F2) and territory

- **Tested** in 1.20: the summary, domain and income of My Realm. In 1.21 development became prosperity and the domain is grouped by markets; this is also **tested**, including the prosperity, control and popular opinion breakdowns, except for the expanded income breakdowns. **Tested** (0.27.1): each market says your toll, if it is yours, and the goods it is missing.
- **Tested**: laws: reading each group and enacting a new law, with its confirmation.
- **Unconfirmed** (new in 0.31.0; in 0.31.2, opening the window, reading it, going back with Escape and opening a vassal's sheet are confirmed, but changing a law is not): changing the succession, gender, border wars and provincial laws in the "Change law" window: the laws you can choose with their effects and cost, and which powerful vassals approve or oppose. In republics, also the assembly and its votes.
- **Partly tested**: succession and subjects (vassals with their contracts and opinion). Not tested: actions on each subject (give a directive, release a tributary, modify the contract) and the kurultai.
- **Partly tested**: the diarchy. Not tested: moving the balance and ending or securing the regency.
- **Tested**: the county view: data, baronies, modifiers, selected holding and, in 1.21, districts and construction (choose a building, build, upgrade, cancel and queue). **Tested** in 1.13.1 (new in CK3 1.21.2): the district type, "can be built once affordable" and what prevents building, with Shift+V. **Tested** in 0.26.2: the additional buildings and free slots of each district in the list. **Known issue**: the first time you reach a possible building or district, "you cannot afford it" may be missing; Shift+V does say how much gold you lack.
- **Partly tested** (fixed in 0.16.4): the county view gave the value that popular opinion is trending towards as if it were the current one. It now says both. Culture, rite and modifiers move to the Summary. New in the same view: how long modifiers have left, the effects of the opinion, control and prosperity levels, and the breakdowns of the baselines, of each good produced and of the loot. Both opinion values, culture, rite and modifiers are tested. The tax breakdown is still not read.
- **Tested** (new in 1.13.1): in the county view, the holding's settlement size and market (Enter opens the market window), the county's production and the unmet market needs of your holdings, and Enter on the barony's name, which opened the county title in the capitals tested (before, Enter on the selected holding did nothing). **Unconfirmed**: which title opens for other baronies, the holding's road (the tested holding had none) and the **construction queue** (comma) with constructions in it: active and queued constructions, cancelling them with Ctrl+Enter and the reserve. Opening it with nothing queued was tested. Reordering the queue needs the mouse.
- **Tested**: a title's view (duchy, kingdom, empire): holder, vassals, succession and claimants.
- **Unconfirmed**: the title view's actions (create, usurp, destroy, make primary).
- **Partly tested** (new in 0.21.0): customising a title. The window is read. Not tested: changing the name and the adjective. The coat of arms and the map colour cannot be changed.
- **Partly tested** (new in 0.16.0): designating an heir from Succession in My Realm. You hear that it is not available, and why. Not tested: the window where you choose the heir.
- **Partly tested** (new in 0.16.0): a title's history. The changes of holder are read. Escape returns to the title view (fixed in 0.16.1). Not tested: opening a holder's sheet with Enter.
- **Unconfirmed** (new in 0.16.0): finding a vassal to grant it to (or creating a noble and granting it to them) and adding a succession law to it.
- **Unconfirmed** (new in 0.16.0): the Tax Jurisdictions of clan governments: appointing, replacing and dismissing Tax Collectors, changing the Tax Decree and distributing the taxpayers.
- **Partly tested**. Eight county tasks, including Fabricate Claim and Integrate Title, use the focused county. Check it with Alt+X before assigning a task. Court tasks requiring the map and other unrecognised map tasks are still inaccessible.
- **Partly tested**: transferring a vassal, title elections and the vassal contract, opened from Tips. They are read, but sending each one has not been tested.

### Army and war

- **Tested**: the military window (F3): soldiers, levies, men-at-arms, regiments, knights, mercenaries and holy orders; raising armies; hiring mercenaries.
- **Unconfirmed**: accolades (creating one, its window and adding attributes) and knight permissions, new in 0.19.0. The House and Vassals filters of the permissions are read but cannot be changed.
- **Tested**: stationing men-at-arms in a barony of your domain, knowing what the regiment gains in each (with the map click explained above).
- **Unconfirmed**: automated armies: turning them on and their settings.
- **Tested**: the window of a selected army and of an ongoing battle, including status, attrition, supply, commander, troops, phase, advantage, terrain… In battle, Enter can go there or close the window. The game's keys to merge, split or stop armies still work; whether the mod announces them is **unconfirmed**.
- **Raids**. The Ulster log shows Enter on the alert opening the window and navigation through time, progress, raider, defender, troops, garrison, holding, loot, fort and terrain. Escape returned to Tips. The loot breakdown, terrain effects, character sheets, holding selection, Go There, Close and your own raids remain **unconfirmed** with a screen reader.
- **Tested**: declaring war (casus belli, targets, costs) and the list of your wars.
- **Partly tested**: peace from the war window. The terms of a white peace and of enforcing your demands are read, and enforcing them ended the war. Not tested: surrendering, offering a white peace, choosing hostages and the attacker's allies. When declaring war you hear why it is not available (“No Casus Belli chosen”).
- **Tested**: calling an ally to war; the ally accepted and joined. **Unconfirmed**: intervening in someone else's war.
- **Partly tested**: the summary of a finished battle.
- **Tested** (new in 0.16.0), with a victory: the result of a war: who won, the losses on each side and what is gained and lost.
- **Partly tested** (new in 0.16.0): the siege window. The time left, the progress and both sides were read. **Unconfirmed**: siege weapons, supplies, disease, walls, loot and assaulting.
- **Unconfirmed** (new in 0.16.0): choosing or removing an army's commander.

### Council, court, intrigue, factions and decisions

- **Tested**: the council (F4): each position with its councillor, opinion and skill; appointing and replacing councillors; choosing their tasks.
- **Tested**: the court (F6): courtiers, prisoners and court positions (appointing and their tasks). The buttons to invite champions or claimants are read.
- **Tested**: trade (F5), from the ruler's side: your routes with their goods, editing and removing them, commission routes, your markets with their unmet needs and your holdings, and merchant clients (commissioning a route with Ctrl+Enter). As in the game, F5 does not open for a character without land, unless they are a merchant. **Unconfirmed** (new in CK3 1.21.2): turning automated routes on and off with Enter. Profit routes and incoming commissions are also implemented in profit mode. Automation may hide planning controls.
- **Tested**: the commission window (market, trade goods by category with their balance, options, effects, answer, cost and sending with Ctrl+Enter). In the same window, the monopoly choices and the toll level are not read yet.
- **Partly tested**. The market, tolls, goods, needs and sellers were read. The planner announced length, stops, capacity and profit. The player confirmed adding markets without a mouse and creating the Bohemia–Moravia route. The map list holds up to 12 markets. Reasons for disabled tabs, buyers, best trades, removing stops, recommended goods, confirming edits and Route Results remain **unconfirmed**.
- **Tested**: each courtier or guest in three lines: identity, skills, and house and traits.
- **Partly tested** (new in 0.24.0): recruiting a guest with Ctrl+Enter, the title they have a claim on, how many people are at court and the number of positions. Not tested: “Lowborn” for those without a house, the sorting criterion, and sorting and filtering courtiers.
- **Partly tested** (new in 0.29.0): the full Prisoners tab. Each prisoner is read with their opinion, their buttons with their availability and the reason, and the mass actions. Executing or releasing a prisoner first opens a window with the effects, and releasing works. Not tested: ransom, the prison interactions, carrying out a mass action and, with more than four prisoners, their skills, house, traits, sorting and filters.
- **Tested** (new in 0.29.0): the breakdown of gold income and expenses (Alt+Z and Shift+V). Alt+Z may be off by one; the breakdown gives the figure on screen.
- **Tested**: intrigue (F7): schemes, hooks and secrets.
- **Unconfirmed** (new in 0.16.0): the agent slots of each of your schemes: who fills them and what they contribute, inviting someone, removing them and turning automatic invitations on.
- **Tested**: factions (F8): joining, leaving, pressing demands and creating a faction.
- **Partly tested**: decisions (F9) and their detail, also those with options, such as Isolate Capital. Choosing an option and taking the decision remain to be tested.
- **Unconfirmed** (new in 0.15.0): decisions that ask you to choose a character, a county, a rite, a tenet, a holy site, a trade route, a market, an artifact, a building, a goods category or a monopoly.
- **Tested**: the royal court: header, tabs, Throne Room and holding court.
- **Tested**: almost all interactions with other characters (ask for an alliance, invite to court, accuse, schemes…) with their expected answer, cost and effects. **Unconfirmed** (new in CK3 1.21.2): choosing an existing trade monopoly in the interaction window, for example to break it.
- **Unconfirmed** (new in 0.15.0): choosing another title, artifact, district or men-at-arms unit in an interaction's window.
- **Partly tested** (new in 0.15.0): granting a court position. The positions are read with their aptitude and salary, and Escape leaves the window. Not tested: choosing one and sending it.
- **Unconfirmed** (new in 0.15.0): revoking a title, granting titles, blackmailing or exposing a secret, and asking for a council or court position.
- **Tested**: arranging a marriage: candidates, sorting and filtering, and sending the proposal.
- **Partly tested**: the full detail when arranging a marriage. Offspring, congenital traits and the lack of an alliance are read. Not tested: alliances with their military strength.

### Succession, when your ruler dies

- **Unconfirmed** (new in 0.15.0): the succession window. It says what happened, how long you played the character and who your heir is, with the inherited titles, the lost titles and your lineage. You can continue as the heir or choose another destiny. Without an heir, you can choose another character, observe or exit. If an event is open at the same time, the event is read first.

### Religion and culture

- **Tested**: the faith and culture views: doctrines, tenets, virtues and sins, holy sites, traditions, eras and innovations.
- **Unconfirmed** (new in 0.21.0): converting to another faith or rite, with its cost and the vassals who would follow you.
- **Partly tested**: creating or reforming a faith. Actually creating one remains to be tested, because it takes a lot of piety.
- **Unconfirmed**: diverging from your culture.
- **Partly tested**: personal beliefs: adopting and changing a dogma. Not tested: rejecting a dogma and the Doctrines tab.

### Activities, situations, legends and epidemics

- **Tested**: the activity list, each activity's detail and the planner: type, a single destination (up to eight locations listed) and options, up to starting it.
- **Unconfirmed**: answering an activity invitation.
- **Tested** (fixed in 0.16.1): planning a feast and starting it. Before, CK3 could crash when the planner opened.
- **Partly tested** (0.16.2): the events that come up during an activity (feast, hunt, tour, tournament, wedding, funeral, chariot race…). In a feast, the title, description, main characters and options are read. **Tested** in 0.16.3: choosing an option no longer crashes CK3; six feast events were answered through to the end.
- **Unconfirmed** (new in 0.23.0): an ongoing activity's window (Alt+A): state, time, phases, characters, guests, log and conclusion with its effects; choosing or changing your intent; and a hunt's success chance and rewards. Parts specific to other activities, such as tournaments, tours or pilgrimages, are not read, nor is the progress of a nomadic great hunt.
- **Unconfirmed** (new in 0.16.0): the guests when planning an activity: including or excluding categories, choosing the honored guests and knowing who will accept and how long they take to arrive.
- **Tested**. Current situations, phase, regions and participants are read. Catalysts, future phases and situation-specific details remain unread.
- **Tested**: Situations separates yours from the others, as the window does. **Not confirmed**: Ctrl+Enter shows or hides the shortcut of each one.
- **Tested**: epidemics in your realm, nearby and worldwide, with the detail of each outbreak and its infection level.
- **Tested**: the personal physician at the bottom of Epidemics, with their aptitude and tasks, and the place of the outbreak as a link to its barony.
- **Tested**: Legends (L or Ctrl+2) with no legend at all. **Not confirmed**: an actual legend, distant legends, the library and the court chronicler, who only exists with the Legends of the Dead DLC. Still missing: the chronicle, where a legend is promoted, upgraded and completed, and the creation window.

### Pause menu

- **Tested**: the pause menu, saving (typing the name) and quitting to the menu or to the desktop.
- **Tested**: loading a game from the pause menu, fixed in 0.18.5. Before that, the mod sometimes went silent after loading. If it happens again, quit to the main menu and load from there.
- **Tested** (new in 0.25.0): Switch Character. Before, the view was silent and not even Escape worked. Tested: opening it, choosing another ruler in the regions (G and Alt+V) or at random, browsing the list of landless rulers, continuing the campaign as one of them or as the random ruler (Ctrl+Enter) and returning without changing (Escape). Also the rules (Alt+R), which are read-only once the campaign has started, as in the game. Not tested: observing, and continuing as a ruler chosen in the regions. Creating a ruler, opening for multiplayer and the list filter are only read.
- **Tested**: Settings. The language, screen mode, resolution, monitor and graphics card lists are only read; so are the interface and render scales. Sliders (volumes and delays) change step by step.

## What cannot be done yet

These are the main limitations of this version.

1. **Moving armies.** The mod cannot issue marching orders from the keyboard. You can use army automation for movement during wars. The game’s merge, split and halt shortcuts remain active when allowed. Selecting several armies and reorganising them still lack an accessible workflow.
2. **Searching the map.** Map modes are not read. To reach a place you can search for its title (V), move from neighbour to neighbour or open it from a sheet, a tip or your realm.
3. **Large windows without reading**: the ledger (Shift+F1), government administration (Alt+F1), encyclopedia (F10), a legend's chronicle and creation, dynasty tree, College of Cardinals (Alt+G), great holy war, great projects, travel, a struggle's own window, confederations, the Silk Road and rally points.
4. **Interactions with their own window**: granting appointments, making someone a concubine, starting a claimant faction and migrating. The common window does not read scheme details yet.
5. **Some decisions with their own window**: creating a holy order, revoking a holy order's lease, and those that ask you to choose a kingdom, or a county or barony of a title in your realm. The list to choose from is not read and the mod does not warn you.
6. **Treasury**: changing the treasury budget.
7. **Faith and culture**: hybridising or reforming a culture, comparing faiths, saints, and choosing the name, icon or colour of a new faith or culture.
8. **Royal court and artifacts**: the Grandeur, Artifacts and Visuals tabs say "Reading pending". Artifacts cannot be placed in the court, repaired, reforged, renamed or enshrined.
9. **Court**: the spouse's council position, which in 1.21 appears in the list of positions, is not read; that is why positions no longer say "1 of N".
10. **Activities**: choosing multiple destinations and the planner's travel panel. The list of locations has the ones the game marks on the map; the others can only be chosen with the mouse.
11. **Army**: phase changes and the end of a battle are not announced on their own; you have to browse the window.
12. **Others**: the ruler designer, portrait customisation, multiplayer, rule categories and presets, Start and Game Rules from the Character of the Week, and theocratic titles, holy orders and mercenary companies in the title view.
13. **Messages (M)**: writing yourself a custom message (N) has no reading.
14. **Unread tabs and windows** include provincial armies (F3), Puppets (F7) and Trade Experience (F5).

## Known bugs

Bugs recorded in the development log that are still not fixed:

- **Epidemics**: after closing it with Escape, the window opens again by itself about two seconds later.
- **Tips**: when closing with Escape a title view opened from Tips, you sometimes hear "Game window not read yet" with no such window, and the next Escape closes Tips.
- **Quitting the campaign**: with an event open underneath, the confirmation does not respond to the arrow keys.
- **Game texts**: since 0.10.4 the mod no longer leaves a text unread because of a link, a format or an icon it does not know, in events, New Game, the menus, sheets, provinces or the clock: it removes them the way the game does, says the icon by its internal name (for example "Imperial grace"), and notes the new ones in its log. Before, each new type left the text unread and, if it was an event option, Enter did not choose it. "This part of the event could not be read" can still appear if the game itself fails to complete a text.
- **Construction**: "Queued construction" may be announced even though the construction was not queued. The first time construction is opened a reading is sometimes missing, and the first pass over the possible districts may not say "you cannot afford it".
- **Arranging a marriage**: the faith and possible alliance row takes about 3 seconds to be read (the delay comes from the game).
- **Settings**: if you hold Left or Right on a slider it sounds many times, but the value only moves one step every few seconds. Press once per step.
- **Figures**: since 0.27.1, those with one decimal are cut as on the screen. Confirmed in My Realm; not compared yet in the other windows. In Trade and in some whole numbers there may still be a tiny difference.
- **Breakdowns**: expanding one reads its main rows, but not the rows inside each of them. Reading those could close the game, so they were removed in 0.26.1.
- **Game translation**: in the opinion breakdown, the house relation is heard without its level. It is a bug in CK3's Spanish translation, also visible on screen.

## If something goes wrong

The logs are emptied each time you start with `start.bat`, so save them before playing again. They are in the CK3 folder inside Documents (`Documents\Paradox Interactive\Crusader Kings III`):

- `aac-dev-logs\current\reader.jsonl`: what the companion received and what it said.
- `logs\debug.log` and `logs\error.log`: the game's logs.
- `crashes\`: if the game closed suddenly, the crash folder.

Report bugs in the project's GitHub issues: https://github.com/aefren/accessible-ck3-no-ocr/issues (you need a free GitHub account). It helps a lot to say which window you had open, which key you pressed and what you heard, and to attach the logs. Before attaching logs, review the copy and remove personal information. Logs may include paths with your Windows user name, text sent to your screen reader and characters typed when naming a save.
