"""Indicaciones «Con el mod» en las lecciones del tutorial (docs/prism-y-tutorial.md).

Pedido de un jugador con el juego en polaco (17 de diciembre de 2026): las lecciones dicen «haz clic en tu personaje»,
«pasa el cursor por la palabra» o «arrastra»; con el mod esas instrucciones deben decir las teclas del mod. El texto del
juego no se toca (fidelidad al juego): la hoja de la lección (Ctrl+Mayús+T, lesson_sheet.py) añade una fila con la
indicación del paso y Siguiente deshabilitado la dice tras la instrucción pendiente.

Cada paso se identifica con `Tutorial.GetStepKey` (la clave que la ventana nativa enseña en modo depuración, el nombre
del bloque del paso en common/tutorial_lessons). `localization/<idioma>/aac_tutorial_l_<idioma>.yml` lleva
`AAC_TH_<paso>` para **todos** los pasos del juego: la indicación o un texto vacío. Un paso que el generador no conozca
(un parche posterior) no tiene clave: Localize devuelve la propia clave y la fila se oculta (`HAS_HINT`).

Idiomas: inglés, español y polaco (el del jugador que lo pidió, decisión suya: «po polsku»); los demás usan el inglés.
Las indicaciones citan los textos tal como se oyen: los del juego en su idioma («Dalej», «Siguiente») y los del mod en
el suyo; con el juego en polaco el resto del mod habla inglés, así que la versión polaca cita sus filas en inglés
(«Find spouse»).

Además:
- los tres pasos de tooltips anidados (`NESTED_TOOLTIPS`) solo avanzan pasando el cursor sobre una palabra y luego sobre
  otra dentro de su tooltip. Las copias adaptadas de sus dos archivos de lecciones añaden una transición propia,
  «Continuar sin ratón» (`CONTINUE`), al mismo paso al que lleva la nativa; la ventana nativa no la dibuja (solo conoce
  sus botones) y la hoja la ofrece con Intro. Los archivos están en el contrato de versión (build_mod.HASHES).
- `UI` son los textos nuevos de la bienvenida del tutorial (Jugar el tutorial, tools/tutorial.py), con los mismos idiomas.
"""
from __future__ import annotations

import re
from pathlib import Path

from gui_source import apply_edits, parse

PREFIX = 'AAC_TH_'
LANGUAGES = ('english', 'french', 'german', 'japanese', 'korean', 'polish', 'russian', 'simp_chinese', 'spanish')
OWN = ('english', 'spanish', 'polish')
LEAD = {'english': 'With the mod: ', 'spanish': 'Con el mod: ', 'polish': 'Z modem: '}
LESSONS = 'game/common/tutorial_lessons'
FORBIDDEN = re.compile(r'[\[\]$#@£§"\\|\r\n]')

# Clave de la indicación del paso visible y si existe (en el contexto Tutorial de la ventana de la lección).
KEY = f"Concatenate('{PREFIX}', Tutorial.GetStepKey)"
HINT = f'Localize({KEY})'
HAS_HINT = f'And(Not(StringIsEmpty({HINT})), Not(EqualTo_string({HINT}, {KEY})))'

# Botón propio de los pasos de tooltips anidados: id de transición, clave de su texto y archivo de cada paso.
CONTINUE = 'aac_continue'
CONTINUE_TEXT = 'aac_tutorial_continue_without_mouse'
NESTED_TOOLTIPS = {
    'lesson_basics_quick_nested_tooltips': '00_tutorial_lessons_basics.txt',
    'lesson_basics_tooltips_in_tooltips': '00_tutorial_lessons_basics.txt',
    'lesson_china_nested_tooltips': '00_tutorial_lessons_china.txt',
}
LESSON_OUTPUTS = tuple(sorted({f'common/tutorial_lessons/{name}' for name in NESTED_TOOLTIPS.values()}))

