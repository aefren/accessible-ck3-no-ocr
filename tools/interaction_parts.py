"""Piezas comunes de las ventanas de interacción de personaje (0.3.7).

Casi todas las interacciones (514 de 558) usan la ventana genérica
(character_interaction_confirmation_window) y las propias (matrimonio, declarar
guerra…) repiten sus piezas de interaction_templates.gui sobre el mismo contexto
CharacterInteractionConfirmationWindow: quién y a quién, respuesta, opciones,
coste, efectos y enviar (docs/evaluacion-acciones-2026-10-11.md). Este módulo
devuelve esas piezas como segmentos del motor; cada hoja las ordena.

Decisiones del jugador (12 de octubre de 2026): la respuesta («Aceptará»,
«Rechazará») es un elemento propio justo antes de «Enviar», con el motivo en
Mayús+V; enviar es Ctrl+Intro (el botón nativo cede Intro) y se anuncia en
curso («Enviando: …»), porque el juego aún puede pedir confirmación; las
opciones (usar anzuelo, gran boda…) se alternan con Intro.
"""
from __future__ import annotations

import character_list
from gui_expr import YES, has_items, signed, truncated, truncated_decimal, whole
from sheet_engine import Act, NestedRows, Rows, Scalar, Variant
from shortcut_diagnostics import join

W = 'CharacterInteractionConfirmationWindow'
PICKED = f'{W}.HasPickedCharacters'
EFFECTS = f'{W}.GetEffectsDescription'


def name(character: str) -> str:
    return f'{character}.GetUINameNoTooltip'


def optional(condition: str, text: str) -> str:
    return f"Select_CString({condition}, {text}, '')"


def prestige(character: str, value: str) -> str:
    """MARRIAGE_PRESTIGE_DESC_OUR y _THEIR («X consigue: +50 de prestigio»), montados con sus funciones.

    El valor es CFixedPoint con el formato nativo |+0: entero con signo, cortado como |0 (0.28.0; gui_expr.truncated).
    """
    return join([f"Select_CString({character}.IsLocalPlayer, 'Tú', {character}.GetShortUINameNoTooltip)",
                 f"Select_CString({character}.IsLocalPlayer, ' consigues: ', ' consigue: ')",
                 f"Select_CString(LessThan_CFixedPoint({value}, '(CFixedPoint)1'), '', '+')", truncated(value),
                 "' de prestigio'"])


# --- matrimonio: vbox_marriage_interaction_marriage_details (0.5.11; común a concertar y a la propuesta recibida, 0.28.0) ---
TRAIT = 'MatchmakerTraitInfo'
STRENGTH = 'GuiMilitaryStrength'


def marriage_prestige(key: str, character: str, value: str, description: str, shown: str) -> Scalar:
    """«Tú consigues: +50 de prestigio»; Mayús+V: el desglose (MARRIAGE_PRESTIGE_TOOLTIP_OUR y _THEIR)."""
    return Scalar(key, prestige(character, value), f'And({shown}, {character}.IsValid)', detail=description, lazy=True)


def house_relation(info: str) -> str:
    """MARRIAGE_IMPACT_ON_HOUSE_RELATION montada con sus funciones.

    Con Localize falla dentro de la hoja (run del 20 de octubre: «La relación de casa - mejorará un ().» y error de
    localización). El juego da el cambio con el formato |=+^%: se acepta tanto 0,10 como 10 (por encima de 1 se toma como
    porcentaje ya hecho).
    """
    change = f'{info}.GetHouseRelationChange'
    hundredfold = f"Multiply_CFixedPoint({change}, '(CFixedPoint)100')"
    percent = f"Select_CString(GreaterThan_CFixedPoint({change}, '(CFixedPoint)1'), {whole(change)}, {whole(hundredfold)})"
    return join(["'La relación de casa '", f'{info}.GetSecondaryActorHouse.GetName', "'-'",
                 f'{info}.GetSecondaryRecipientHouse.GetName', "' mejorará un +'", percent, "'% ('",
                 f'{info}.GetNewHouseRelationLevel.GetName', "')'"])


