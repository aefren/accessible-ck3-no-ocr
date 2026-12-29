# Pruebas pendientes en partida

Actualizada el 29 de diciembre de 2026, para 0.18.6. De la más fácil a la más difícil. Campaña de referencia: Irlanda, 1066.

## Lo primero

- **Cargar partida (0.18.6)**: la tecla Inicio en la lista. Fin ya está probado. Sirve sin cargar nada.

## Se puede hacer nada más cargar

1. **Ctrl+Inicio y Ctrl+Fin (0.18.2)**: en la ficha (F1). Deben funcionar igual que antes. Recorrer también F1 con las flechas durante un rato (0.18.3): falta saber si responden antes.
2. **Invitados de una actividad (0.16.0)**: planear una, «Gestionar invitados», elegir un invitado de honor. Se puede cancelar antes de empezar.
3. **Actividad donde ya estás (0.16.1)**: elegir ese lugar y leer «Destino».

## Necesita preparar algo

4. **Comandante (0.16.0)**: con un ejército reclutado, «Cambiar comandante»; Escape y luego Ctrl+Intro.
5. **Agentes de una conjura (0.16.0)**: iniciar una conjura con agentes y abrir un puesto vacío en F7.
6. **Evento de actividad (0.16.3)**: Intro sobre un protagonista y Escape para volver.
7. **Interacción que pide título, artefacto o tropas (0.15.0)**: elegir el objetivo en su ventana.
8. **Decisión que pide elegir (0.15.0)**: personaje, condado, rito u otro.

## Depende de la partida

9. **Sucesión (0.15.0)**: al morir el gobernante. Importante.
10. **Revocar título (0.15.0)**: necesita un vasallo con títulos y puede causar una guerra.
11. **Chantaje (0.15.0)**: necesita conocer un secreto.
12. **Puesto del consejo (0.15.0)**: desde las interacciones de un personaje.
13. **Añadir ley a un título (0.16.0 y 0.16.1)**: leer y Escape.
14. **Nombrar heredero (0.16.0)**: necesita autoridad absoluta de la corona.
15. **Jurisdicciones tributarias (0.16.0)**: necesita gobierno de clan.

## Ya probado

- **Medición de la vista (0.18.3)**: hecha en la sesión `c76aaca9`; resultados en [lectura-anticipada-sonda-0.18.3.md](lectura-anticipada-sonda-0.18.3.md).
- **Buscador (0.17.2 y 0.18.0)**: texto escrito, Mayús+V sobre rasgos, casas y dinastías, y dinastías con el mismo nombre (sesión `2713e58b`).
- **Buscador de personajes (0.18.1)**: tres líneas con Mayús+V, recuento, orden, Inicio y Fin y salto con Ctrl (sesión `2713e58b`). Ctrl+flecha fallaba a veces: corregido en 0.18.2, 42 de 43 pulsaciones (sesión `c6b42f47`), también en Súbditos.
- Buscador: recuento al elegir y quitar, Inicio y Fin, e Inicio a la capital fuera de él (0.17.3, sesión `03e0f19d`).
- Buscador: lista, fichas, orden, filtros, restablecer y búsqueda por texto (0.17.2, sesión `aa76df20`).
- Buscar vasallo desde el condado: lista, abrir la concesión y Escape de vuelta. Sin probar desde la vista del título.
- Conceder títulos: también enviar. El condado de Leinster pasó a un hijo, que quedó como vasallo (sesión `03e0f19d`).
- Crear un título: ducado de Meath desde Pistas, con su confirmación y el aviso de rango nuevo (sesión `03e0f19d`).
- Barra lateral: «En guerra» al principio; Ctrl+Intro quita a un fijado, también muerto.
- Vista de condado: cultura, rito, modificadores, opinión actual y desglose de un bien producido.
- Conceder un puesto de la corte: abrir, leer y Escape (sin elegir ni enviar).
- Historia del título y su Escape; planear y celebrar un festín; responder sus eventos.
- Resultado de una guerra y asedio.
- Desbloquear una ventaja de estilo de vida desde F1, con su confirmación (sesión `aa76df20`).

## Visto y sin explicar

- Ctrl+2 en F2: una vez tardó 7 s en hablar y otra no respondió (0.18.2, sesión `c6b42f47`).
- Una pulsación de Ctrl+Arriba perdida y otra que avanzó dos nombres, con el buscador lento (0.18.2, sesión `c6b42f47`).
- Dos Escape seguidos al abrir el buscador: el menú de pausa se abrió y tardó 11 s en hablar (0.18.1, sesión `2713e58b`).
- Menú de pausa, 17:46:19 UTC de la sesión `aa76df20`: el primer Intro sobre Configuración no hizo nada; el segundo, 18 segundos después, la abrió. Una sola vez.
- Deslizadores de sonido: «Sin cambio: límite del deslizador» sin estar en el límite al pulsar deprisa. Ya conocido ([configuracion-0.6.24.md](configuracion-0.6.24.md)).
- «Ventana del juego sin lectura» falso al cerrar con Escape la vista de un título abierta desde Pistas (18:14:02 UTC, sesión `03e0f19d`). Conocido desde 0.7.1, con causa probable y arreglo propuesto en [escape-propuestas-0.7.1.md](escape-propuestas-0.7.1.md).