# Textos por indicación: (inglés, español, polaco), sin el «Con el mod:» inicial.
HINTS: dict[str, tuple[str, str, str]] = {
    'welcome': (
        'Down arrow reads the lesson and its buttons, and Enter presses the focused button. The first of the two buttons '
        'starts the full tutorial and the second the quick one; the line above them gives how long each one takes, in '
        'the same order. Escape gives the focus back to the campaign without closing the lesson; Control Shift T opens '
        'it again.',
        'Flecha abajo lee la lección y sus botones, e Intro pulsa el botón enfocado. El primero de los dos botones '
        'empieza el tutorial completo y el segundo el rápido; la línea anterior dice cuánto dura cada uno, en el mismo '
        'orden. Escape devuelve el foco a la campaña sin cerrar la lección; Control Mayús T la abre de nuevo.',
        'Strzałka w dół czyta lekcję i jej przyciski, a Enter naciska przycisk, na którym jesteś. Pierwszy z dwóch '
        'przycisków rozpoczyna pełny samouczek, a drugi szybki; wiersz nad nimi podaje, ile trwa każdy z nich, w tej '
        'samej kolejności. Escape oddaje fokus kampanii bez zamykania lekcji; Control Shift T otwiera ją ponownie.'),
    'start': (
        'Down arrow reads the lesson and its buttons, and Enter on Next goes on. Escape gives the focus back to the '
        'campaign without closing the lesson; Control Shift T opens it again.',
        'Flecha abajo lee la lección y sus botones, e Intro en Siguiente continúa. Escape devuelve el foco a la campaña '
        'sin cerrar la lección; Control Mayús T la abre de nuevo.',
        'Strzałka w dół czyta lekcję i jej przyciski, a Enter na Dalej przechodzi dalej. Escape oddaje fokus kampanii '
        'bez zamykania lekcji; Control Shift T otwiera ją ponownie.'),
    'camera': (
        'The mod has no free cursor on the map: W, A, S and D move the picture, but nothing is read. Alt X says the '
        'current county, Control Shift 1 to 0 say its neighbours, and Home goes back to your capital. Then press Enter '
        'on Next.',
        'El mod no tiene un cursor libre por el mapa: W, A, S y D mueven la imagen, pero no se lee nada. Alt X dice el '
        'condado actual, Control Mayús 1 a 0 sus vecinos e Inicio vuelve a tu capital. Después, Intro en Siguiente.',
        'Mod nie ma swobodnego kursora na mapie: W, A, S i D przesuwają obraz, ale nic nie jest czytane. Alt X mówi '
        'bieżące hrabstwo, Control Shift od 1 do 0 jego sąsiadów, a Home wraca do twojej stolicy. Potem naciśnij Enter '
        'na Dalej.'),
    'zoom': (
        'Zooming only changes the picture and is not needed with the mod: what the map shows is read with Alt X and '
        'the neighbour keys. Press Enter on Next.',
        'El zoom solo cambia la imagen y no hace falta con el mod: lo que muestra el mapa se lee con Alt X y las teclas '
        'de los vecinos. Intro en Siguiente.',
        'Przybliżanie zmienia tylko obraz i z modem nie jest potrzebne: to, co pokazuje mapa, czytasz klawiszem Alt X '
        'i klawiszami sąsiadów. Naciśnij Enter na Dalej.'),
    'tooltips': (
        'Hovering over highlighted words needs the mouse, and the mod does not read the concepts inside the lesson '
        'text. In the mod windows, Shift V reads the game tooltip of the focused element instead. Press Enter on '
        'Continue without the mouse to go on.',
        'Pasar el cursor por las palabras resaltadas requiere ratón, y el mod no lee los conceptos dentro del texto de '
        'la lección. En las ventanas del mod, Mayús V lee el tooltip del juego del elemento enfocado. Intro en '
        'Continuar sin ratón para seguir.',
        'Najeżdżanie na wyróżnione słowa wymaga myszy, a mod nie czyta pojęć w tekście lekcji. W oknach moda Shift V '
        'czyta podpowiedź gry dla elementu, na którym jesteś. Naciśnij Enter na Kontynuuj bez myszy, aby przejść '
        'dalej.'),
    'tooltips_done': (
        'In the mod windows, Shift V reads the game tooltip of the focused element: breakdowns, requirements and why '
        'something is not available. Press Enter on Next.',
        'En las ventanas del mod, Mayús V lee el tooltip del juego del elemento enfocado: desgloses, requisitos y por '
        'qué algo no está disponible. Intro en Siguiente.',
        'W oknach moda Shift V czyta podpowiedź gry dla elementu, na którym jesteś: rozbicie wartości, wymagania i '
        'powód, dla którego coś jest niedostępne. Naciśnij Enter na Dalej.'),
    'paused': (
        'Shift Z says the date, the speed and whether the game is paused. Press Enter on Next.',
        'Mayús Z dice la fecha, la velocidad y si la partida está en pausa. Intro en Siguiente.',
        'Shift Z mówi datę, prędkość i to, czy gra jest wstrzymana. Naciśnij Enter na Dalej.'),
    'open_f1': (
        'Press F1: it opens your character sheet and the lesson moves on by itself. If the lesson is open, Escape takes '
        'you to the sheet. In the sheet, Up and Down read the data and Page Up and Page Down change category; Escape '
        'closes it, then Control Shift T reads the next part of the lesson.',
        'Pulsa F1: abre la ficha de tu personaje y la lección avanza sola. Si la lección está abierta, Escape te lleva a '
        'la ficha. En la ficha, Arriba y Abajo leen los datos y Re Pág y Av Pág cambian de categoría; Escape la cierra y '
        'después Control Mayús T lee la parte siguiente de la lección.',
        'Naciśnij F1: otworzy się karta twojej postaci, a lekcja sama przejdzie dalej. Jeśli lekcja jest otwarta, Escape '
        'przenosi cię do karty. W karcie strzałki w górę i w dół czytają dane, a Page Up i Page Down zmieniają '
        'kategorię; Escape ją zamyka, a potem Control Shift T czyta następną część lekcji.'),
    'f1_parts': (
        'Everything this part describes is in your F1 sheet: traits, skills, house, realm, titles and the people around '
        'you, each in its own category (Page Up and Page Down). Press Enter on Next.',
        'Todo lo que describe esta parte está en tu ficha F1: rasgos, habilidades, casa, señorío, títulos y las personas '
        'cercanas, cada cosa en su categoría (Re Pág y Av Pág). Intro en Siguiente.',
        'Wszystko, co opisuje ta część, jest w twojej karcie F1: cechy, umiejętności, ród, władztwo, tytuły i bliskie ci '
        'osoby, każde w swojej kategorii (Page Up i Page Down). Naciśnij Enter na Dalej.'),
    'marry': (
        'In the F1 sheet, among your key people, Enter on Find spouse opens the list of candidates. Enter chooses a '
        'candidate, Alt V opens their sheet and Control Enter sends the proposal; in the tutorial it is accepted at once.',
        'En la ficha F1, entre tus personas clave, Intro en Encontrar cónyuge abre la lista de candidatos. Intro elige un '
        'candidato, Alt V abre su ficha y Control Intro envía la propuesta; en el tutorial se acepta enseguida.',
        'W karcie F1, wśród kluczowych osób, Enter na wierszu Find spouse otwiera listę kandydatów. Enter wybiera '
        'kandydata, Alt V otwiera jego kartę, a Control Enter wysyła propozycję; w samouczku zostanie od razu przyjęta.'),
    'open_f2': (
        'Press F2: it opens My Realm and the lesson moves on. Control 1 is the summary and your domain, Control 2 your '
        'subjects, Control 3 the laws and Control 4 the succession.',
        'Pulsa F2: abre Mi reino y la lección avanza. Control 1 es el resumen y tu dominio, Control 2 tus súbditos, '
        'Control 3 las leyes y Control 4 la sucesión.',
        'Naciśnij F2: otworzy się okno Moje władztwo, a lekcja przejdzie dalej. Control 1 to podsumowanie i twoja '
        'domena, Control 2 twoi poddani, Control 3 prawa, a Control 4 sukcesja.'),
    'vassals': (
        'Press F2 and then Control 2: the Subjects tab lists your vassals, three lines each. Enter on one opens their '
        'sheet.',
        'Pulsa F2 y después Control 2: la pestaña de súbditos lista tus vasallos, tres líneas cada uno. Intro en uno abre '
        'su ficha.',
        'Naciśnij F2, a potem Control 2: karta poddanych pokazuje twoich wasali, po trzy wiersze na każdego. Enter na '
        'wasalu otwiera jego kartę.'),
    'succession': (
        'Press F2 and then Control 4: the Succession tab. Enter on a title opens its view.',
        'Pulsa F2 y después Control 4: la pestaña de sucesión. Intro en un título abre su vista.',
        'Naciśnij F2, a potem Control 4: karta sukcesji. Enter na tytule otwiera jego widok.'),
    'council': (
        'Press F4: it opens the council. Enter on a position expands it with the councillor and their tasks; Enter on a '
        'task chooses it.',
        'Pulsa F4: abre el consejo. Intro en un puesto lo despliega con el consejero y sus tareas; Intro en una tarea la '
        'elige.',
        'Naciśnij F4: otworzy się rada. Enter na stanowisku rozwija je z doradcą i jego zadaniami; Enter na zadaniu je '
        'wybiera.'),
    'council_tasks': (
        'In the council (F4), Enter on a position expands it and Enter on a task chooses it. Press Enter on Next.',
        'En el consejo (F4), Intro en un puesto lo despliega e Intro en una tarea la elige. Intro en Siguiente.',
        'W radzie (F4) Enter na stanowisku je rozwija, a Enter na zadaniu je wybiera. Naciśnij Enter na Dalej.'),
    'fabricate': (
        'First choose the county: Control Shift and a number say the counties around your capital; pressing the same '
        'number again opens the view of one outside your realm, and Escape closes it. Then press F4, Enter on your '
        'realm priest and Enter on the fabricate claim task: a task that the game asks to place on the map goes to that '
        'county.',
        'Primero elige el condado: Control Mayús y un número dicen los condados alrededor de tu capital; el mismo número '
        'otra vez abre la vista de uno fuera de tu reino, y Escape la cierra. Después pulsa F4, Intro en tu sacerdote '
        'del reino e Intro en la tarea de fabricar una reclamación: una tarea que el juego pide colocar en el mapa va a '
        'ese condado.',
        'Najpierw wybierz hrabstwo: Control Shift i cyfra mówią hrabstwa wokół twojej stolicy; ta sama cyfra drugi raz '
        'otwiera widok hrabstwa spoza twojego władztwa, a Escape go zamyka. Potem naciśnij F4, Enter na kapłanie '
        'władztwa i Enter na zadaniu fabrykowania roszczenia: zadanie, które gra każe wskazać na mapie, trafi do tego '
        'hrabstwa.'),
    'resources': (
        'Alt Z says your gold and opens the summary of your resources: prestige, piety, renown and the rest. Up and Down '
        'read it, Shift V gives each breakdown and Escape closes it. Press Enter on Next.',
        'Alt Z dice tu oro y abre el resumen de tus recursos: prestigio, piedad, renombre y los demás. Arriba y Abajo lo '
        'leen, Mayús V da cada desglose y Escape lo cierra. Intro en Siguiente.',
        'Alt Z mówi, ile masz złota, i otwiera podsumowanie zasobów: prestiż, pobożność, renomę i pozostałe. Strzałki je '
        'czytają, Shift V podaje rozbicie każdej wartości, a Escape je zamyka. Naciśnij Enter na Dalej.'),
    'unpause': (
        'Press Space to let time run; the mod says the result. Shift Z says the date and the speed, and Z and X change '
        'the speed.',
        'Pulsa Espacio para que corra el tiempo; el mod dice el resultado. Mayús Z dice la fecha y la velocidad, y Z y X '
        'cambian la velocidad.',
        'Naciśnij spację, aby czas popłynął; mod powie, co się stało. Shift Z mówi datę i prędkość, a Z i X zmieniają '
        'prędkość.'),
    'speeds': (
        'Z and X lower and raise the speed and the mod says it; Shift Z says the date, the speed and whether the game is '
        'paused. Press Enter on Next.',
        'Z y X bajan y suben la velocidad y el mod la dice; Mayús Z dice la fecha, la velocidad y si la partida está en '
        'pausa. Intro en Siguiente.',
        'Z i X zmniejszają i zwiększają prędkość, a mod ją mówi; Shift Z mówi datę, prędkość i to, czy gra jest '
        'wstrzymana. Naciśnij Enter na Dalej.'),
    'map': (
        'The map is read county by county: Alt X says the current county with its culture, faith and ruler, Control '
        'Shift and a number say its neighbours, and Home goes back to your capital. Your titles are in the F1 sheet and '
        'your counties in My Realm (F2). Press Enter on Next.',
        'El mapa se lee condado a condado: Alt X dice el condado actual con su cultura, fe y gobernante, Control Mayús y '
        'un número dicen sus vecinos, e Inicio vuelve a tu capital. Tus títulos están en la ficha F1 y tus condados en '
        'Mi reino (F2). Intro en Siguiente.',
        'Mapę czyta się hrabstwo po hrabstwie: Alt X mówi bieżące hrabstwo z jego kulturą, wiarą i władcą, Control Shift '
        'z cyfrą mówią jego sąsiadów, a Home wraca do twojej stolicy. Twoje tytuły są w karcie F1, a hrabstwa w oknie '
        'Moje władztwo (F2). Naciśnij Enter na Dalej.'),
    'lifestyle_open': (
        'Open your F1 sheet and press Control Shift L: it opens the lifestyle window and the lesson moves on.',
        'Abre tu ficha F1 y pulsa Control Mayús L: abre la ventana de estilo de vida y la lección avanza.',
        'Otwórz kartę F1 i naciśnij Control Shift L: otworzy się okno stylu życia, a lekcja przejdzie dalej.'),
    'lifestyle_focus': (
        'In the lifestyle window, Enter opens a lifestyle with its focuses and Control Enter on a focus chooses it. '
        'Shift V says the experience and the requirements.',
        'En la ventana de estilo de vida, Intro abre un estilo con sus enfoques y Control Intro en un enfoque lo elige. '
        'Mayús V dice la experiencia y los requisitos.',
        'W oknie stylu życia Enter otwiera styl życia z jego ukierunkowaniami, a Control Enter na ukierunkowaniu je '
        'wybiera. Shift V mówi o doświadczeniu i wymaganiach.'),
    'interact_heir': (
        'Press F1, find your heir among your key people and press Shift Enter: it opens the interaction menu with them.',
        'Pulsa F1, busca a tu heredero entre tus personas clave y pulsa Mayús Intro: abre el menú de interacciones con '
        'él.',
        'Naciśnij F1, znajdź swojego dziedzica wśród kluczowych osób i naciśnij Shift Enter: otworzy się menu interakcji '
        'z nim.'),
    'send_gift': (
        'In the interaction menu, Enter on the gift interaction opens its window, and Control Enter sends it.',
        'En el menú de interacciones, Intro en la interacción de enviar un regalo abre su ventana, y Control Intro lo '
        'envía.',
        'W menu interakcji Enter na interakcji wysłania podarunku otwiera jej okno, a Control Enter go wysyła.'),
    'messages': (
        'The mod reads messages and toasts as they appear. M opens the message settings and, there, Control 2 the '
        'Message Log with the last notices. Press Enter on Next.',
        'El mod lee los mensajes y avisos al aparecer. M abre la configuración de mensajes y, allí, Control 2 el '
        'registro de mensajes con los últimos avisos. Intro en Siguiente.',
        'Mod czyta wiadomości i powiadomienia, gdy się pojawiają. M otwiera ustawienia wiadomości, a tam Control 2 '
        'dziennik z ostatnimi powiadomieniami. Naciśnij Enter na Dalej.'),
    'dynasty': (
        'In the F1 sheet, Enter on House or Dynasty opens their window, with the members, legacies and renown; Enter on '
        'living members opens their list.',
        'En la ficha F1, Intro en Casa o Dinastía abre su ventana, con los miembros, los legados y el renombre; Intro en '
        'los miembros vivos abre su lista.',
        'W karcie F1 Enter na rodzie lub dynastii otwiera ich okno z członkami, dziedzictwem i renomą; Enter na żyjących '
        'członkach otwiera ich listę.'),
    'find_spouse': (
        'Open the F1 sheet of an unmarried character, yours or another, and press Shift Enter: the interaction menu '
        'opens. Enter on Find Spouse opens the marriage window.',
        'Abre la ficha F1 de un personaje sin casar, el tuyo u otro, y pulsa Mayús Intro: se abre el menú de '
        'interacciones. Intro en Encontrar cónyuge abre la ventana del matrimonio.',
        'Otwórz kartę F1 niezamężnej lub nieżonatej postaci, swojej albo innej, i naciśnij Shift Enter: otworzy się menu '
        'interakcji. Enter na znalezieniu małżonka otwiera okno małżeństwa.'),
    'choose_spouse': (
        'Each candidate takes three lines. Page Down from the candidates leads to Sort and filter: Enter expands a filter '
        'and chooses an option, and X resets the filters. Enter chooses a candidate and Alt V opens their sheet.',
        'Cada candidato ocupa tres líneas. Av Pág desde los candidatos lleva a Ordenar y filtrar: Intro despliega un '
        'filtro y elige una opción, y X restablece los filtros. Intro elige un candidato y Alt V abre su ficha.',
        'Każdy kandydat zajmuje trzy wiersze. Page Down z listy kandydatów prowadzi do sortowania i filtrów: Enter '
        'rozwija filtr i wybiera opcję, a X przywraca filtry. Enter wybiera kandydata, a Alt V otwiera jego kartę.'),
    'send_proposal': (
        'Enter on a candidate chooses them, and Control Enter sends the proposal.',
        'Intro en un candidato lo elige, y Control Intro envía la propuesta.',
        'Enter na kandydacie go wybiera, a Control Enter wysyła propozycję.'),
    'dejure_map': (
        'Press Shift Q for the de jure duchies map mode and then E to go back to Realms. The mod does not read map '
        'modes, but the lesson notices the change.',
        'Pulsa Mayús Q para el modo de mapa de ducados de iure y después E para volver a Reinos. El mod no lee los modos '
        'de mapa, pero la lección nota el cambio.',
        'Naciśnij Shift Q, aby włączyć tryb mapy księstw de iure, a potem E, aby wrócić do władztw. Mod nie czyta trybów '
        'mapy, ale lekcja zauważy zmianę.'),
    'build': (
        'Press Alt S to open the view of your capital, or F2 and Enter on it. Page Down to Districts, Enter on the '
        'villages district, then choose Meadowlands and Pastures with Enter and press Control Enter to build it.',
        'Pulsa Alt S para abrir la vista de tu capital, o F2 e Intro en ella. Av Pág hasta Distritos, Intro en el '
        'distrito de aldeas, después elige Prados y pastos con Intro y pulsa Control Intro para construirlo.',
        'Naciśnij Alt S, aby otworzyć widok stolicy, albo F2 i Enter na niej. Page Down do dzielnic, Enter na dzielnicy '
        'wiejskiej, potem wybierz Łąki i pastwiska klawiszem Enter i naciśnij Control Enter, aby zbudować.'),
    'intrigue': (
        'Press F7: it opens Intrigue on the Schemes tab. Up and Down read your schemes; Control 2 is Hooks and Secrets.',
        'Pulsa F7: abre Intriga en la pestaña de maquinaciones. Arriba y Abajo leen tus maquinaciones; Control 2 es '
        'Ganchos y secretos.',
        'Naciśnij F7: otworzy się okno intryg na karcie spisków. Strzałki czytają twoje spiski; Control 2 to haki i '
        'sekrety.'),
    'sway': (
        'Press F4, go to your court chaplain and press Shift Enter: in the interaction menu, Enter on Sway opens the '
        'scheme and Control Enter starts it.',
        'Pulsa F4, ve a tu capellán de la corte y pulsa Mayús Intro: en el menú de interacciones, Intro en Influir abre '
        'la maquinación y Control Intro la inicia.',
        'Naciśnij F4, przejdź do kapelana dworu i naciśnij Shift Enter: w menu interakcji Enter na zjednywaniu otwiera '
        'spisek, a Control Enter go rozpoczyna.'),
    'hooks': (
        'Press F7 and then Control 2: the Hooks and Secrets tab.',
        'Pulsa F7 y después Control 2: la pestaña de ganchos y secretos.',
        'Naciśnij F7, a potem Control 2: karta haków i sekretów.'),
    'vassal_contract': (
        'To change a vassal contract: F2, Control 2 for your subjects and Control Enter on the third line of the vassal. '
        'Press Enter on Next.',
        'Para cambiar un contrato de vasallaje: F2, Control 2 para tus súbditos y Control Intro en la tercera línea del '
        'vasallo. Intro en Siguiente.',
        'Aby zmienić umowę wasalną: F2, Control 2 dla poddanych i Control Enter na trzecim wierszu wasala. Naciśnij '
        'Enter na Dalej.'),
    'military': (
        'Press F3: it opens the military window with your levies, men-at-arms and mercenaries.',
        'Pulsa F3: abre la ventana militar con tus levas, hombres de armas y mercenarios.',
        'Naciśnij F3: otworzy się okno wojskowe z pospolitym ruszeniem, oddziałami zbrojnych i najemnikami.'),
    'rally': (
        'In F3, Control Enter on Raise armies raises them. Press Enter on Next.',
        'En F3, Control Intro en Levantar ejércitos los levanta. Intro en Siguiente.',
        'W oknie F3 Control Enter na zebraniu armii je zbiera. Naciśnij Enter na Dalej.'),
    'declare_war': (
        'Press F1 and Control Shift G: the neighbours of your realm. Enter on the Earl of Desmond opens his sheet, and '
        'there Shift Enter opens the interaction menu: Enter on Declare War, Enter chooses the casus belli and Control '
        'Enter declares the war.',
        'Pulsa F1 y Control Mayús G: los vecinos de tu reino. Intro en el conde de Desmond abre su ficha, y allí Mayús '
        'Intro abre el menú de interacciones: Intro en Declarar la guerra, Intro elige el casus belli y Control Intro '
        'declara la guerra.',
        'Naciśnij F1 i Control Shift G: sąsiedzi twojego władztwa. Enter na hrabim Desmond otwiera jego kartę, a tam '
        'Shift Enter otwiera menu interakcji: Enter na wypowiedzeniu wojny, Enter wybiera casus belli, a Control Enter '
        'wypowiada wojnę.'),
    'raise': (
        'Press F3 and Control Enter on Raise armies, then Space to let time run while they gather.',
        'Pulsa F3 y Control Intro en Levantar ejércitos; después Espacio para que pase el tiempo mientras se reúnen.',
        'Naciśnij F3 i Control Enter na zebraniu armii, a potem spację, aby czas płynął, gdy się zbierają.'),
    'army_move': (
        'The mod cannot give marching orders yet, because the game only offers them with the mouse. Turn on automated '
        'armies instead: F3 and Enter on Automated armies. Press Enter on Next.',
        'El mod todavía no puede dar órdenes de marcha, porque el juego solo las ofrece con el ratón. Activa en su lugar '
        'los ejércitos automáticos: F3 e Intro en Ejércitos automáticos. Intro en Siguiente.',
        'Mod nie umie jeszcze wydawać rozkazów marszu, bo gra daje je tylko myszą. Zamiast tego włącz automatyczne armie: '
        'F3 i Enter na wierszu Automated armies. Naciśnij Enter na Dalej.'),
    'battle': (
        'Your armies are in the outliner, Control Shift Q: Enter on one opens its window, read only, with its battle. '
        'The siege window is not read yet. Battle results are in Tab, under Diplomacy. Press Enter on Next.',
        'Tus ejércitos están en el panel lateral, Control Mayús Q: Intro en uno abre su ventana, solo de lectura, con su '
        'batalla. La ventana de asedio aún no se lee. Los resultados de las batallas están en Tab, en Diplomacia. Intro '
        'en Siguiente.',
        'Twoje armie są w panelu bocznym, Control Shift Q: Enter na armii otwiera jej okno, tylko do odczytu, z bitwą. '
        'Okno oblężenia nie jest jeszcze czytane. Wyniki bitew są pod klawiszem Tab, w dyplomacji. Naciśnij Enter na '
        'Dalej.'),
    'warscore': (
        'Alt W opens the war overview with the war score, and Control Shift W lists your wars. Press Enter on Next.',
        'Alt W abre la vista de la guerra con la puntuación de guerra, y Control Mayús W lista tus guerras. Intro en '
        'Siguiente.',
        'Alt W otwiera przegląd wojny z wynikiem wojny, a Control Shift W wymienia twoje wojny. Naciśnij Enter na Dalej.'),
    'win_war': (
        'Press Alt W: in the war overview, Shift V reads each item and Control Enter sends the peace terms.',
        'Pulsa Alt W: en la vista de la guerra, Mayús V lee cada elemento y Control Intro envía las condiciones de paz.',
        'Naciśnij Alt W: w przeglądzie wojny Shift V czyta każdy element, a Control Enter wysyła warunki pokoju.'),
    'lose_war': (
        'Press Alt W: in the war overview you can offer a white peace or surrender, and Control Enter sends the terms. '
        'Press Enter on Next.',
        'Pulsa Alt W: en la vista de la guerra puedes ofrecer una paz blanca o rendirte, y Control Intro envía las '
        'condiciones. Intro en Siguiente.',
        'Naciśnij Alt W: w przeglądzie wojny możesz zaproponować biały pokój albo się poddać, a Control Enter wysyła '
        'warunki. Naciśnij Enter na Dalej.'),
    'final': (
        'Advice appears among the alerts in Tab: Page Down to Alerts and Enter opens one. Its lesson is announced and '
        'Control Shift T reads it.',
        'Los consejos aparecen entre las alertas de Tab: Av Pág hasta Alertas e Intro abre uno. Su lección se anuncia y '
        'Control Mayús T la lee.',
        'Porady pojawiają się wśród alertów pod klawiszem Tab: Page Down do alertów, a Enter otwiera poradę. Mod ogłosi '
        'jej lekcję, a Control Shift T ją przeczyta.'),
    'liege': (
        'In the F1 sheet, find your liege and press Shift Enter: it opens the interaction menu with him.',
        'En la ficha F1, busca a tu señor y pulsa Mayús Intro: abre el menú de interacciones con él.',
        'W karcie F1 znajdź swojego seniora i naciśnij Shift Enter: otworzy się menu interakcji z nim.'),
    'estate': (
        'Press F1, Enter on House and then Enter on the domicile to open your estate. Inside, the lesson moves on by '
        'itself: Enter on an empty building slot, choose a building with Enter and press Control Enter to build it; '
        'then Enter on the Manor; finally Escape until the estate closes.',
        'Pulsa F1, Intro en Casa y después Intro en el domicilio para abrir tu hacienda. Dentro, la lección avanza sola: '
        'Intro en un espacio vacío, elige un edificio con Intro y pulsa Control Intro para construirlo; después Intro en '
        'la Mansión; al final, Escape hasta cerrar la hacienda.',
        'Naciśnij F1, Enter na rodzie, a potem Enter na siedzibie, aby otworzyć posiadłość. W środku lekcja sama '
        'przechodzi dalej: Enter na pustym miejscu na budynek, wybierz budynek klawiszem Enter i naciśnij Control Enter, '
        'aby go zbudować; potem Enter na dworze; na koniec Escape, aż posiadłość się zamknie.'),
    'estate_steps': (
        'In the estate: Enter on an empty building slot, choose a building with Enter and Control Enter builds it; then '
        'Enter on the Manor; finally Escape until the estate closes.',
        'En la hacienda: Intro en un espacio vacío, elige un edificio con Intro y Control Intro lo construye; después '
        'Intro en la Mansión; al final, Escape hasta cerrar la hacienda.',
        'W posiadłości: Enter na pustym miejscu na budynek, wybierz budynek klawiszem Enter, a Control Enter go buduje; '
        'potem Enter na dworze; na koniec Escape, aż posiadłość się zamknie.'),
    'government': (
        'Press Alt F1: it opens the government panel and the lesson moves on. The mod does not read this window yet; '
        'Escape closes it.',
        'Pulsa Alt F1: abre el panel del gobierno y la lección avanza. El mod todavía no lee esta ventana; Escape la '
        'cierra.',
        'Naciśnij Alt F1: otworzy się panel rządu, a lekcja przejdzie dalej. Mod nie czyta jeszcze tego okna; Escape je '
        'zamyka.'),
    'decisions': (
        'Press F9: it opens the decisions. Enter on one opens its detail and Control Enter takes it.',
        'Pulsa F9: abre las decisiones. Intro en una abre su detalle y Control Intro la toma.',
        'Naciśnij F9: otworzą się decyzje. Enter na decyzji otwiera jej szczegóły, a Control Enter ją podejmuje.'),
    'study': (
        'In F9, Enter on the decision to study the Confucian classics opens its detail, and Control Enter takes it.',
        'En F9, Intro en la decisión de estudiar los clásicos confucianos abre su detalle, y Control Intro la toma.',
        'W oknie F9 Enter na decyzji o studiowaniu klasyki konfucjańskiej otwiera jej szczegóły, a Control Enter ją '
        'podejmuje.'),
    'china_schemes': (
        'Press F7: it opens Intrigue with your schemes; your study is there.',
        'Pulsa F7: abre Intriga con tus maquinaciones; tu estudio está ahí.',
        'Naciśnij F7: otworzy się okno intryg z twoimi spiskami; jest tam twoja nauka.'),
    # Consejos reactivos, por la ventana que piden abrir (WIDGETS).
    'diarchy': (
        'Press F2: Enter on the diarchy opens its window.',
        'Pulsa F2: Intro en la diarquía abre su ventana.',
        'Naciśnij F2: Enter na diarchii otwiera jej okno.'),
    'royal_court': (
        'Shift F2 opens the royal court. The mod reads the throne room; grandeur, artifacts and visuals are not read yet.',
        'Mayús F2 abre la corte real. El mod lee la sala del trono; grandeza, artefactos y aspecto aún no se leen.',
        'Shift F2 otwiera dwór królewski. Mod czyta salę tronową; splendor, artefakty i wygląd nie są jeszcze czytane.'),
    'situations': (
        'Press 0 to open Situations; Enter on a situation opens its window, with its phase, regions and participants.',
        'Pulsa 0 para abrir Situaciones; Intro en una situación abre su ventana, con su fase, regiones y participantes.',
        'Naciśnij 0, aby otworzyć sytuacje; Enter na sytuacji otwiera jej okno z fazą, regionami i uczestnikami.'),
    'laws': (
        'Press F2 and then Control 3: the laws. Enter expands a group and Control Enter enacts the focused law.',
        'Pulsa F2 y después Control 3: las leyes. Intro despliega un grupo y Control Intro promulga la ley enfocada.',
        'Naciśnij F2, a potem Control 3: prawa. Enter rozwija grupę, a Control Enter wprowadza prawo, na którym jesteś.'),
    'realm': (
        'Press F2: it opens My Realm, with your domain, subjects, laws and succession (Control 1 to Control 4).',
        'Pulsa F2: abre Mi reino, con tu dominio, súbditos, leyes y sucesión (Control 1 a Control 4).',
        'Naciśnij F2: otworzy się okno Moje władztwo z domeną, poddanymi, prawami i sukcesją (Control 1 do Control 4).'),
    'holding': (
        'Alt S opens the view of your capital; from My Realm (F2), Enter on a holding opens its view. Page Down moves '
        'between the summary, baronies and districts.',
        'Alt S abre la vista de tu capital; desde Mi reino (F2), Intro en una propiedad abre su vista. Av Pág pasa entre '
        'el resumen, las baronías y los distritos.',
        'Alt S otwiera widok twojej stolicy; z okna Moje władztwo (F2) Enter na posiadłości otwiera jej widok. Page Down '
        'przechodzi między podsumowaniem, baroniami i dzielnicami.'),
    'culture': (
        'Alt T opens your culture; Page Up and Page Down change category.',
        'Alt T abre tu cultura; Re Pág y Av Pág cambian de categoría.',
        'Alt T otwiera twoją kulturę; Page Up i Page Down zmieniają kategorię.'),
    'faith': (
        'Alt R opens your faith; Page Up and Page Down change category, and its Actions create or reform a faith.',
        'Alt R abre tu fe; Re Pág y Av Pág cambian de categoría, y sus Acciones crean o reforman una fe.',
        'Alt R otwiera twoją wiarę; Page Up i Page Down zmieniają kategorię, a jej działania tworzą lub reformują wiarę.'),
    'beliefs': (
        'Control Alt R opens your personal beliefs.',
        'Control Alt R abre tus creencias personales.',
        'Control Alt R otwiera twoje osobiste przekonania.'),
    'house': (
        'In the F1 sheet, Enter on House or Dynasty opens their window.',
        'En la ficha F1, Intro en Casa o Dinastía abre su ventana.',
        'W karcie F1 Enter na rodzie lub dynastii otwiera ich okno.'),
    'court': (
        'Press F6: it opens the court. Enter on a position expands it.',
        'Pulsa F6: abre la corte. Intro en un puesto lo despliega.',
        'Naciśnij F6: otworzy się dwór. Enter na stanowisku je rozwija.'),
    'factions': (
        'Press F8: it opens the factions. Enter expands a faction.',
        'Pulsa F8: abre las facciones. Intro despliega una facción.',
        'Naciśnij F8: otworzą się frakcje. Enter rozwija frakcję.'),
    'trade': (
        'Press F5: it opens Trade; View the market opens the market window.',
        'Pulsa F5: abre Comercio; Ver el mercado abre la ventana del mercado.',
        'Naciśnij F5: otworzy się handel; wiersz View the market otwiera okno rynku.'),
    'epidemics': (
        'Press P: it opens the epidemics. Enter on an epidemic opens its detail.',
        'Pulsa P: abre las epidemias. Intro en una epidemia abre su detalle.',
        'Naciśnij P: otworzą się epidemie. Enter na epidemii otwiera jej szczegóły.'),
    'activities': (
        'Press Shift F9: it opens the activities.',
        'Pulsa Mayús F9: abre las actividades.',
        'Naciśnij Shift F9: otworzą się aktywności.'),
    'war_overview': (
        'Alt W opens the war overview, and Control Shift W lists your wars.',
        'Alt W abre la vista de la guerra, y Control Mayús W lista tus guerras.',
        'Alt W otwiera przegląd wojny, a Control Shift W wymienia twoje wojny.'),
    'title_view': (
        'The view of a title opens with Enter on it, for example in My Realm (F2) or in the F1 sheet.',
        'La vista de un título se abre con Intro en él, por ejemplo en Mi reino (F2) o en la ficha F1.',
        'Widok tytułu otwierasz klawiszem Enter na tytule, na przykład w oknie Moje władztwo (F2) albo w karcie F1.'),
    'map_mode': (
        'This step asks for a map mode. The mod does not read map modes; its game key works, and the lesson notices the '
        'change.',
        'Este paso pide un modo de mapa. El mod no lee los modos de mapa; su tecla del juego funciona y la lección nota '
        'el cambio.',
        'Ten krok wymaga trybu mapy. Mod nie czyta trybów mapy; działa klawisz gry, a lekcja zauważy zmianę.'),
    'not_read': (
        'The mod does not read this window yet.',
        'El mod todavía no lee esta ventana.',
        'Mod nie czyta jeszcze tego okna.'),
}