def inbreeding(offer: str) -> str:
    """MATCH_OFFER_INBREEDING_WARNING con MARRIAGE_INBREEDING_THEY, montada con su función (0.28.1).

    GetInbreedingDesc pide MatchOffer a la ventana y dentro de la hoja no lo encuentra: se oía «hay un riesgo de que…» sin la
    cifra, con un «Data error in loc string» (sesión 535dc6e1). La probabilidad es una fracción con el formato |%^1.
    """
    chance = truncated_decimal(f"Multiply_CFixedPoint({offer}.GetInbreedingChance, '(CFixedPoint)100')")
    return join(["'Advertencia. Están emparentados y hay una probabilidad del '", chance, "'% de que sus hijos sean consanguíneos'"])


def marriage_details(info: str, shown: str, person: bool = False) -> tuple:
    """Hijos, consanguinidad, rasgos congénitos, alianzas y relación entre casas, en el orden de la ventana.

    «info» es el MarriageInfo de la ventana y «shown» la condición de que haya pareja. «person»: Intro sobre un aliado
    abre su ficha (solo en la hoja que puede ceder el foco a F1).
    """
    offer = f'{info}.GetBaseOffer'
    matrilineal = f'{info}.GetMatrilinealDesc'
    plain = f"EqualTo_string({matrilineal}, '')"
    fertile = f'Not({offer}.IsSameSex)'
    traits = f'{offer}.HasInheritableTraits'
    allies = f'{info}.HasAlliances'

    def child(key: str, text: str, condition: str, detail: str = "''") -> Scalar:
        return Scalar(key, text, f'And({shown}, {condition})', detail, lazy=True)
    return (
        child('children_house', f'{offer}.GetChildrensHouse', f'And({plain}, {fertile})'),
        child('matrilineal_desc', matrilineal, f'And(Not({plain}), {fertile})'),
        child('children_chance', f'{offer}.GetChanceOfChildrenDesc', YES, f'{offer}.GetChanceOfChildrenTooltip'),
        child('inbreeding', inbreeding(offer), f'{offer}.HasInbreedingRisk'),
        child('traits_header', "Localize('INHERITABLE_TRAITS')", f'And({fertile}, {traits})'),
        Rows('traits', f'{offer}.GetInheritableTraitItems',
             join(['Trait.GetNameNoTooltipWithDefault(Character.Self)',
                   optional(f'And({TRAIT}.IsGuaranteed, Not({TRAIT}.CanUpgrade))', "', garantizado'"),
                   optional(f'{TRAIT}.CanUpgrade', "', puede mejorar'")]),
             f'{TRAIT}.GetInheritanceInfo', context=(f'{TRAIT}.GetTrait', f'{TRAIT}.GetCharacter'),
             available=f'And({shown}, And({fertile}, {traits}))'),
        child('no_traits', "Localize('NO_INHERITABLE_TRAITS')", f'And({fertile}, Not({traits}))'),
        child('alliances_header', "'Alianzas'", allies),
        # strength_balance: fuerza total con |0 (cortada) y comparación; su tooltip es GetRatioDescription.
        Rows('alliances', f'{info}.GetAllianceItems',
             join([name('Character'), optional(f'{STRENGTH}.ShouldShow', join(
                 ["', '", truncated(f'{STRENGTH}.GetTargetTotal'), "' '", f'{STRENGTH}.GetRatioName']))]),
             optional(f'{STRENGTH}.ShouldShow', f'{STRENGTH}.GetRatioDescription'),
             context=('AllianceInfo.GetCharacter', 'AllianceInfo.GetMilitaryInfo'), person=person,
             available=f'And({shown}, {allies})'),
        child('no_alliances', "Localize('MATCH_OFFER_NO_ALLIANCES')", f'Not({allies})'),
        child('house_relation', house_relation(info), f'{info}.HasHouseRelationChange'),
    )


def heading(window: str = W) -> Scalar:
    """«Pedir alianza, a Ragnar». Mayús+V: descripción de la interacción."""
    actor = f'{window}.GetPuppetOrActor'
    recipient = f'{window}.GetRecipient'
    text = join([f'{window}.GetSendName',
                 optional(f'Not({actor}.IsLocalPlayer)', join(["', de '", name(actor)])),
                 # Runs 7cfbfa4b y 3a16f2cf: en el matrimonio, mientras se elige, el destinatario no es válido y
                 # su nombre es solo una marca de formato («…, a.»).
                 optional(f"And(Not({window}.IsActorRecipientSame), {recipient}.IsValid)",
                          join(["', a '", name(recipient)]))])
    detail = (f'Select_CString({window}.HasInteractionDescription, {window}.GetInteractionDescription, '
              f'{window}.GetInteractionTooltip)')
    return Scalar('heading', text, detail=detail)


