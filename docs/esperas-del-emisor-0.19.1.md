# Esperas del emisor: 0.19.1

Pedido del jugador (30/12/2026), tras medir el retardo de la sesión `d736b019`.

## Qué se midió

La compañera tarda 1,5 ms. El resto es CK3. En las flechas y Av/Re Pág la espera normal es de unos 50 ms, pero depende del tiempo desde el último mensaje:

| Tecla pulsada tras el último mensaje | Pulsaciones | Media |
|---|---|---|
| Menos de 0,1 s | 15 | 287 ms |
| De 0,1 a 0,2 s | 36 | 170 ms |
| De 0,2 a 0,6 s | 98 | unos 65 ms |
| De 0,6 a 0,9 s | 59 | unos 205 ms |
| Más de 0,9 s | 198 | unos 55 ms |

- **Justo después**: la pausa entre comandos. El diseño pedía 0,2 s, pero un paso del reloj dura unos 0,06 s y no 0,05. En 1011 comandos, la separación más corta fue de 0,278 s.
- **De 0,6 a 0,9 s**: la copia de seguridad del último mensaje salía a los 0,65 s y abría otra pausa. Las 406 copias de la sesión sobraron: CK3 no rechazó ningún comando y ninguna espera larga acabó gracias a una copia.

## Qué cambia

- **Pausa de 3 pasos en vez de 5** (`CONSOLE_READY`). Se calculan unos 0,17 s. Son siempre al menos dos pasos completos, es decir, cuatro fotogramas, también si CK3 va lento.
- **Copia a los 30 pasos en vez de 10** (`CONSOLE_RETRY`), unos 2 s. A cambio, un mensaje rechazado tardaría 2 s en oírse. Las sondas de desarrollo conservan su silencio de 10 pasos.
- **Títulos repetidos**: la categoría no se dice cuando su primer elemento empieza por ella («Permisos de caballero. Fija tus reglas»). La regla es de la compañera y vale para todas las hojas.
- **Motivo del candidato**: en Crear galardón, la fila dice «no disponible:» y el motivo del juego. Antes solo se oía con Mayús+V.

## Comprobaciones

Pasan `test_events.CampaignTransportTests`, `test_latency_report`, `test_view_probe`, `test_accolade_sheets`, `test_knights_sheet`, `test_translation`, `test_idle_cycles`, `test_expression_budget`, `test_sheet_engine`, `test_main_tab_sheets`, los de versión y los módulos de las hojas y avisos que comprueban la voz. `check_engine_api`: 0 ausentes, 0 de aridad y 0 sin uso nativo. No se pasaron la suite completa ni `tests/test-dev-install.ps1`.

## Resultado en partida (sesión `9e8092ff`, 30/12/2026)

Medido en el registro, con las dos sesiones completas y el mismo criterio. No es un experimento controlado: el jugador recorrió ventanas distintas, sobre todo la de condado.

| Flechas y Av/Re Pág | 0.19.0 (`d736b019`) | 0.19.1 (`9e8092ff`) |
|---|---|---|
| Pulsaciones | 442 | 685 |
| Media | 104 ms | 57 ms |
| Mediana | 53 ms | 46 ms |
| El 90 % tarda menos de | 248 ms | 95 ms |
| Máximo | 855 ms | 237 ms |
| Más de 150 ms | 96 (22 %) | 15 (2 %) |

| Tecla pulsada tras el último mensaje | 0.19.0 | 0.19.1 |
|---|---|---|
| Menos de 0,1 s | 292 ms | 119 ms |
| De 0,1 a 0,2 s | 170 ms | 59 ms |
| De 0,2 a 0,6 s | 74 ms | 51 ms |
| De 0,6 a 0,9 s | 204 ms | 50 ms |
| De 1,9 a 2 s, la copia nueva | 52 ms | 136 ms (15 pulsaciones) |

- **Sin rechazos**: 1179 comandos de campaña, 0 `console.cpp:1245` y 0 rescates del emisor. La separación más corta fue de 0,144 s. `CONSOLE_READY` se queda en 3.
- **La copia salió a los 1,99 s** de mediana. Las 199 sobraron.
- **Lo que sigue tardando** son las aperturas y los cierres de ventanas: hasta 1,5 s al cerrar un evento y unos 0,8 s con Escape desde Llamar a la guerra o Declarar la guerra. No lo causan las copias.
- **Títulos**: «Create Accolade» se dijo una sola vez. **Motivo del candidato en la fila**: sin comprobar en el juego, porque Fiachnae ya servía como caballero.