# Pasos de las lecciones guiadas (tutorial rápido y completo, China y guerra).
STEPS: dict[str, str] = {
    'lesson_basics_welcome': 'welcome', 'lesson_china_introduction': 'start',
    'lesson_basics_quick_camera': 'camera', 'lesson_basics_camera': 'camera', 'lesson_china_camera': 'camera',
    'lesson_basics_quick_zoom': 'zoom', 'lesson_china_zoom': 'zoom',
    **{step: 'tooltips' for step in NESTED_TOOLTIPS},
    **{f'{step}_complete': 'tooltips_done' for step in NESTED_TOOLTIPS},
    'lesson_basics_paused_intro': 'paused',
    'lesson_basics_quick_characters': 'open_f1', 'lesson_basics_characters': 'open_f1',
    'lesson_china_characters': 'open_f1', 'lesson_basics_marriage_concept_1': 'open_f1',
    **{step: 'f1_parts' for step in (
        'lesson_basics_quick_this_is_you_1', 'lesson_basics_quick_this_is_you_3', 'lesson_basics_quick_skills',
        'lesson_basics_quick_your_domain_1', 'lesson_basics_quick_your_domain_2', 'lesson_basics_quick_your_domain_3',
        'lesson_basics_quick_relationships', 'lesson_basics_skills', 'lesson_basics_traits_1', 'lesson_basics_traits_2',
        'lesson_china_this_is_you_1', 'lesson_china_this_is_you_3', 'lesson_china_skills', 'lesson_china_house',
        'lesson_china_realm', 'lesson_china_titles', 'lesson_china_relationships')},
    **{step: 'marry' for step in (
        'lesson_basics_quick_this_is_you_2', 'lesson_basics_quick_marriage_window', 'lesson_china_this_is_you_2',
        'lesson_china_marriage_window')},
    'lesson_basics_quick_realm': 'open_f2',
    **{step: 'vassals' for step in (
        'lesson_basics_quick_vassals', 'lesson_basics_quick_vassals_2', 'lesson_basics_vassals_concept',
        'lesson_basics_vassals_concept_complete_2')},
    'lesson_basics_succession_laws': 'succession', 'lesson_basics_succession_laws_complete_2': 'succession',
    'lesson_basics_quick_council_1': 'council', 'lesson_basics_council_concept': 'council',
    'lesson_basics_quick_council_2': 'council_tasks', 'lesson_basics_council_tasks': 'council_tasks',
    'lesson_basics_quick_council_3': 'fabricate',
    'lesson_basics_quick_resources_1': 'resources', 'lesson_basics_resources_1': 'resources',
    'lesson_china_resources_1': 'resources',
    'lesson_basics_quick_resources_time': 'unpause', 'lesson_basics_pausing_3': 'unpause',
    'lesson_china_unpause': 'unpause', 'lesson_basics_pausing_2': 'speeds',
    **{step: 'map' for step in (
        'lesson_basics_web_of_titles', 'lesson_basics_realm', 'lesson_basics_map_modes', 'lesson_basics_landed_titles',
        'lesson_basics_holdings_and_buildings')},
    'lesson_basics_lifestyles_1': 'lifestyle_open',
    'lesson_basics_lifestyles_2': 'lifestyle_focus', 'lesson_basics_lifestyles_no_GUI_highlight': 'lifestyle_focus',
    'lesson_basics_interacting_1': 'interact_heir', 'lesson_basics_interacting_2': 'send_gift',
    'lesson_basics_interacting_3': 'messages', 'lesson_basics_marriage_final_notes': 'messages',
    **{step: 'dynasty' for step in (
        'lesson_basics_many_lives_2', 'lesson_basics_many_lives_2_no_GUI_highlight', 'lesson_basics_renown',
        'lesson_basics_renown_no_GUI_highlight', 'lesson_basics_renown_no_GUI_highlight_2')},
    'lesson_basics_marriage_concept_2': 'find_spouse', 'lesson_basics_marriage_concept_2_b': 'find_spouse',
    **{step: 'choose_spouse' for step in (
        'lesson_basics_find_spouse_concept', 'lesson_basics_choosing_a_spouse',
        'lesson_basics_choosing_a_spouse_no_GUI_highlight')},
    'lesson_basics_say_yes': 'send_proposal', 'lesson_basics_said_yes': 'send_proposal',
    'lesson_basics_de_jure_cbs': 'dejure_map', 'lesson_basics_de_jure_cbs_complete_1': 'dejure_map',
    'lesson_basics_buildings': 'build', 'lesson_basics_buildings_no_GUI_highlight': 'build',
    'lesson_basics_schemes_concept': 'intrigue', 'lesson_basics_schemes_concept_complete': 'intrigue',
    'lesson_basics_schemes_sway_complete': 'intrigue', 'lesson_basics_schemes_sway': 'sway',
    'lesson_basics_hooks': 'hooks', 'lesson_basics_hooks_complete': 'vassal_contract',
    'lesson_basics_levies': 'military', 'lesson_basics_levies_complete': 'military',
    'lesson_basics_rally_points': 'rally',
    'lesson_declare_war_step_1': 'declare_war', 'lesson_declare_war_step_1_complete': 'declare_war',
    'lesson_declare_war_step_2': 'declare_war',
    'lesson_raise_troops_step_1': 'raise', 'lesson_raise_troops_step_2': 'raise',
    'lesson_army_movement_step_1': 'army_move',
    **{step: 'battle' for step in (
        'lesson_army_purpose_step_1', 'lesson_battle_mechanics_step_1', 'lesson_siege_mechanics_step_1')},
    'lesson_warscore_step_1': 'warscore', 'lesson_warscore_step_2': 'warscore',
    'lesson_winning_wars_step_1': 'win_war', 'lesson_losing_wars_step_1': 'lose_war',
    **{step: 'final' for step in (
        'lesson_basics_quick_done', 'lesson_china_done', 'lesson_war_final_notes_victory_step_1',
        'lesson_war_final_notes_defeat_step_1', 'lesson_war_final_notes_white_peace_step_1',
        'lesson_war_final_notes_invalidated_step_1', 'lesson_guided_final_notes_mission_step_1')},
    'lesson_china_liege_introduction': 'liege', 'lesson_china_open_estate': 'estate',
    **{step: 'estate_steps' for step in (
        'lesson_china_estate_intro', 'lesson_china_estate_build_list', 'lesson_china_estate_manor',
        'lesson_china_estate_manor_selected', 'lesson_china_estate_close')},
    'lesson_china_admin_open': 'government', 'lesson_china_decisions_open': 'decisions',
    'lesson_china_decisions': 'study',
    'lesson_china_schemes_open': 'china_schemes', 'lesson_china_schemes_list': 'china_schemes',
}