def chosen() -> tuple[Scalar, ...]:
    """Los personajes elegidos (educar a un niño, casar a dos…) y cambiarlos con Intro."""
    secondary_actor = f'{W}.GetSecondaryActor'
    secondary_recipient = f'{W}.GetSecondaryRecipient'
    change_actor = Act(f'{W}.OnChangeOrRevertActorCharacter', said="'Elige de nuevo.'")
    change_recipient = Act(f'{W}.OnChangeOrRevertRecipientCharacter', said="'Elige de nuevo.'")
    return (
        Scalar('secondary_actor', join([f'{W}.GetActorSecondaryLabel', "': '", name(secondary_actor),
                                        optional(f'Or({W}.CanChangeActorCharacter, {W}.CanRevertActorCharacter)',
                                                 "'. Intro: cambiar'")]),
               f'And({PICKED}, {secondary_actor}.IsValid)', action=change_actor),
        Scalar('secondary_recipient', join([f'{W}.GetRecipientSecondaryLabel', "': '", name(secondary_recipient),
                                            optional(f'Or({W}.CanChangeRecipientCharacter, {W}.CanRevertRecipientCharacter)',
                                                     "'. Intro: cambiar'")]),
               f'And({PICKED}, And({W}.ShouldShowSecondaryRecipient, {secondary_recipient}.IsValid))',
               action=change_recipient),
    )


def candidates(model: str, picked: str = PICKED, extra: str | None = None, more: str | None = None) -> tuple[Scalar, Rows]:
    """Indicación del juego («Elige a quién…») y lista de personajes; Intro elige (como el clic en la fila)."""
    choose = Act("CharacterListItem.OnClick('character')", enabled='CharacterListItem.IsSelectable',
                 reason='CharacterListItem.GetUnselectableReason', said=join(["'Elegido: '", name('Character')]))
    return (Scalar('prompt', f'{W}.GetPrompt', f"And(Not({picked}), Not(EqualTo_string({W}.GetPrompt, '')))"),
            character_list.candidates('candidates', model, extra=extra, more=more, action=choose,
                                      available=f'Not({picked})'))


# --- título, artefacto, hombres de armas y distrito (0.15.0) ---
TI = 'InteractionTitleItem'
NO_TARGET = "Localize('CHARACTER_INTERACTION_NO_TARGET_SELECTED')"
# En la guerra santa el selector de título solo se ve tras elegir personaje (interaction_confirmation.gui).
TITLE_SHOWN = f'And({W}.UsesTitleTarget, Or(Not(IsInciteHolyWar), {PICKED}))'


def closes(kind: str) -> str:
    """Cierra la lista nativa de un objetivo. La ventana usa Toggle; el mod no la abre, así que solo borra la variable:
    con ella puesta el juego oculta los efectos y sus pestañas."""
    return f"GetVariableSystem.Clear( 'character_interaction_change_{kind}' )"


def title_rows(key: str, available: str = YES, extra: str = "''", then: tuple[str, ...] = ()) -> Rows:
    """Los títulos de la interacción (vbox_list_interaction_title_selection): nombre, elegido y sus iconos.

    Intro hace el clic y relee la fila: según la interacción elige uno o suma y quita varios, y solo el juego lo sabe.
    """
    marks = join([
        optional(f'{TI}.IsSelected', "', elegido'"), optional(f'Not({TI}.IsSelectable)', "', no disponible'"),
        "Select_CString(GetPlayer.HasPressedClaimOnTitle( Title.Self ), ', tienes un derecho reivindicado', "
        "Select_CString(GetPlayer.HasClaimOnTitle( Title.Self ), ', tienes un derecho sin reivindicar', ''))",
        optional('Title.HasLeasedOutVassal', "', con posesiones arrendadas'"),
        optional('And(Title.HasTradeMarketCapital, Title.IsLanded)', "', capital de un mercado'"), extra])
    return Rows(key, f'{W}.GetTitles', join(['Title.GetNameNoTooltip', marks]), f'{TI}.GetTooltip', context=f'{TI}.GetTitle',
                available=available,
                action=Act(f'{TI}.OnClick', then=then, enabled=f'{TI}.IsSelectable', reason=f'{TI}.GetTooltip'))


