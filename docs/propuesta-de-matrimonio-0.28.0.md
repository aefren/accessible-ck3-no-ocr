# Propuesta de matrimonio recibida: todo lo que se ve (0.28.0 y 0.28.1)

Pedido del jugador (2 de enero de 2027, captura de «Arrange Betrothal»): «Hay que mejorar esta vista. Se debe mostrar al lector de pantalla todo lo que se ve.»

## Investigado

Comparada la captura con el registro de la sesión `e4d625f1` (mismas personas y mismas cifras), la hoja decía la carta, una frase con la pareja, el prestigio y las respuestas. Faltaba o estaba escondido:

- la opinión (+94, +25 y +36) y los iconos de los tres retratos;
- la dinastía de los hijos, la probabilidad de tenerlos y la consanguinidad, solo en Mayús+V;
- «No Congenital Traits», «This Marriage will not result in an Alliance» y el cambio de la relación entre casas.

Además, la frase de la pareja repetía los dos nombres y el aviso de Escape decía «Accept **o** Decline» en inglés.

## Orden de lectura

| Fila | Qué dice con los datos de la captura | Mayús+V |
| --- | --- | --- |
| `title` | «Arrange Betrothal» | |
| `letter` | la carta y la firma | relación del remitente contigo |
| `sender` | nombre, edad, relación, opinión +94 e iconos del retrato | relación completa, desglose de la opinión y cada icono |
| `left` | Murchad Briain, opinión +25 | lo mismo |
| `right` | Sophia ua Cheinnselaig, opinión +36 | lo mismo |
| `info` | matrimonio o compromiso (el icono de los anillos), sin repetir los nombres | |
| `children_house` o `matrilineal_desc` | la casa o la dinastía de los hijos | |
| `children_chance` | «Chance of children: Medium» | `GetChanceOfChildrenTooltip` |
| `inbreeding` | «Warning.» y el riesgo del 0.4% | |
| `traits_header` y `traits`, o `no_traits` | rasgos congénitos, o que no hay | `GetInheritanceInfo` |
| `alliances_header` y `alliances`, o `no_alliances` | cada aliado con su fuerza, o que no habrá alianza | `GetRatioDescription` |
| `house_relation` | la relación Briain-ua Cheinnselaig mejorará un +10% (Neutral) | |
| `prestige_left` y `prestige_right` | +200 y +100 de prestigio, una fila cada uno | el desglose |
| `accept` y `reject` | como antes, con Ctrl+Intro | |

La carta sigue siendo lo primero tras el título: lo decidió el jugador el 12 de octubre de 2026.

## Decisiones

- **Filas comunes.** `interaction_parts.marriage_details(info, shown)` tiene las filas que ya leía Concertar matrimonio (0.5.11). Las dos hojas usan el mismo tipo nativo, `vbox_marriage_interaction_marriage_details`, y ahora la misma función.
- **Retratos.** `proposal_parts.portrait` cuelga del personaje (`Scalar.context`, `lazy`) y usa los iconos de `courtier_item`, más el de personaje histórico. Los de amigo, rival o amante se oyen en la relación. La edad no está en la pantalla; el mod la dice en todas sus filas de personas.
- **Lados.** En esta ventana el actor es el remitente: `GetSecondaryActor` es el personaje de su lado y `GetSecondaryRecipient`, el tuyo. Al revés que en Concertar matrimonio.
- **Sin Intro en las personas.** La ficha se abriría debajo de este diálogo, sin que se oyera.
- **Cifras.** La fuerza militar (`|0`) y el prestigio (`|+0`) se cortan en vez de redondearse, también en Concertar matrimonio. Que `|+0` corte como `|0` es una deducción: el signo no debería cambiarlo.

## Sin lectura

Los iconos de los movimientos del ciclo dinástico de China en el retrato, igual que en las demás filas de personas.

Las otras propuestas recibidas (alianza, regalo, llamada a la guerra…) comparten la carta y siguen sin decir la opinión ni los iconos del retrato del remitente. `proposal_parts.portrait` sirve para ellas.

## Comprobaciones

**0.28.0, confirmada por el jugador** («Lo probé con éxito.»), sesión `535dc6e1`, con la misma propuesta de la captura. El registro tiene todas las filas en orden: «Petty King Murchad mac Donnchad of Munster, 56 years, Your Uncle and Friend, opinion +94, relative, landed», +25 y +36 en los novios, «Chance of children: Medium», «No Congenital Traits», «This Marriage will not result in an Alliance», «The house relation Briain-ua Cheinnselaig will improve by +10% (Neutral)», +200 y +100. Aceptar funcionó. Sin `console.cpp:1245`.

**Fallo encontrado en ese registro**: «there is a risk of their children being Inbred», sin el 0.4%, y tres «Data error in loc string 'MARRIAGE_INBREEDING_THEY'» en `error.log`. `GetInbreedingDesc` usa un texto que pide `MatchOffer` a la ventana, y dentro de la hoja no lo encuentra. Concertar matrimonio tenía el mismo fallo.

**0.28.1**: la frase se monta con `MatchOffer.GetInbreedingChance` (`interaction_parts.inbreeding`): «Warning. They are related and there is a 0.4% risk of their children being inbred». El valor es una fracción (`|%` multiplica por 100; `|%/` no) y se corta a un decimal. **Sin probar en partida.**

**Regla**: una función que devuelve un texto del juego puede perder una cifra sin que la fila enmudezca. Tras cada prueba, buscar «Data error in loc string» en `error.log`.

**Comprobado técnicamente** (0.28.1): pasan los módulos afectados, con cuatro pruebas nuevas, y `check_engine_api` da 0/0/0. Preparada con `dev_prepare.bat`, sin instalar: CK3 estaba abierto.

**Sin probar en partida**: una propuesta con rasgos congénitos o con alianza, y el aviso de Escape («Accept or Decline»).