# Consejos reactivos: la ventana que el paso pide abrir (is_widgetid_open, has_map_mode, is_game_view_open), en orden
# de preferencia. Un paso sin ninguna de estas ventanas no lleva indicación.
WIDGETS: dict[str, str] = {
    'character_window': 'open_f1', 'my_realm_window': 'realm', 'my_realm_domain_body': 'realm',
    'realm_panel_contents': 'realm', 'tab_vassals': 'vassals', 'realm_panel_top_laws': 'laws',
    'diarchy_window': 'diarchy', 'open_future_diarchy_tutorial_uses_this': 'diarchy',
    'military_view': 'military', 'menatarms_view': 'military', 'council_window': 'council',
    'court_positions_subtab_tutorial_uses_this': 'court', 'intrigue_window': 'intrigue', 'my_own_schemes': 'intrigue',
    'faction_panel_potential_factions': 'factions', 'decisions_panel_decisions_scrollarea': 'decisions',
    'activity_panel': 'activities', 'war_overview_window': 'war_overview',
    'royal_court_window_tutorial_uses_this': 'royal_court', 'royal_court_throne_room_view_tutorial_uses_this': 'royal_court',
    'royal_court_grandeur_view_tutorial_uses_this': 'royal_court', 'court_artifact_tab_open_tutorial_uses_this': 'royal_court',
    'window_tgp_dynastic_cycle': 'situations', 'dynastic_cycles_groups_tab_contents': 'situations',
    'dynastic_cycles_eras_tab_contents': 'situations', 'window_the_great_steppe': 'situations',
    'catalysts_sub_window': 'situations', 'window_pam_christian_church': 'situations',
    'christian_church_tab_overview': 'situations', 'christian_church_tab_participants': 'situations',
    'holding_view': 'holding', 'holding_view_buildings_area': 'holding', 'district_view': 'holding',
    'culture_window': 'culture', 'innovations_area_tutorial_uses_this': 'culture',
    'faith_window': 'faith', 'faith_creation_window': 'faith', 'window_personal_beliefs': 'beliefs',
    'dynasty_house_view': 'house', 'trade_market_window': 'trade',
    'trade_routes_tab_content_tutorial_uses_this': 'trade', 'epidemics_window': 'epidemics',
    'epidemic_in_focus': 'epidemics', 'title_view_window': 'title_view',
    'clerical_regions': 'map_mode', 'religions': 'map_mode', 'holy_orders': 'map_mode',
    'build_queue_window': 'not_read', 'legends_window': 'not_read', 'travel_planner_window': 'not_read',
    'confederation_window': 'not_read', 'great_project': 'not_read', 'plan_great_project': 'not_read',
    'tab_projects': 'not_read', 'cardinals_window': 'not_read', 'inventory_view': 'royal_court',
}