def target(kind: str, uses: str, has: str, chosen_text: str, label: str, rows: Rows) -> tuple:
    """El objetivo elegido (o que falta), el rótulo de la lista y la lista; Intro sobre una fila lo elige."""
    # «lazy»: el nombre del elegido solo se evalúa cuando existe (nulo sin elección).
    return (Scalar(f'target_{kind}', chosen_text, f'And({uses}, {has})', lazy=True),
            Scalar(f'target_{kind}_none', NO_TARGET, f'And({uses}, Not({has}))'),
            Scalar(f'target_{kind}_label', label, f'And({uses}, {has_items(rows.datamodel)})'), rows)


def object_rows(key: str, model: str, kind: str, name_: str, text: str, uses: str, select: str, chosen: str | None) -> Rows:
    """Filas de un objetivo que se elige con SetSelected…(objeto) y cierra su lista."""
    state = optional(f'ObjectsEqual( {W}.{chosen}, {name_}.Self )', "', elegido'") if chosen else "''"
    return Rows(key, f'{W}.{model}', join([text, state]), available=uses,
                action=Act(f'{W}.{select}( {name_}.Self )', then=(closes(kind),), said=join(["'Elegido: '", text])))


def targets() -> tuple:
    """Título, artefacto, hombres de armas y distrito: el elegido y la lista para elegir otro (0.15.0)."""
    district = join(['District.GetType.GetName', "' en '", 'District.GetHolding.GetName'])
    picked_district = f'{W}.GetSelectedDistrict'
    # Los títulos sin crear o sin titular solo los marca esta ventana (blockoverride extra_title_items).
    holder = optional('Not(Title.HasHolder)', "Concatenate(', ', Select_CString(Title.HasClericalRegion, "
                      "Localize('TV_NO_HOLDER'), Localize('TV_NOT_CREATED')))")
    return (
        *target('title', TITLE_SHOWN, f'{W}.GetSelectedTitle.IsValid',
                join(["'Título elegido: '", f'{W}.GetSelectedTitle.GetNameNoTooltip']),
                "'Títulos que puedes elegir. Intro: elegir'",
                title_rows('titles', TITLE_SHOWN, holder, (closes('title'),))),
        *target('artifact', f'{W}.UsesArtifactTarget', f'{W}.HasSelectedArtifact',
                join(["'Artefacto elegido: '", f'{W}.GetSelectedArtifact.GetNameNoTooltip']),
                "'Artefactos que puedes elegir. Intro: elegir'",
                object_rows('artifacts', 'GetArtifacts', 'artifact', 'Artifact',
                            join(['Artifact.GetNameNoTooltip', "', '", 'Artifact.GetRarityAndSlotType']),
                            f'{W}.UsesArtifactTarget', 'SetSelectedArtifact', 'GetSelectedArtifact')),
        # La ventana no marca los hombres de armas elegidos en la lista (sin «down»): se oyen en su dato.
        *target('maa', f'{W}.UsesMaaTarget', f'{W}.HasSelectedMaa',
                join(["'Hombres de armas elegidos: '", f'{W}.GetSelectedMaa.GetName']),
                "'Hombres de armas que puedes elegir. Intro: elegir'",
                object_rows('maa', 'GetMaa', 'maa', 'Regiment', 'Regiment.GetName', f'{W}.UsesMaaTarget', 'SetSelectedMaa', None)),
        *target('district', f'{W}.UsesDistrictTarget', f'{W}.HasSelectedDistrict',
                join(["'Distrito elegido: '", f'{picked_district}.GetType.GetName', "' en '", f'{picked_district}.GetHolding.GetName']),
                "'Distritos que puedes elegir. Intro: elegir'",
                object_rows('districts', 'GetDistricts', 'district', 'District', district,
                            f'{W}.UsesDistrictTarget', 'SetSelectedDistrict', 'GetSelectedDistrict')),
    )


# --- monopolio comercial (1.21.2: vbox_trade_monopoly_picker, p. ej. romper un monopolio comercial de las repúblicas) ---
TM = 'TradeMonopoly'


