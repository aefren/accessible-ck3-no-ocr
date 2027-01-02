# Accessible CK3 (No OCR) keyboard guide

Mod version: **0.24.0 experimental**. Game version: **Crusader Kings III 1.21.x**. Reviewed on 31 December 2026.

This guide explains how to play CK3 with the mod, window by window. What already works and what is missing is in [STATUS.md](STATUS.md). Spanish version: `ATAJOS.md`.

Keys marked **(game)** are CK3's own: the mod does not change them, but it reads the window they open or announces what they do. The rest are added by the mod.

The mod's own spoken messages follow the game's language in almost every window. The translation started in 0.9.2 with the campaign summary (Alt+Z), the clock, numbers and the companion's speech; 0.9.3 added the character window (F1), the top panel, events and the menus, 0.9.4 every other window except the county view, and 0.9.5 the county view. Where this guide quotes something you will hear in Spanish, it gives the Spanish words followed by their meaning in English.

## How it works

The mod has its own cursor in the window that has the focus, and your screen reader reads each element. You need neither the mouse nor the Windows focus: keys act on the window the mod has just announced.

Two rules apply almost everywhere:

- **Enter** opens, selects or expands. **It can also act immediately**, for example by choosing an event option, joining or leaving a faction, or assigning a task. Listen to the row before pressing Enter.
- **Ctrl+Enter** usually performs the final action, such as sending an interaction, declaring war, building, saving or loading. Check the instructions for each window.

If you hear “Game window not read yet”, the next Enter may go to the game. Try Escape to go back. Some unsupported windows may open without a warning.

## Common keys in windows

- **Up and Down**: previous and next element.
- **Page Up and Page Down**: previous and next category or section. Its name is said when it changes.
- **Home and End**: first and last element of the category, in every window the mod reads. In most windows of a running game, also with Ctrl. While you type in a text field, they move the cursor of that field.
- **Ctrl+Up and Ctrl+Down**: in lists with three lines per character (courtiers, subjects, marriage candidates and the finder), jump from name to name. From another line, Ctrl+Up first returns to that character's name.
- **Enter**: choose, open or expand. On a person, opens their sheet.
- **Ctrl+Enter**: final action.
- **Shift+V**: reads the game's tooltip for the element: breakdowns, requirements and the reason for an "unavailable".
- **Alt+V**: repeats the current element. Exception: in New Game, in Choose another character and among marriage candidates, Alt+V opens the focused character's sheet.
- **Shift+Enter**: opens the interaction menu of the focused person.
- **Ctrl+1, Ctrl+2, Ctrl+3 (game)**: switch tabs in the open window; the mod announces the tab.
- **Escape (game)**: closes the window and goes back to the previous one or to the campaign.
- **X**: in character lists with filters (marriage, courtiers, heir choice, elections), resets the filters.

## Main menu

- **Up and Down**: browse the section. **Home and End**: its first and last element.
- **Page Up and Page Down**: switch section: Menu, Character of the Week, Social media, DLC and Version.
- **Enter**: activates Continue, New Game, Load and Settings. The other options are only read.
- **Shift+V**: the element's tooltip. On Continue it says the saved game and its warnings (Ironman, missing DLC, achievements).

Since CK3 1.21 the 1, 2, 3, 4 and 0 keys do nothing in the main menu: use the arrows and Enter.

**Load**: Up and Down browse the saves and buttons, Enter chooses a save, Home and End go to the first save and the last button, Shift+V reads its data and warnings, Ctrl+Enter loads it and Escape goes back to the menu.

**Settings**: the same keys as from the pause menu (see "Settings" below).

## New Game

### Starting the tutorial

1. Open **New Game** from the main menu. If you hear the scenario summary and date, press **Up** once. When you hear “Start Tutorial”, press **Enter** to open the welcome dialog. From another section, press Left until you reach “Start Tutorial”.
2. In the welcome dialog, use Up and Down to choose Ireland or China. China requires All Under Heaven. Press Enter on Close to continue without the tutorial.
3. Press **Ctrl+Enter** on a character to begin. Enter alone leaves the dialog open. Wait for the game to load after you hear “Starting the tutorial. It can take a few seconds.”
4. In Ireland, use **Ctrl+Shift+T** to read the first lesson. Move down past the descriptions of the two options. Press Enter on the first button for the full tutorial or the second for the quick tutorial.

If you opened the welcome dialog with Enter, closing it returns you to “Start Tutorial”. Press Enter to open it again or Down to return to the summary. You can replay the tutorial without resetting advice or changing settings.