# Bienvenida del tutorial (tools/tutorial.py) y texto del botón propio de los tooltips anidados.
UI: dict[str, tuple[str, str, str]] = {
    CONTINUE_TEXT: ('Continue without the mouse', 'Continuar sin ratón', 'Kontynuuj bez myszy'),
    'AAC_TH_UI_keys': (
        'Up and Down read this dialog. On a tutorial character, Control Enter starts that tutorial; Enter on Close '
        'closes the welcome without starting it.',
        'Arriba y Abajo leen este diálogo. En un personaje del tutorial, Control Intro empieza ese tutorial; Intro en '
        'Cerrar cierra la bienvenida sin empezarlo.',
        'Strzałki w górę i w dół czytają to okno. Na postaci z samouczka Control Enter rozpoczyna ten samouczek; Enter '
        'na Zamknij zamyka powitanie bez rozpoczynania go.'),
    'AAC_TH_UI_play': (
        'Control Enter starts this tutorial.',
        'Control Intro empieza este tutorial.',
        'Control Enter rozpoczyna ten samouczek.'),
    'AAC_TH_UI_no_dlc': (
        'Not available: it needs a DLC that is not active.',
        'No disponible: necesita un DLC que no está activo.',
        'Niedostępne: wymaga DLC, które nie jest aktywne.'),
}