def monopoly_text(prefix: str) -> tuple[tuple[str, str], ...]:
    """(condición, texto) de un monopolio según su cobertura y su dueño, como vbox_interaction_trade_monopoly_info.

    Cada dato solo existe en su caso (la categoría en uno incompleto, el dueño en su tipo): un texto por combinación,
    porque Select_CString no cortocircuita.
    """
    name = f"Select_CString(StringIsEmpty({prefix}.GetName), '', Concatenate({prefix}.GetName, '. '))"
    market = join(["'Mercado: '", f'{prefix}.GetTradeMarket.GetNameNoTooltip'])
    coverages = ((f'{prefix}.IsComplete', "Localize('game_concept_complete_monopoly')"),
                 (f'Not({prefix}.IsComplete)', join(["'Cubre '", f'{prefix}.GetTradeGoodCategoryType.GetName'])))
    owners = ((f'{prefix}.HasOwningCharacter', f'{prefix}.GetOwningCharacter.GetUINameNoTooltip'),
              (f'{prefix}.HasOwningTitle', f'{prefix}.GetOwningTitle.GetNameNoTooltip'),
              (f'{prefix}.HasOwningConfederation', f'{prefix}.GetOwningConfederation.GetName'),
              (f'Nor3({prefix}.HasOwningCharacter, {prefix}.HasOwningTitle, {prefix}.HasOwningConfederation)', None))
    result = []
    for cover, cover_text in coverages:
        for owner, owner_text in owners:
            tail = ["'. Dueño: '", owner_text] if owner_text else []
            result.append((f'And({cover}, {owner})', join([name, market, "'. '", cover_text, *tail])))
    return tuple(result)


def monopoly() -> tuple:
    """El monopolio elegido y la lista para elegir otro (Intro, como el clic: SetSelectedTradeMonopoly y cierra la lista)."""
    uses = f'{W}.UsesTradeMonopolyTarget'
    has = f'{W}.HasSelectedTradeMonopoly'
    # La condición de una fila se evalúa siempre (cursor y contenedor lazy), en todas las interacciones: no puede leer el
    # monopolio elegido, nulo sin elección. Por eso una sola fila con HasSelectedTradeMonopoly y, dentro (lazy), solo el
    # nombre y el mercado, que todo monopolio tiene; cobertura y dueño se oyen en su fila de la lista («, elegido»).
    selected = f'{W}.GetSelectedTradeMonopoly'
    chosen = [Scalar('target_monopoly', join(["'Monopolio elegido: '",
                                              f"Select_CString(StringIsEmpty({selected}.GetName), '', Concatenate({selected}.GetName, '. '))",
                                              "'Mercado: '", f'{selected}.GetTradeMarket.GetNameNoTooltip']),
                     f'And({uses}, {has})', lazy=True)]
    none = Scalar('target_monopoly_none', "Localize('CHARACTER_INTERACTION_NO_TARGET_SELECTED')", f'And({uses}, Not({has}))')
    pick = Act(f'{W}.SetSelectedTradeMonopoly( {TM}.Self )',
               then=("GetVariableSystem.Clear( 'character_interaction_change_trade_monopoly' )",),
               said=join(["'Elegido: '", f'{TM}.GetTradeMarket.GetNameNoTooltip']))
    picked = f"Select_CString(ObjectsEqual({W}.GetSelectedTradeMonopoly, {TM}.Self), ', elegido', '')"
    rows = Rows('monopolies', f'{W}.GetTradeMonopolies', "''", available=uses, lazy=True,
                variants=tuple(Variant(condition, join([text, picked]), action=pick)
                               for condition, text in monopoly_text(TM)))
    label = Scalar('monopolies_label', "'Monopolios que puedes elegir. Intro: elegir'", uses)
    return (*chosen, none, label, rows)


def scheme() -> Scalar:
    return Scalar('scheme', "'Detalles de la conjura: lectura pendiente'",
                  f'And({W}.ShouldShowScheme, Not({W}.IsActorRecipientSame))')


# --- efectos ---
def tabs(effects: str = EFFECTS) -> str:
    return f'And({effects}.IsMaybeAnswer, {effects}.HasRejectionEffect)'