[Reading lessons and continuing without the mouse](#tutorial-lessons-and-messages)

### Selection screen

- **Left and Right**: move between Start Tutorial, the summary, dates, scenarios, characters, Options and Back.
- **Up and Down**: browse the elements of each section. **Home and End**: the first and the last.
- **Enter**: chooses the date, scenario or character. On Back, returns to the main menu.
- **Shift+V** selects the focused featured character and reads their tooltip without opening the sheet. If you inspect several characters, select the one you want again before starting.
- **Alt+V**: selects the focused character and opens their full sheet. Inside, Up and Down browse the data, Home and End go to the ends of the category, Page Up and Page Down switch category (including "related characters") and Escape goes back.
- **Ctrl+Enter**: starts the campaign with the chosen character. Enter never starts the campaign, so it cannot happen by accident.

**Options** (section of the selection screen):

- **Enter on Rules**: opens the rules. Up and Down browse them, Left and Right change the rule, Home and End go to the start and the end, Page Up and Page Down jump 20 at a time. After the last rule come Apply and Close (Enter).
- **Enter on Ironman**: turns it on or off.
- **Enter on DLC**: opens the list. Up and Down browse it, Home and End, Page Up and Page Down 20 at a time; Enter or Escape on Close closes it.

**Choose another character** (Right from Characters to the button, then Enter):

- **G** opens the region list or returns to its root. Home and End jump to the first and last entries. Page Up and Page Down move up to 20 rows.
- **Up and Down**: browse. **Enter**: goes into a region, kingdom, duchy or county. **Backspace**: back to the previous level.
- **Alt+V**: **selects the ruler of the focused title** (the character who holds it) and opens their sheet. This is how you choose who to play: Enter only goes into the title and does not select anyone. Escape closes the sheet and the ruler stays selected.
- **Shift+V** also selects the holder and reads their tooltip without opening the sheet.
- **X and Z**: raise and lower the difficulty.
- **Alt+R**: opens the Rules.
- **Ctrl+Enter** starts with the current selection, including from the sheet, if CK3 allows it. The mod warns you if nobody is selected.
- **Escape** closes the sheet. In the list it goes up one level and at the root it closes the list. From the lobby it returns to the main menu.

To check who you will play as, press Alt+V on their title and listen to the name before pressing Ctrl+Enter.

## In the campaign: general keys

They work in the campaign when no mod window has the focus; the map keys, except Home, also work with a county view open. When you return to the campaign you hear "Campaign".

**Time**

- **Shift+Z**: says the date, the speed and whether the game is paused.
- **Space (game)**: pauses or resumes; the mod says the result.
- **Z and X (game)**: lower and raise the speed; the mod says the new speed.

**Resources**

- **Alt+Z**: says your gold and its balance and opens the summary: prestige, piety, renown, soldiers, domain limit, date, speed and other resources depending on your government. Up and Down browse it, Home and End go to the first and last entry, Shift+V gives the breakdown (for gold, each month's income and expenses) and Alt+Z or Escape close it.

**Map**

- **Alt+X** reads the focused county, its culture, faith and ruler. You start at the capital. Escape closes the view but keeps the focus. With the view closed, press X twice while holding Alt to open it.
- **Ctrl+Shift+1 through Ctrl+Shift+0** read up to ten neighbouring positions clockwise from north. Repeat the number while holding Ctrl+Shift to open a county and centre the camera. You can cross straits. Sea zones are announced only and some slots may be empty.
- **Home** returns the camera and focus to the capital. With a county view open, Home goes to its first element: press Escape first to close it. Check the target with Alt+X before assigning a council task.

**Panels and lists**

- **Tab (game)**: Tips and Alerts.
- **M (game)** opens Messages: **Ctrl+1**, its settings; **Ctrl+2**, the log. [See the keys](#tutorial-lessons-and-messages).
- **Ctrl+Shift+Q**: the outliner (it shows it if it was hidden).
- **Ctrl+Shift+W**: list of your wars.
- **Alt+W (game)**: war overview.
- **Ctrl+Shift+T**: reads the open tutorial lesson.
- **Escape (game)**: pause menu.
- **Alt+F4**: opens the quit confirmation, which is read.

## Keys that open windows

All are the game's except Shift+F9. The mod reads the window when it opens.

- **F1**: your character's sheet.
- **F2**: My Realm.
- **F3**: military.
- **F4**: council.
- **F5**: trade. The game only opens it for a ruler with land or with a merchant government; otherwise F5 does nothing.
- **F6**: court.
- **F7**: intrigue.
- **F8**: factions.
- **F9**: decisions.
- **Shift+F9 (mod)**: activities. Pressing it again closes the window.
- **Alt+A**: your ongoing activity, if there is one.
- **Shift+F2**: royal court.
- **Ctrl+Alt+R**: personal beliefs.
- **P**: epidemics.
- **0**: situations.
- **L**: legends.
- **Comma**: construction queue (the Constructions button of the top panel). The game hides it while a window on the right (F2 to F8) is open; the mod reads it when it is shown.
- **Alt+R**: faith. **Alt+T**: culture. **Alt+S**: your capital's view. **Alt+D**: domicile. These four windows have been tested by opening them from inside the mod (faith and culture from F1, the county view from My Realm or the neighbours, the domicile from House). With the game key, Alt+S is tested; the other three should be read the same way, but this is **unconfirmed**. The domicile also changed in 1.21 and has not been reviewed. Note: inside the F1 sheet, Alt+D does something else (see F1).

Game keys whose windows **are not read yet**: F10 (encyclopedia), Shift+F1 (ledger), Alt+F1 (administration) and Alt+G (College of Cardinals).

## Events

When an event appears it takes the focus and says its title. While it is open, the campaign keys are blocked so they do not act behind it.

- **Up and Down**: browse the title, description, characters involved, options and their consequences.
- **Home and End**: title and last element.
- **Enter on an option** (also the numeric keypad Enter): chooses it. On the text it does nothing.
- **Enter on a character involved**: opens their sheet; Escape goes back to the event at the same place.
- **Alt+E (game)**: expands or collapses the consequences of all options. **Escape**, with them expanded, collapses them.
- **Alt+V**: repeats.
- **Naming a child**: Enter on the name starts editing it (each letter is announced), Enter again applies it and Escape cancels. The game's name suggestions are read too.

## Proposals and confirmations

**Proposals another character sends you** (alliance, marriage, call to war…):

- **Ctrl+Enter on Accept, Decline, OK or Block**: answers.
- **Ctrl+1, Ctrl+2, Ctrl+3 (game)**: change the effects shown.
- **Shift+V on the letter**: the sender's relation with you.
- **Marriage proposal**: Down goes through everything the window shows, one row per item. **Shift+V** on a person gives the breakdown of their opinion and their icons; on the prestige, its breakdown.
- **Escape does not close an unanswered proposal**, because closing it would decline it. Those that only ask for "OK" do close with Escape.

**Game confirmations** ("Are you sure…?"): **Ctrl+Enter** accepts and **Escape** cancels.

## Tips and Alerts (Tab)

- **Up and Down**: browse the tips.
- **Page Up and Page Down**: move between Tips, Alerts and Diplomacy (offers, commitments and battle results).
- **Enter**: carries out the tip or alert, or expands a group. On an offer or a battle, opens it.
- **Delete**: dismisses the tip. **Shift+Delete**: restores dismissed ones. **In Diplomacy, Delete does nothing**, because in the game that declines the offer.
- **Alt+R (game)**: marks everything as read.
- **Shift+V**: tooltip, with the keys instead of the click.

## Character Finder (C)

- **Up and Down**: how many characters there are, text search, matches and the first 100 characters. The count also tells the Relation filter and whether any filters are changed.
- **Each character takes three lines**: name, age, relation, health, opinion and status; skills; house, traits, claims, faith and culture. **Shift+V** gives the detail of each one.
- **Ctrl+Down and Ctrl+Up**: from name to name. From the count or a match, Ctrl+Down goes to the first character.
- **Home and End**: the count and the last character read.
- **Enter on "Text search"**: start typing. **Enter or Escape** finish. Then go down and press Enter on a match to search for it; Enter again removes it. Chosen searches add up; each time you hear how many characters are left. If there is text left, "Text search" says it when focused; starting a new search clears it.
- **Enter** opens a character's sheet. **Shift+Enter**: interactions.
- **Page Down**: sort and filter. **X** resets the filters.
- **Escape or C**: closes the finder.

## Find Title (V)

- **Enter on "Search by name"**: start typing. **Enter or Escape** finish, and you hear how many titles there are. The previous text is kept: to search for another one, hold Backspace and type.
- **Up and Down**: the first 50 titles, each with its holder. **Shift+V**: tooltip.
- **Home and End**: the search and the last title read.
- **Enter** opens the title; Escape goes back to the list.
- **Ctrl+Enter**: moves the camera to the title's county, or to its de jure capital for a duchy or higher, and closes the finder. Alt+X starts from there.
- **Escape or V**: closes the finder. If a character sheet or a title is open, close it before pressing V.

## Outliner (Ctrl+Shift+Q)

- **Up and Down**: pinned characters, armies, holdings, domicile and pinned titles.
- Each pinned character starts with "At war" if they are; then come name, military strength, opinion and age.
- **Ctrl+Enter** unpins the focused character, even if they have died. In the interaction menu, press Enter on the pin or unpin action.
- **Enter**: expands or collapses a group, or opens the row like a click (a character's sheet, an army's window, a holding's view).
- **Shift+Enter**: interactions with the character.
- **Escape**: back to the campaign.

## Interaction menu (Shift+Enter)

- **Up and Down**: categories and interactions, with their difficulty or "will not accept".
- **Enter**: opens the interaction or says why it cannot be done. On "N more…" expands the rest.
- **Shift+V**: requirements and acceptance.

**An interaction's window** (ask for an alliance, invite, accuse…):

- **Enter**: chooses the required character or toggles an option.
- **Ctrl+1, Ctrl+2, Ctrl+3 (game)**: effects if they accept or if they decline.
- **Shift+V on the answer**: why they will accept or not.
- **Trade monopoly** (since CK3 1.21.2, for example breaking a monopoly): you hear the chosen monopoly, or that none is chosen, then the monopolies you can choose, each with what it covers, its market and its owner. Enter chooses one.
- **Another title, artifact, district or men-at-arms unit**: you hear the chosen one, or that one is still needed, and then the list. Enter chooses.
- **Ctrl+Enter**: sends.

**Revoking a title, granting titles, blackmailing or exposing a secret, and council and court positions** have their own window, with the same keys:

- **Enter** on a title adds or removes it: you can choose several. On a secret or a position, it chooses it. In "Grant Titles" it also toggles the recent titles filter and chooses the government.
- After the list you hear your new domain size and, where the game shows them, the effects.
- **Ctrl+Enter**: sends. If something is missing, it says what.

## Succession (when your ruler dies)

The window appears by itself. To keep playing you must choose a way out.

- **Up and Down**: what happened, the character and the years played, the heir and the buttons.
- **Ctrl+Enter**: continue as the heir, from any row.
- **Enter**: activates the focused button: choose another destiny or, without an heir, choose another character, observe or exit to the menu.
- **Page Up and Page Down**: Succession, Titles and Lineage.
- **Shift+V** on a character of the lineage: dates, fame, devotion, wars and activities.

**Choose another destiny**: Enter on a candidate chooses them and Enter again removes the choice. **Ctrl+Enter** continues with the chosen one. Shift+V explains the type of destiny. For random destinies, the game does not say which character you will get. "Back" (Enter) returns to the previous window.

## Character sheet (F1)

- **Up and Down**, **Page Up and Page Down**, **Home and End**: data and categories.
- **Ctrl+1 to Ctrl+4 (game)**: the sheet's tabs.
- **Enter on a person**: opens their sheet. **Backspace (game)**: back to the previous sheet.
- **Enter on House or Dynasty**: house and dynasty. **On Faith or Culture**: their views. **On Memories**: the memories. **On the lifestyle**: its window. **On an empty slot** ("Find spouse"…): the interaction.
- **Location**: **Enter** centres the camera and opens that place's view; **Ctrl+Enter** centres the camera, closes the sheet and says "Camera on".
- **A war (Diplomacy category)**: **Enter** opens the other side's sheet; **Ctrl+Enter** opens the war overview.
- **Ctrl+Shift+G**: realm neighbours.
- **Ctrl+Shift+L**: lifestyle (or education focus, for a child).
- **Alt+D**: opens and closes the detailed Diplomacy view.
- **Shift+Enter**: interactions with the sheet's character or with the focused person.
- **Escape**: closes the sheet.

**Courtiers** (Ctrl+3 in the sheet): each courtier takes three lines (identity, skills, house and traits). Page Down from the list leads to "Sort and filter"; X resets the filters.

**Realm neighbours** (Ctrl+Shift+G): Up and Down browse; Right expands a ruler's vassals and Left collapses them; Page Up and Page Down move between neighbours by land and by sea; Enter opens the sheet.

**Lifestyle** (Ctrl+Shift+L): Enter opens a lifestyle; Shift+V says the experience and requirements; Ctrl+Enter chooses a focus, unlocks a perk or resets the perks. For a child's education, Enter selects a focus and Ctrl+Enter chooses it. Ctrl+L remains the game's legends map mode.

**Inventory and artifacts** (Enter on its line, in Identity): Page Up and Page Down go through slots, artifacts, court artifacts, claims, and order and commissions.

- **Slots**: Enter shows the artifacts that fit and moves to the list. Ctrl+Enter unequips the current one.
- **Artifacts**: Enter opens the details. **Ctrl+Enter equips or unequips it**. Home and End, to the filter and the last one. Enter on the filter shows all of them again.
- **Artifact details**: Enter on the holder opens their sheet. In Actions, Enter opens the window to destroy it or, if you have a claim on it, to steal it, declare war or challenge its owner.
- **Escape**: goes back from the details to the inventory, and from the inventory to the character sheet.

**Lineage** (Enter on its line, in Identity): the characters you have played. Shift+V, their fame, devotion, wars and activities.

**Memories**: each memory with its date (Shift+V, its type). Enter on the actions reverses the order, copies all memories to the clipboard or pins the window.

## My Realm (F2)

- **Ctrl+1 to Ctrl+4 (game)**: tabs. Ctrl+1 summary, domain and income; Ctrl+2 subjects; Ctrl+3 laws; Ctrl+4 succession.
- **Enter on the title, a duchy or a county**: opens its view. **On a market**: collapses or expands it. **On an income**: expands its breakdown. **On your liege**: their sheet. **On the diarchy**: its window.
- **Shift+V**: the game's tooltip; on a county, the detail of its prosperity, control and popular opinion.

**Laws** (Ctrl+3): Enter expands a group's levels; **Ctrl+Enter enacts** the focused law, with the game's confirmation. On a succession, gender, border wars or provincial law, Enter opens the "Change law" window.

**"Change law" window**: Page Up and Page Down move between the laws, the chosen law and the powerful vassals. Enter chooses a law; Shift+V reads its effects and why it is not available; **Ctrl+Enter changes the law** to the chosen one, with the game's confirmation. Enter on a vassal opens their sheet. Escape goes back to Laws. In a republic, Ctrl+Enter proposes the law and Enter votes.

**Subjects** (Ctrl+2): three lines per subject. Enter opens their sheet, Shift+Enter their interactions and **Ctrl+Enter** performs the line's action: give a directive (line 1), release the tributary (line 2) or modify the contract (line 3).

**Succession** (Ctrl+4): Enter on a title opens its view. On "Designate Heir" it opens the choice: Enter chooses and **Ctrl+Enter designates** the chosen one.

**Tax Jurisdictions** (clan governments; Enter on their row in the Summary, Ctrl+1): Page Down moves from the summary to the list. Inside each jurisdiction, Enter opens the window to appoint a Tax Collector, the decree or the taxpayers, and **Ctrl+Enter dismisses** the Tax Collector, with the game's confirmation. When appointing and in the decree, Enter chooses and **Ctrl+Enter applies**. In the taxpayers, Enter marks or unmarks and **Ctrl+Enter removes** the marked ones; Page Down goes to those you can assign, where **Ctrl+Enter assigns**. Ctrl+1 and Ctrl+2 (game) switch between the two lists. Escape goes back.

**Diarchy**: Enter chooses a mandate or expands a breakdown; Ctrl+Enter appoints the candidate as regent.

## County view

It opens with Enter on a holding in My Realm, from a tip, with a neighbour (Ctrl+Shift+number twice), with Alt+X twice or with Alt+S (game).

- **Page Up and Page Down**: Summary, Statistics, Baronies, Selected holding and Districts.
- **Summary**: after the holder come the county's culture, rite and modifiers. **Shift+V** on a modifier reads its effects and how long it has left.
- **Popular opinion and control** (Statistics): you hear the current value; popular opinion also says which value it is trending towards. **Enter** expands the baseline and the monthly change, each with its causes. **Shift+V** reads the effects of the current level.
- **Left and Right**: previous and next barony.
- **Enter on "De jure…"**: opens the title's view.
- **Enter on the Summary buttons**: go to the county capital, go back, next holding, customise title.
- **Customise title**: Enter on Name or Adjective starts typing; Enter or Escape finish. **Ctrl+Enter** finishes and the game asks for confirmation. The coat of arms and the map colour cannot be changed.
- **Statistics**: after prosperity, the county's production (Enter on a good expands where it comes from) and its possible production, and the unmet needs of your holdings in the county's market; the hidden ones come after "And N more".
- **Selected holding**: Enter on the name opens the title linked to the coat of arms. In the capitals tested, this was the county title. After the terrain you hear the road, if present, with its level and whether it is improving or deteriorating; Shift+V reads its effects, its rules and when it will change. Before the tax come the settlement size with its monthly trend (Enter expands the breakdown; Shift+V reads the level's effects, the progress towards the next level and the size baseline) and the holding's market with its priority: **Enter opens the market window**, and Shift+V explains the priority.
- **Empty barony**. Enter opens the holding types. Shift+V reads details and Ctrl+Enter starts construction if available.
- **Districts**: Enter opens a district or chooses a new one in an empty slot; Ctrl+Enter cancels a construction. After the name you hear its additional buildings, not counting the main one, and its free slots; if there are none, nothing is said.
- **Inside construction**: Page Up and Page Down move between the district, the chosen building and the lists of what can be built; Enter chooses; **Ctrl+Enter builds, upgrades or queues the construction**; Enter on "Close construction" goes back to the view. Since CK3 1.21.2 the district says its type after its name, slots and buildings say "can be built once affordable" or "can be upgraded once affordable", and when something other than money prevents building you hear "There are obstacles: Shift+V": Shift+V reads them.

## Construction queue (comma)

It opens with comma (game). The game hides it while a window on the right is open (F2 to F8). It can be open together with the county view: if you open it on top of the view, the queue takes the focus, and when it closes the view takes it back.

- **Page Up and Page Down**: Active, Queue and Reserve, as in the window. The first line, which you hear when it opens, says how many constructions are active and queued.
- **Up and Down**: the constructions: what is being built and where; under construction, the progress and the time left; queued, its position in its holding's queue. **Shift+V** on a queued construction: what it is waiting for.
- **Enter**: the game's click on the construction ("Click to select"); then the mod closes the queue, so that the window the click opens is read. **Ctrl+Enter**: cancels it or removes it from the queue; if the game does not allow it, you hear why.
- **Reserve**: one line per category with the amount reserved. Enter moves to the next of the window's buttons: None, 100, 250, 500 and back to None. Anything reserved is not spent on starting queued constructions.
- Reordering the queue is only possible by dragging with the mouse: the mod does not offer it.
- **Escape** (game): closes it.

## Title view

- **Page Up and Page Down**: Summary, Vassals, Succession and Actions.
- **Enter on a person**: their sheet. **On a title**: opens it.
- **Enter on "N claimants"**: the list of claimants (Shift+V compares their strength; Escape goes back to the title).
- **Enter on "Title history"**: the changes of holder, one per line; Enter opens each holder's sheet and closes the title's windows.
- **Enter on "Find a vassal"** (also in the county view): the list of candidates; Enter opens the grant of the title. For baronies and counties, **Ctrl+Enter** on "Create a noble…" creates one and gives them the title at once, without confirmation.
- **Enter on "Change the succession laws of the title"**: Enter chooses a law and **Ctrl+Enter adds it**.
- **Ctrl+Enter on an action**: create, usurp, destroy, make primary…, with the game's confirmation.

## Military (F3)

- **Enter** toggles monthly reinforcement. On Create Regiment it opens the list of types. Enter selects a type and Ctrl+Enter creates the regiment.
- **Enter on a regiment** opens its window. On the stationing row, Enter lets you pick a destination and Ctrl+Enter removes the stationing. On the corresponding rows, Ctrl+Enter increases size, reduces size or destroys the regiment.
- **Knights and Accolades**. Three categories, with Plus and Minus: Accolades, Knights and Permissions.
  - **Accolades**. Enter on an unassigned slot opens Create Accolade. Enter on a granted accolade opens its window.
  - **Knights**. Enter opens the character sheet. Ctrl+Enter cycles through Allow, Force and Forbid. Acclaimed knights skip Forbid. On a guest it opens the recruitment interaction. "Serving now" means the character currently fights as a knight.
  - **Permissions**. Enter on "Permissions", or the F key, opens and closes its filters. On minimum prowess, Enter adds and Ctrl+Enter subtracts. On check boxes, Enter ticks or unticks. House and Vassals are read-only.
- **Create Accolade**. Enter chooses a knight; then the initial attribute and the name. **Ctrl+Enter on "Create Accolade" grants it**. B goes back to the list of knights. Right goes through the possible attributes of a candidate.
- **A granted accolade**. Ctrl+Enter upgrades an attribute or retires the accolade. Enter on its name lets you change it; Enter finishes and Escape cancels.
- **Ctrl+Enter** on the corresponding row raises only men-at-arms or disbands all armies. The provincial armies tab is unread.
- **Ctrl+Enter on "Raise armies"**: raises them.
- **Enter on "Automated armies"**: turns them on or off. **Enter on "Settings"**: opens the settings; Ctrl+Enter changes each option and "Apply" saves them.
- **Enter on a mercenary company**: its detail; Ctrl+Enter hires, raises or extends.

**Stationing** (in the view of a men-at-arms regiment):

- **Ctrl+Shift+S**: enters stationing mode.
- **Up and Down**: baronies of your domain with what the regiment would gain in each. **Home and End**: the first and the last.
- **Enter**: stations it there. The companion makes the map click and says whether it worked.
- **Escape**: cancels.

**Selected army and battle** (from the outliner). In battle, Enter activates Go There or Close. The mod does not support marching orders.

- **B and N (game)**: previous and next army.
- **G, F, Alt+F, Alt+R and H (game)**: merge, split in half, create a new army, split for siege and stop.
- **Enter on "Change commander"**: the list of candidates with each one's advantage. Enter opens their sheet; **Ctrl+Enter appoints them** or, for a guest, recruits them. The last row removes the commander, also with Ctrl+Enter. Page Down, sort and filter.
- **J (disband) does not work** while the mod is reading the army, so you cannot disband it by accident.

**Raid** (Enter on the "Being Raided" alert in Tips, or selecting a raiding army):

- **Up and Down**: time left, progress, raider, defender, soldiers, holding, loot, fort and terrain.
- **Shift+V**: the end date, the progress breakdown, the fort level breakdown or the terrain's effects.
- **Enter**: on the raider or the defender, opens their character window; on the holding, selects it; on the loot, unfolds or folds its breakdown; on "Your raiding armies" (only in your own raid), selects them; also "Go there" and "Close".
- **Escape (game)**: closes the window.

**Siege** (when the game opens its window, for example when selecting a besieging army):

- **Up and Down**: time left, progress, besieger, defender, soldiers, siege weapons, events, supplies, disease, walls, fort, loot and terrain.
- **Ctrl+Enter on Assault**: starts or stops the assault; if it is not possible, you hear why. It costs soldiers every day.
- **F (game)** also starts or stops the assault, and **H (game)** opens the holding; the mod announces both.
- **Escape (game)**: closes the window.

## War

**Declare war** (from the interaction menu):

- **Enter**: chooses the casus belli and the target; on the allies, opens their list.
- **Ctrl+1** shows surrender, **Ctrl+2** white peace and **Ctrl+3** enforce demands. Without white peace, **Ctrl+2** shows enforce demands.
- **Ctrl+Enter**: declares the war.

**War overview** (Alt+W, war list or F1). Enter on Allies expands each side. Shift+V reads details. Open peace terms with the same tabs as in Declare War. Enter selects hostages. Ctrl+Enter on Confirm accepts that selection and on Send submits the terms.

**War list** (Ctrl+Shift+W): Enter opens the chosen war.

**Call to war and intervene in a war**: Enter chooses the war (Shift+V says why it is not available); Ctrl+1 to Ctrl+3 (game), effects; Ctrl+Enter sends.

**War result** (opens by itself when a war ends): Up and Down browse it and **Ctrl+Enter closes it**. Enter does not close it, so you do not lose it before reading it.

**Battle summary** (Enter on a battle in Diplomacy, inside Tab): Enter on a commander opens their sheet; in Details, Ctrl+1 and Ctrl+2 switch tabs; Escape hides it.

## Council, court, intrigue, factions and decisions

**Council (F4)**: Enter on a position expands it (sheet, appoint or replace councillor and their tasks); Enter chooses a task. In the candidate list, Enter opens the sheet and **Ctrl+Enter assigns**. Ctrl+2 shows your liege’s council and Ctrl+3 your top liege’s when available. Eight county tasks use the Alt+X focus, including Fabricate Claim and Integrate Title. Court tasks requiring the map and other unrecognised map tasks remain inaccessible.

**Court (F6)**: Enter on a position expands it (appoint or replace, automation and tasks). When appointing, Enter chooses the candidate and **Ctrl+Enter appoints**. In "Your courtiers", the first rows are Invite Champions and Invite Claimants (Enter opens their detail) and how many guests and courtiers there are. On a guest, **Ctrl+Enter opens the interaction to recruit them** and Shift+V gives the cost; in its window, Ctrl+Enter again sends it. Page Down leads to sort and filter, and X resets the filters.

**Prison (Ctrl+3 in F6)**. Each prisoner takes several lines. The first one gives their name, prison, time imprisoned, opinion and icons; Enter opens their sheet. Ransom, release and execute follow, one line each: **Ctrl+Enter does it** and Shift+V gives the reason when it is not available. On the last line, Enter opens the menu with all prison interactions. Ctrl+Up and Ctrl+Down jump from prisoner to prisoner.

The mass actions come at the end: Ctrl+Enter on their line, or the game's keys from any line. Alt+1 requests ransom, Alt+2 releases prisoners and **Alt+3 executes prisoners**. Shift+V says who they affect.

With more than four prisoners you also get age, skills, house, traits, faith and culture, and Enter on “Included in Mass Actions” leaves that prisoner out or includes them again. Page Down leads to sort and filter, and X resets the filters.

**Trade (F5)**. Ctrl+1 opens Trade Routes and Ctrl+3 Client Merchants. Ctrl+2 is Trade Experience for merchants and is still unread. Page Down moves between routes, commissions and markets as available for your character. Profit mode includes profit routes and, where applicable, incoming commissions.

On Automate Routes, Enter toggles automation and Shift+V explains it. When the game prevents planning, for example when distribution routes are automated, Create Route and the edit and remove actions for distribution routes disappear. Creating a distribution route requires duke rank or higher. If Create is disabled, Enter reads the reason. Remove appears only when valid and asks for confirmation. Shift+V on a suspended route explains why.

Under each market: View the market, your holdings (Enter folds or unfolds them, like the game's arrow) and its unmet needs; Shift+V on a need says how many of your holdings need it and whether a monopoly exploits it. The holdings of unfolded markets are read at the end of Your markets, each with its priority and the names of its needs. In Clients, Enter opens a merchant's sheet and Ctrl+Enter commissions a trade route. Create Route and Edit Route open the route planner, and View the market opens the market window (both described below).

**Commission a trade route** (Ctrl+Enter on a client merchant, or the interaction from their menu): in the window's order you hear the interaction, "Select Trade Market" and each market (Enter chooses it), then the goods of the chosen market, one line per category with what the market lacks and the names of its goods ("Alcohol: missing 25.0. Beer, Wine"). Up and Down move between categories; Right and Left move through the goods of the line, each with its balance ("Horses: -8.5", "Cattle. Fulfilled"), and Left from the first good returns to the category. Enter chooses a good, or says why it cannot be chosen. Goods that are alone in their category come in a "Misc." line. Home and End jump to the start and the end of the window. Then the chosen good, the options (Enter toggles the strong hook), the effects, the answer, the cost and the send: Ctrl+Enter commissions the route, or says why not. Escape closes the window. The same window requests a monopoly or a toll exemption: there, the monopoly choices and the toll level say "not read yet".

**Market window** (View the market in F5, or the game's market links): Page Down moves between the market, its trade goods and the tab of the chosen good. The market: its owner (Enter opens their sheet), capital, average prosperity and toll with its income. If the market is yours, each toll level with what the route owner pays, what you receive and the predicted income (Enter chooses one, like the game's arrows), and Change Toll Policy (Enter opens the game's confirmation); then the trade posts and the distribution and profit routes with their owner. The trade goods come one line per category, as in the commission window ("Cereals: -2.0. Your holdings need it. Grain, Rice"); Right and Left move through the goods with their balance, and Enter chooses one. Ctrl+1, Ctrl+2 and Ctrl+3 (game) switch between Needs, Buyers and Sellers of the chosen good; when the game disables a tab (nothing to buy or no needs for the good) or no good is chosen, the key says why. Each tab starts with the good, its surplus or deficit, and its buy and sell prices on Shift+V. Needs lists your holdings that need it by priority ("Your Holdings, enabled": Enter switches to the whole market); Buyers and Sellers list the merchants and the amount they traded (Enter opens their sheet). Home and End jump to the start and end of the market and of the goods. Escape closes the window.

**Route planner** (Create Route or Edit Route in F5): the mod speaks while it is open. Page Down moves between the route, the markets on the map, the best trades (profit routes only) and the goods. The route: its type (distribution or profit, new or being edited), the market stops with their maximum, each stop (Enter removes it), your capital's market (Enter adds it), the route length with its maximum (and the game's warning if it is too long), the capacity and the expected profit. Adding or removing a market is checked: after a moment you hear "Added: …" or "Not added: …" with the number of stops. Best trades are the ones the game suggests ("Silk. Buy in A, sell in B. Expected profit: 2.5"): Enter adds both markets to the route, with the same check. The game only computes this list for profit routes, the merchants' ones: on a distribution route it is empty and the section does not appear. The list has room for up to 12 map markets. It includes the ones the game marks on the map as markets the route can take plus those already on the route (", your capital", ", on the route"; Shift+V reads the market's summary from the market map mode: surplus goods, owner and capital). Enter on one adds it to the route, with the same check as your capital ("Added: …" or "Not added: …"). On a market already on the route, Enter says so: use its stop to remove it. The goods: the carried goods with their expected profit (Enter removes one), "Add the chosen good" (Enter), the other goods the route can trade with their profit (Enter adds one), the main needs (Enter chooses the good) and all goods, one line per category (Right and Left; Enter chooses). On a distribution route, "Route results" comes after the markets on the map (since CK3 1.21.2): "Showing: Results" or "Needs" (Enter switches), "Your Holdings: checked" or "unchecked" (Enter switches), and for each market of the route what the route changes there (your holdings, counties, characters and other holdings, each with its description) or the needs it covers ("Grain: covers 2.0 of 5.0, met"). With fewer than two markets, or with no changes, you hear the game's message. Ctrl+Enter creates the route or confirms the changes, or says why not; on a route you are editing without changes it closes the planner. Escape discards (game).

**Intrigue (F7)**: schemes, hooks and secrets; Enter on a person opens their sheet. Under each of your schemes come its agent slots: Enter on an empty one opens the candidates, where **Ctrl+Enter invites**; **Ctrl+Enter** on a filled one removes the agent, with the game's confirmation. The Puppets tab is unread.

**Factions (F8)**: Enter expands a faction; Enter on Join or Leave; **Ctrl+Enter** presses demands or creates a faction.

**Decisions (F9)**: Enter collapses a group or opens a decision's detail. In the detail, **Ctrl+Enter takes the decision** from any row. In decisions with options, Enter chooses the option, Ctrl+Enter moves on to "Choose an action" and another Ctrl+Enter takes it; Back (Enter) returns to the options. Decisions that ask you to choose a character, a county, a rite, a tenet or another target work the same way. Enter checks or unchecks "Notify when available".

**Arrange marriage**:

- Each candidate takes three lines. **Enter** chooses them and **Alt+V** opens their sheet from any line (Escape goes back).
- **Page Down** from the candidates: "Sort and filter". Enter expands a filter and chooses an option; Home and End; **X** resets the filters.
- **Ctrl+Enter**: sends the proposal.

**Title elections**. Ctrl+1 opens Candidates and Ctrl+2 Electors. Ctrl+Enter nominates a candidate or, on an elector, opens the force vote interaction if available.

**Vassal contract**: Enter chooses a level or toggles a right; Ctrl+Enter modifies the contract.

## Royal court (Shift+F2)

- **Enter on a tab**: activates it. So do **Ctrl+1 to Ctrl+3 (game)** and **Ctrl+4 (mod, Visuals)**. Only the Throne Room is read; Grandeur, Artifacts and Visuals say "Reading pending".
- **Enter on "Hold court" or "Request audience"**: opens the decision's detail.

## Faith, culture and beliefs

**Faith** (Alt+R or Enter on Faith in F1) and **culture** (Alt+T or Enter on Culture): Page Up and Page Down switch category; Enter on a person opens their sheet; in culture, Enter selects an era and Ctrl+Enter chooses an innovation as fascination (if you are the culture head).

- **Enter on "Modify faith", "Reform faith" or "Create faith"** (the faith's Actions category): opens faith creation.
- **Enter on "Convert to this faith" or "to this rite"** (the same category, in the view of another faith): opens the conversion, with its cost and the vassals who would follow you. **Ctrl+Enter converts at once from any line: the game does not ask for confirmation.**
- **Enter on "Diverge culture"**: opens that window.
- **Enter on "Spiritual fulfilment"**: opens personal beliefs.

**Creating or reforming a faith**: Page Up and Page Down move between Core tenets, Sins and virtues, Doctrines and Summary; Enter on a slot or a doctrine opens its list; in the Summary, **Ctrl+Enter creates, modifies or reforms the faith**.

**Diverge culture**: Enter chooses a pillar or the tradition being replaced; in the Summary, **Ctrl+Enter diverges**.

**Personal beliefs** (Ctrl+Alt+R):

- Page Up and Page Down switch category.
- Enter on "Adopt" or "Change personal dogma" opens the list of dogmas; **Ctrl+Enter** chooses one. Enter on "Deselect", or Escape while changing, cancels.
- **Ctrl+Enter on "Reject personal dogma"**: rejects it.
- **Ctrl+1 and Ctrl+2 (game)**: Dogmas and Doctrines tabs. Enter collapses the groups.

## House, dynasty and domicile

It opens with Enter on House or Dynasty in the F1 sheet.

- Page Up and Page Down switch category; Enter on a person opens their sheet; Enter on "living members" opens their list; Enter on another house of the dynasty switches to it.
- **Legacies**: Enter on an unlockable one unlocks it, after the game's confirmation.
- **House aspiration**: Enter chooses the aspiration and the level; Ctrl+Enter changes or upgrades it.
- **Domicile**: Enter opens the estate. Enter on a building opens its panel; **Ctrl+Enter builds or upgrades**; Escape or Backspace go back one level.

## Activities (Shift+F9)

- **Enter**: collapses a group or opens an activity's detail.
- **Shift+V**: what you are missing to host it and what you gain.
- **Ctrl+Enter on "Plan"**: opens the planner.
- **Invitations**: Ctrl+Enter on "Join" or "Decline invitation".
- **Shift+F9 again**: closes the window.

**Planner**: the first row is always "Stop planning the activity" (Enter leaves). Enter chooses the type, the location (without a mouse) and each option; Shift+V reads its description; **Ctrl+Enter presses Confirm or Start**. The list holds the locations the game marks on the map, up to eight; each says whether it is your capital and whether you are there. Choosing multiple destinations is still unread. Enter on an honored guest opens the list to choose them.

**Guests** (Enter on the planner's guests row): Enter includes or excludes a category or changes an honored guest; **Ctrl+Enter** removes an honored guest; Shift+V on a guest says why they will accept or not; Page Down, sort and filter; Escape goes back to the planner.

**Intent** (Enter on its row, in the planner or in the ongoing activity): Enter chooses one; Shift+V reads what it does. If it needs a target, Enter on "Target" opens the list of characters, Ctrl+2 its filters and Enter chooses one. **Ctrl+Enter confirms**; Escape leaves without changes.

**Ongoing activity** (Alt+A, or Enter on it in Shift+F9): state, time, phases, location and characters. Enter on "Your intent", "Guest list" or "Activity log" opens that window and Escape goes back; on the location, it moves the camera; on a character, it opens their sheet; in a hunt, on the success chance, it unfolds what it depends on. At the end, the conclusion is read with its effects; Escape closes it.

## Epidemics, situations and legends

They are three tabs of the same window: Ctrl+1 Situations, Ctrl+2 Legends and Ctrl+3 Epidemics (the game calls them Plagues). Each one says its name when it opens.

**Epidemics** (P, or Ctrl+3 in Situations): Enter on a section collapses or expands it; Enter on an epidemic opens its detail and moves the camera; Backspace or B go back to Epidemics; Enter on a barony or on the place of the outbreak opens its view; Shift+V reads the infection levels. The personal physician is at the end: Enter opens their card, or the appointment if the position is vacant; Enter on a task turns it on or off.

**Situations** (0): Alt+1 your situations and Alt+2 the others. Enter on a situation opens its window, with its phase, regions and participants; Ctrl+Enter shows or hides its shortcut in the interface. Catalysts, future phases and situation-specific details are still unread.

**Legends** (L): first, the legend you promote or have selected. Right moves to the visible tab: Alt+1 realm legends (seeds, forming, completed and the court chronicler), Alt+2 distant legends and Alt+3 the library. Enter on a section collapses it; on a legend it selects it and opens its chronicle; Ctrl+Enter selects it and moves the camera to its area. Enter on a seed starts the legend or says what is missing. The chronicle and the creation window are not read yet.

## Tutorial lessons and messages

- When you hear a lesson announcement, press **Ctrl+Shift+T** to read it. Use Up and Down to browse the text and buttons. Enter presses the focused button. Press **Ctrl+Enter** on Skip lesson to skip it.
- You still hear the game’s original instructions, including references to clicking or hovering. The **With the mod** row explains the keyboard controls or tells you which actions still require a mouse. When Next is disabled, Enter repeats the instructions and any keyboard hint.
- When the lesson asks you to open a tooltip inside another tooltip, press **Enter on Continue without the mouse** to reach the same step.
- Escape returns focus to the campaign and leaves the lesson open. Once your portrait appears, F1 opens your character sheet even if the main tabs are hidden. **Ctrl+Shift+T** returns to the lesson.
- **M (game)** opens Messages on its settings. Press **Ctrl+2** for the last 75 notices and **Ctrl+1** to go back. Shift+V reads each tooltip.
- **Message Log**: **Right** and **Left** go through the links of the message (characters, titles, holdings, markets, faiths, rites…) and its portraits. **Enter** opens the link; a doctrine or a tenet opens your Personal Beliefs in its tab; Escape closes what you opened and returns to it. Left on the first one returns to the message.
- **Message Settings**: each message says its name, its appearance (Feed, Toast, Popup or Never) and whether it pauses the game.
  - **Enter** on a message toggles the pause; on a group, it collapses or expands it.
  - **Ctrl+Up** and **Ctrl+Down** move from group to group.
  - **Enter** on the search, the first row, lets you type; Enter or Escape finish.
  - **Ctrl+Enter** applies the changes and closes, from any row. With **Escape** the game asks before discarding them.
  - **Left** and **Right** on a message change its appearance. The new value is announced a second or two later.

## Pause menu (Escape)

- **Up and Down**: browse the menu; blocked items say "not available" and Shift+V says why.
- **Enter**: opens Save, Load, Switch Character, Quit or Settings.
- **1, 2, 3 and 0 (game)**: Save, Load, Switch Character and Settings; the mod says what they do.
- **Escape**: back to the campaign.

**Save**: Enter on the name starts typing it (each letter is announced; Enter or Escape finish). Shift+V on an existing save gives its data. **Ctrl+Enter saves.**

**Load**: Enter chooses a save or toggles "Show invalid saves"; **Home and End** go to the first save and the last button; Shift+V reads the save's data and warnings; **Ctrl+Enter loads**.

**Switch Character** (Enter or 3). This is the "Choose another character" lobby, with the campaign already started:

- **Up and Down**: date, tabs and the selected character's sheet. **Page Up and Page Down**: sheet, landless rulers (with their tab), rules and other buttons.
- **Enter**: switches tab, chooses a landless ruler, opens the Rules, picks a random character or observes.
- **G, Alt+V, Shift+V and Alt+R**: as in "Choose another character". X and Z do not change the difficulty, and the Rules are read-only: Close comes after the last one, and Escape closes them from any rule.
- **Ctrl+Enter**: continues the campaign as the selected character.
- **Escape**: closes the view and returns to the campaign with your previous character.

**Quit** (also with Alt+F4): Enter checks or unchecks saving before quitting; **Ctrl+Enter** on "Exit to main menu" or "Exit to desktop"; Enter or Escape cancel.

**Settings**:

- **Up and Down**: browse the settings. **Page Up and Page Down**: jump between categories. **Home and End**: first and last setting.
- **Left and Right**: change an option list or move a slider one step (press once per step).
- **Ctrl+Space**: checks a box or presses "Reset reactive advice".
- **1, 2 and 3 (game)**: Game, Graphics and Audio pages.
- **Alt+V** repeats and **Shift+V** reads the setting's help.
- **Ctrl+Enter or Escape**: save and close; you hear "Settings saved".

## Keys the mod protects or gives way to

To avoid accidental actions, the mod changes some game keys:

- **Escape** does not close an unanswered proposal (it would decline it).
- **Delete** does nothing in the Diplomacy category of Tips (it would decline the offer).
- **J** does not disband an army while the mod is reading it.
- **G** and **H** do nothing in "Find a vassal" (they would create a noble and give them the title at once).
- **Enter** does not start a new campaign; you start it with Ctrl+Enter. **Alt+C** does not either.
- In the main menu, **Enter** acts on the option the mod has announced, not always on Continue as in the game.
- **Ctrl+Shift+S** and **Ctrl+Shift+T**, which in 1.21 are game map modes, give way to stationing and to the tutorial lesson when those are open.
- During an event, the campaign keys are blocked. **Print Screen** still works.