def text(values: tuple[str, str, str], language: str) -> str:
    return values[OWN.index(language)] if language in OWN else values[0]


def hint(hint_id: str, language: str) -> str:
    return LEAD.get(language, LEAD['english']) + text(HINTS[hint_id], language)


def lesson_steps(game: Path) -> dict[str, dict[str, object]]:
    """Pasos de todas las lecciones del juego: {clave: {'file', 'widgets'}}; los widgets por orden de aparición."""
    steps: dict[str, dict[str, object]] = {}
    for path in sorted((game/LESSONS).glob('*.txt')):
        source = path.read_text(encoding='utf-8-sig', errors='replace')
        for lesson in parse(source).children:
            for step in lesson.children:
                if not step.get('text'):
                    continue
                body = source[step.opening:step.closing]
                gates = re.findall(r'(?:is_widgetid_open|has_map_mode|is_game_view_open)\s*=\s*"?([A-Za-z0-9_]+)', body)
                steps.setdefault(step.kind, {'file': path.name, 'widgets': gates})
    return steps


def step_hints(game: Path) -> dict[str, str]:
    """Indicación de cada paso: las guiadas por su clave, los consejos reactivos por la ventana que piden abrir."""
    steps = lesson_steps(game)
    missing = sorted(set(STEPS) - set(steps))
    if missing:
        raise ValueError(f'Pasos del tutorial que ya no existen en el juego: {missing}')
    result: dict[str, str] = {}
    for key, info in steps.items():
        if key in STEPS:
            result[key] = STEPS[key]
            continue
        found = next((WIDGETS[w] for w in info['widgets'] if w in WIDGETS), None)  # type: ignore[union-attr]
        if found:
            result[key] = found
    return result