def tab_label(effects: str = EFFECTS) -> str:
    return (f"Select_CString({effects}.IsShowingOnAcceptEffects, Localize('INTERACTION_SHOW_ACCEPT_EFFECTS'), "
            f"Select_CString({effects}.IsShowingRecipientDeclineEffect, Localize('INTERACTION_SHOW_DECLINE_EFFECTS'), "
            f"Localize('INTERACTION_SHOW_INTERMEDIARY_DECLINE_EFFECTS')))")


def tab_keys(effects: str = EFFECTS) -> str:
    """Ctrl+1…3 son las pestañas nativas (shortcut tab_1…tab_3 en vbox_character_interaction_effects)."""
    return join(["'Ctrl+1: '", "Localize('INTERACTION_SHOW_ACCEPT_EFFECTS')",
                 optional(f'{effects}.IsIntermediaryVisible',
                          join(["'. Ctrl+2: '", "Localize('INTERACTION_SHOW_INTERMEDIARY_DECLINE_EFFECTS')"])),
                 "'. Ctrl+3: '", "Localize('INTERACTION_SHOW_DECLINE_EFFECTS')"])


TABS = tabs()
TAB_LABEL = tab_label()
TAB_KEYS = tab_keys()


def on(character: str, effect: str) -> str:
    """«Sobre ti: …» o «Sobre Ragnar: …»."""
    return join(["'Sobre '", f"Select_CString({character}.IsLocalPlayer, 'ti', {name(character)})", "': '", effect])


def effects(shown: str = PICKED, effects: str = EFFECTS) -> tuple:
    """Pestaña de efectos (si la hay), efectos sobre cada participante y sobre otros.

    0.3.9: «effects» es la descripción de efectos de la ventana (la de una propuesta recibida
    es CharacterInteractionNotificationWindow.GetEffectsDescription, del mismo tipo).
    """
    displayed = f'{effects}.GetDisplayedEffects'
    main = f'{displayed}.GetMainEffect'
    ready = f'And({shown}, {displayed}.HasAnyEffects)'
    return (
        Scalar('effects_tab', join(["'Efectos: '", tab_label(effects)]), f'And({ready}, {tabs(effects)})',
               detail=tab_keys(effects)),
        Scalar('effects_actor', on(f'{effects}.GetActor', f'{main}.GetActorEffect'), f'And({ready}, {displayed}.HasActorEffects)'),
        Scalar('effects_recipient', on(f'{effects}.GetRecipient', f'{main}.GetRecipientEffect'),
               f'And({ready}, {displayed}.HasRecipientEffects)'),
        Scalar('effects_intermediary', on(f'{effects}.GetIntermediary', f'{main}.GetIntermediaryEffect'),
               f'And({ready}, {displayed}.HasIntermediaryEffects)'),
        # El personaje de cada efecto puede faltar (listas): no se lee su nombre (errores de script).
        Rows('effects_others', f'{main}.GetOtherEffects', 'InteractionOtherEffect.GetEffect', available=ready),
    )


def effects_simple(shown: str = YES, extra: str | None = None, effects: str = EFFECTS) -> tuple[Scalar, ...]:
    """0.15.0: vbox_character_interaction_effects_simple (revocar y conceder títulos): un texto por pestaña.

    «extra» es lo que la ventana añade a los efectos al aceptar (a quién se transfiere cada vasallo).
    """
    accept, veto = f'{effects}.IsShowingOnAcceptEffects', f'{effects}.IsShowingIntermediaryDeclineEffect'
    decline = f'{effects}.IsShowingRecipientDeclineEffect'
    rows = [('accept', accept, f'{effects}.GetAcceptEffectDescription'),
            ('veto', veto, f'{effects}.GetIntermediaryRejectionEffectDescription'),
            ('decline', decline, f'{effects}.GetRejectionEffectDescription')]
    if extra:
        rows.insert(1, ('extra', accept, extra))
    return (Scalar('effects_tab', join(["'Efectos: '", tab_label(effects)]), f'And({shown}, {tabs(effects)})',
                   detail=tab_keys(effects)),
            *(Scalar(f'effects_{key}', text, f"And(And({shown}, {condition}), Not(EqualTo_string({text}, '')))")
              for key, condition, text in rows))


def effects_jump(effects: str = EFFECTS) -> tuple[str, str]:
    """Ctrl+1…3 cambian los efectos mostrados: el cursor va a la pestaña y la lee.

    0.15.0: sin pestañas vale lo mismo que «al aceptar». Elegir un título las crea y quitarlo las retira; con '' el
    segundo caso se llevaba el cursor de la lista a una pestaña que ya no existe.
    """
    return (f"Select_CString({tabs(effects)}, {tab_label(effects)}, Localize('INTERACTION_SHOW_ACCEPT_EFFECTS'))",
            "'effects_tab'")


# --- opciones, respuesta, coste y enviar ---
OPTION = 'OptionItem'


def options(shown: str = YES, also: tuple[str, ...] = ()) -> NestedRows:
    """«Usar anzuelo, activada»; Intro la alterna (o elige, si son exclusivas) o dice el motivo.

    0.4.1: «also» son los onclick que la ventana añade a la casilla (declarar guerra:
    ToggleHookCheckbox en el blockoverride checkbox_on_click).
    """
    exclusive = f'{W}.HasExclusiveOptions'
    state = f"Select_CString({OPTION}.HasOption, Select_CString({exclusive}, ', elegida', ', activada'), " \
            f"Select_CString({exclusive}, '', ', desactivada'))"
    toggle = Act(f'{OPTION}.OnClick', then=also,
                 enabled=f'And({OPTION}.IsValid, And({OPTION}.CanBeChanged, Or(Not({exclusive}), Not({OPTION}.HasOption))))',
                 reason=f'{OPTION}.GetTooltip',
                 said=join([f"Select_CString({exclusive}, 'Elegida: ', Select_CString({OPTION}.HasOption, 'Desactivada: ', 'Activada: '))",
                            f'{OPTION}.GetName']))
    return NestedRows('options', f'{W}.GetOptionItems', join([f'{OPTION}.GetName', state]), None,
                      detail=f'{OPTION}.GetTooltip', visible=f'{OPTION}.IsShown', action=toggle, numbered=False,
                      available=shown)


def answer(window: str = W) -> Scalar:
    """«Aceptará, puntuación +12». Mayús+V: el motivo (desglose) y lo que pasa si rechaza."""
    score = (f'And(Not({window}.IsForcedToAccept), And(Not({window}.IsAiMaybe), Not({window}.GetRecipient.IsPlayer)))')
    text = join([f"Select_CString({window}.IsForcedToAccept, Localize('ANSWER_REASON_AUTO_ACCEPT'), {window}.GetAnswer)",
                 optional(score, join(["', puntuación '", signed(f'{window}.GetAnswerScore')]))])
    detail = join([f'{window}.GetAnswerReason',
                   optional(f'{window}.HasOnDeclineSummary', join(["'. '", f'{window}.GetOnDeclineSummary']))])
    return Scalar('answer', text, f'{window}.ShouldShowAnswer', detail=detail)


def cost(window: str = W) -> Scalar:
    return Scalar('cost', join(["Localize('INTERACTION_COST')", "' '", f'{window}.GetCostDescription']), f'{window}.HasCost',
                  detail=f'{window}.GetCostTooltip')


def send(label: str = f'{W}.GetSendName', shown: str = YES, enabled: str = f'{W}.CanSend',
         reason: str = f'{W}.GetCanSendDescription') -> Scalar:
    """«Pedir alianza: Ctrl+Intro» o «… No disponible: motivo».

    0.4.2: «enabled» y «reason» son los del botón nativo (llamar a la guerra e intervenir usan
    CanSendOffer y GetSendOfferTooltip de su propia ventana).
    """
    text = (f"Select_CString({enabled}, {join([label, chr(39) + ': Ctrl+Intro' + chr(39)])}, "
            f"{join([label, chr(39) + '. No disponible: ' + chr(39), reason])})")
    return Scalar('send', text, shown, detail=reason)


def send_act(action: str = f'{W}.Send', label: str = f'{W}.GetSendName', enabled: str = f'{W}.CanSend',
             reason: str = f'{W}.GetCanSendDescription') -> Act:
    """Ctrl+Intro desde cualquier elemento: en curso, porque el juego aún puede pedir confirmar."""
    return Act(action, enabled=enabled, reason=reason, said=join(["'Enviando: '", label]))