def check() -> None:
    for name, values in (*HINTS.items(), *UI.items()):
        if len(values) != len(OWN):
            raise ValueError(f'Indicación sin sus tres idiomas: {name}')
        for value in values:
            if not value.strip() or FORBIDDEN.search(value):
                raise ValueError(f'Texto no admitido en {name}: {value!r}')
    unknown = sorted({*STEPS.values(), *WIDGETS.values()} - set(HINTS))
    if unknown:
        raise ValueError(f'Indicaciones sin texto: {unknown}')


def localization(language: str, steps: dict[str, dict[str, object]], hints: dict[str, str]) -> str:
    lines = [f'l_{language}:']
    lines += [f' {key}:0 "{text(values, language)}"' for key, values in sorted(UI.items())]
    lines += [f' {PREFIX}{key}:0 "{hint(hints[key], language) if key in hints else ""}"' for key in sorted(steps)]
    return '\n'.join(lines) + '\n'


def localization_outputs() -> list[str]:
    return [f'localization/{language}/aac_tutorial_l_{language}.yml' for language in LANGUAGES]


def outputs() -> list[str]:
    return [*localization_outputs(), *LESSON_OUTPUTS]


def adapt_lessons(source: str, file_name: str) -> str:
    """Añade «Continuar sin ratón» a los pasos de tooltips anidados del archivo, con el destino de su transición nativa."""
    tree = parse(source)
    edits = []
    for step_key in (k for k, name in NESTED_TOOLTIPS.items() if name == file_name):
        blocks = [b for lesson in tree.children for b in lesson.children if b.kind == step_key]
        if len(blocks) != 1:
            raise ValueError(f'Paso de tooltips anidados no reconocido: {step_key}')
        step = blocks[0]
        body = source[step.opening:step.closing]
        targets = re.findall(r'trigger_transition\s*=\s*\{.*?button_id\s*=\s*"next".*?target\s*=\s*(\w+)', body, re.S)
        if targets != [f'{step_key}_complete'] or 'is_tooltip_with_name_open' not in body:
            raise ValueError(f'Transición nativa de {step_key} no reconocida: {targets}')
        edits.append((step.closing, step.closing, f'''
		# Accessible CK3 (No OCR): sin ratón no se pueden abrir los tooltips anidados; la hoja de la lección ofrece
		# este botón, que lleva al mismo paso que la transición nativa (tools/tutorial_hints.py).
		gui_transition = {{
			button_id = "{CONTINUE}"
			button_text = "{CONTINUE_TEXT}"
			target = {targets[0]}
		}}
	'''))
    return apply_edits(source, edits)


def write(game: Path, output: Path) -> dict[str, int]:
    """Localización de las indicaciones y copias adaptadas de los archivos de lecciones."""
    check()
    steps = lesson_steps(game)
    hints = step_hints(game)
    for relative, language in zip(localization_outputs(), LANGUAGES):
        path = output/relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(localization(language, steps, hints), encoding='utf-8-sig')
    for relative in LESSON_OUTPUTS:
        name = Path(relative).name
        source = (game/LESSONS/name).read_text(encoding='utf-8-sig')
        path = output/relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(adapt_lessons(source, name), encoding='utf-8-sig')
    check_collisions(game, steps)
    return {'steps': len(steps), 'hints': len(hints)}


def keys(steps: dict[str, dict[str, object]]) -> list[str]:
    return [*UI, *(PREFIX + key for key in sorted(steps))]


def check_collisions(game: Path, steps: dict[str, dict[str, object]]) -> None:
    """Como gui_text.check_collisions: las claves no pueden repetir el hash de otra del juego ni entre sí."""
    from province_navigation import game_localization_hashes, murmur3
    taken = game_localization_hashes(game)
    own = [murmur3(k) for k in keys(steps)]
    clashes = [k for k, h in zip(keys(steps), own) if h in taken]
    if len(set(own)) != len(own) or clashes:
        raise ValueError(f'Colisión de hash en las claves del tutorial: {clashes}')


def contract(game: Path) -> dict[str, object]:
    hints = step_hints(game)
    return {'enabled': True, 'key': KEY, 'languages': list(OWN), 'steps': len(lesson_steps(game)),
            'hinted_steps': len(hints), 'guided_steps': len(STEPS), 'continue_without_mouse': sorted(NESTED_TOOLTIPS),
            'outputs': outputs()}
