"""Pulsación → lectura de debug.log (incluye sondeo) → cola → retorno de la biblioteca de voz.

La pulsación se asocia por proximidad, no mide el inicio audible de la voz.
Desde 1.13.3 cada petición identifica su lectura. Para registros antiguos se
estima con el último bloque anterior a la salida dentro de la misma ventana.

Con --debug-log cuenta además los mensajes AAC, sus bytes y los rechazos de consola
(console.cpp:1245). Uso:

    python tools/latency_report.py <reader.jsonl> [--debug-log <debug.log>]
"""
from __future__ import annotations

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import json
import re
import sys
from pathlib import Path
from statistics import median

WINDOW = 3.0


def records(path: Path) -> list[dict]:
    result = []
    for line in path.read_text(encoding='utf-8', errors='replace').splitlines():
        try:
            result.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return result


def pairs(entries: list[dict]) -> list[dict]:
    """Una fila por pulsación con sus latencias en milisegundos (None si no hubo respuesta)."""
    keys = [r for r in entries if r.get('event') == 'key_input' and r.get('phase') == 'down'
            and not r.get('repeat') and 'input_perf' in r]
    chunks = [r for r in entries if r.get('event') == 'log_chunk' and 'read_perf' in r]
    speech = [r for r in entries if r.get('event') in ('prism_output', 'tolk_output') and 'perf' in r]
    keys.sort(key=lambda k: k['input_perf'])
    by_read = {c['read_perf']: c for c in chunks}
    reads = sorted(by_read)
    speech.sort(key=lambda s: s.get('prism_end', s.get('tolk_end', s['perf'])))
    times = [s.get('prism_end', s.get('tolk_end', s['perf'])) for s in speech]
    rows = []
    for index, key in enumerate(keys):
        start = key['input_perf']
        end = min(start + WINDOW, keys[index + 1]['input_perf'] if index + 1 < len(keys) else start + WINDOW)
        said = next((s for s in speech[bisect_left(times, start):bisect_left(times, end)]
                     if s.get('accepted', True) and s.get('queued_perf', start) >= start
                     and (s.get('read_perf') is None or s['read_perf'] >= start)), {})
        finish = said.get('prism_end', said.get('tolk_end', said.get('perf')))
        read = said.get('read_perf')
        if said and 'read_perf' not in said:
            pos = bisect_right(reads, finish) - 1
            if pos >= 0 and reads[pos] >= start:
                read = reads[pos]
        block = by_read.get(read, {})
        prepare = block.get('prepare_ms')
        decode = block.get('decode_ms')
        queued = said.get('queued_perf')
        call = said.get('prism_start', said.get('tolk_start'))
        processing = (queued - read) * 1000 - decode - (prepare or 0) if None not in (queued, read, decode) else None
        modifiers = '+'.join(name for name, down in (key.get('modifiers') or {}).items() if down)
        rows.append({'key': f"{modifiers}+{key['key']}" if modifiers else key['key'],
                     'input_perf': start, 'read_perf': read, 'end_perf': end,
                     'game_ms': (read - start) * 1000 if read is not None else None,
                     'companion_ms': (finish - read) * 1000 if read is not None else None,
                     'prepare_ms': prepare, 'decode_ms': decode,
                     'process_ms': max(0, processing) if processing is not None else None,
                     'queue_ms': (call - queued) * 1000 if call is not None and queued is not None else None,
                     'speech_ms': (finish - call) * 1000 if call is not None else None,
                     'total_ms': (finish - start) * 1000 if finish is not None else None,
                     'text': said.get('text', '')})
    return rows


def percentile(values: list[float], fraction: float) -> float:
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, int(round(fraction * (len(ordered) - 1))))]


STAGES = [('game_ms', 'Pulsación → lectura (incluye sondeo)'),
          ('companion_ms', 'Lectura → retorno de la biblioteca de voz'),
          ('prepare_ms', 'Preparación del bloque'), ('decode_ms', 'Decodificación'), ('process_ms', 'Procesamiento hasta encolar'),
          ('queue_ms', 'Espera en cola'), ('speech_ms', 'Llamada a la biblioteca de voz'),
          ('total_ms', 'Total hasta la biblioteca de voz')]


def summary(rows: list[dict]) -> list[str]:
    lines = []
    for field, label in STAGES:
        values = [r[field] for r in rows if r[field] is not None]
        if values:
            lines.append(f'{label}: {len(values)} medidas, mediana {median(values):.2f} ms, '
                         f'p90 {percentile(values, 0.9):.2f} ms, máximo {max(values):.2f} ms')
        else:
            lines.append(f'{label}: sin medidas')
    return lines


def transport_report(entries: list[dict], rows: list[dict], detail: bool = False) -> list[str]:
    """No contar como pérdida una tecla sin voz ni atribuir automáticamente un aviso a una tecla."""
    messages = [e for e in entries if e.get('event') == 'transport']
    start = next((e for e in entries if e.get('event') == 'start'), {})
    probe = start.get('window_probe')
    mode = {True: 'activa', False: 'inactiva', None: 'sin declarar'}[probe]
    if not messages and not start.get('transport_trace'):
        return [f'Sonda de ventanas AACZ1 {mode}. Sin traza AACTX1.'] if probe else []
    rejected = sum(e['count'] for e in entries if e.get('event') == 'console_rejected')
    invalid = sum(e.get('event') == 'transport_invalid' for e in entries)
    fresh = [m for m in messages if m['kind'] != 'retry']
    probes = [m for m in messages if m['protocol'] == 'AACZ1']
    waits = [m['wait_ticks'] for m in fresh if m['protocol'] != 'AACZ1']
    lines = [f"Campaña AACTX1: {len(fresh)} originales, {len(messages)-len(fresh)} reenvíos, "
             f"{rejected} rechazos de consola, {invalid} marcas inválidas.",
             f"Sonda de ventanas AACZ1 {mode}. Envíos: {len(probes)}. "
             f"Reenvíos incluidos: {sum(m['kind'] == 'retry' for m in probes)}.",
             f"Originales con otros buzones ocupados: {sum(len(m['pending']) > 1 for m in fresh)}."]
    if waits:
        lines.append(f"Espera de originales sin AACZ1 en pasos de GUI (módulo 128): mediana {median(waits):g}, "
                     f"p90 {percentile(waits, .9)}, máximo {max(waits)}.")
        lines.append(f"Preparados durante el enfriamiento: {sum(m['age_at_creation'] < 5 for m in fresh)}. "
                     f"Avisos y sondas de ventana: {sum(m['kind'] in ('notification', 'window_probe') for m in fresh)}.")
    starts = [row['input_perf'] for row in rows]
    announced = Counter(e.get('read_perf') for e in entries if e.get('event') in ('prism_output', 'tolk_output')
                        and e.get('accepted', True))
    by_time: dict[float, list[dict]] = defaultdict(list)
    for message in messages:
        by_time[message['read_perf']].append(message)
    # Comparar únicamente respuestas con una emisión identificable. La mera
    # presencia de un buzón de diagnóstico pendiente no implica que bloquee.
    responses = [r for r in rows if len(by_time.get(r['read_perf'], ())) == 1
                 and by_time[r['read_perf']][0]['protocol'] != 'AACZ1']
    if responses:
        latency = [row['total_ms'] for row in responses]
        lines.append(f"Campaña con envío único: {len(latency)} respuestas, mediana {median(latency):.2f} ms, "
                     f"p90 {percentile(latency, .9):.2f} ms, más de un segundo: {sum(t > 1000 for t in latency)}.")
        after_probe = {current['read_perf'] for previous, current in zip(messages, messages[1:])
                       if previous['protocol'] == 'AACZ1' and current['age_at_creation'] < 5
                       and current['kind'] != 'retry'}
        lines.append(f"Respuestas preparadas durante el enfriamiento posterior a AACZ1: "
                     f"{sum(row['read_perf'] in after_probe for row in responses)}.")
    lines.append(f"Bloques con varios envíos: {sum(len(group)>1 for group in by_time.values())}. "
                 f"Bloques sin salida de voz asociada: {sum(not announced[t] for t in by_time)}.")
    if detail:
        chunks = {e['read_perf']: e for e in entries if e.get('event') == 'log_chunk' and 'read_perf' in e}
        lines.append('La tecla anterior da contexto. Un aviso o reenvío puede ser independiente.')
        lines.append('Lectura, tecla previa aproximada, voz del bloque, protocolo, buzón, '
                     'generación/revisión, preparación→envío, espera, edad del emisor, buzones ocupados, '
                     'intervalo antes de consultar y coste de lectura en ms, posición final en debug.log')
        for t, group in sorted(by_time.items()):
            block = chunks.get(t, {})
            index = bisect_right(starts, t) - 1
            key = 'sin tecla próxima'
            if index >= 0 and t < rows[index]['end_perf']:
                key = f"{rows[index]['key']} +{(t - starts[index])*1000:.1f} ms"
            for m in group:
                lines.append(f"{t:.6f} {key} voz={announced[t]} {m['protocol']} {m['kind']} "
                             f"g{m['generation'] or '-'} r{m['revision'] or '-'} "
                             f"{m['made_tick']}→{m['sent_tick']} espera={m['wait_ticks']} "
                             f"edad={m['age_at_creation']}→{m['age_at_send']} "
                             f"ocupados={','.join(m['pending']) or '-'} "
                             f"intervalo={block.get('poll_gap_ms', '-')} lectura={block.get('read_ms', '-')} "
                             f"fin={block.get('end_offset', '-')}")
    return lines


def debug_stats(path: Path, entries: list[dict] | None = None) -> list[str]:
    data = path.read_bytes()
    lines = [line for line in data.split(b'\n') if b'Running console command: help help AAC' in line]
    rejected = data.count(b'console.cpp:1245')
    total = sum(len(line) for line in lines)
    average = total / len(lines) if lines else 0
    protocols: dict[str, int] = {}
    for line in lines:
        match = re.search(rb'help help (AAC[A-Z0-9]+)\|', line)
        if match:
            name = match.group(1).decode()
            protocols[name] = protocols.get(name, 0) + 1
    detail = ', '.join(f'{name} {count}' for name, count in sorted(protocols.items(), key=lambda p: -p[1]))
    result = [f'debug.log: {len(data)} bytes, {len(lines)} mensajes AAC ({total} bytes, media {average:.0f} por línea)',
              f'Rechazos de consola (console.cpp:1245): {rejected}', f'Por protocolo: {detail or "ninguno"}']
    start = next((r for r in entries or [] if r.get('event') == 'start' and r.get('transport_trace')), None)
    if start:
        prefix = rb'Running console command: help help (AAC[A-Z0-9]+)\|' + re.escape(start['session'].encode()) + rb'\|'
        commands = list(re.finditer(prefix, data))
        observed = Counter(r['protocol'] for r in entries if r.get('event') == 'transport')
        tagged: Counter[str] = Counter()
        for i, match in enumerate(commands):
            limit = commands[i+1].start() if i+1 < len(commands) else len(data)
            if data.find(b'|AAC_END| AACTX1=', match.end(), limit) >= 0:
                tagged[match[1].decode()] += 1
        if not commands:
            result.append('No se encontraron comandos de esta sesión en debug.log.')
        else:
            result.append(f'AACTX1 de esta sesión en debug.log: {sum(tagged.values())}. '
                          f'Solo en debug.log por protocolo: {dict(tagged - observed)}. '
                          f'Solo en reader.jsonl: {dict(observed - tagged)}.')
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('reader', type=Path)
    parser.add_argument('--debug-log', type=Path)
    parser.add_argument('--rows', action='store_true', help='Muestra cada pulsación.')
    parser.add_argument('--transport', action='store_true', help='Desglosa cada envío de campaña AACTX1.')
    args = parser.parse_args()
    # La consola de Windows usa cp1252 y no tiene «→».
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    entries = records(args.reader)
    rows = pairs(entries)
    print('Asociación temporal con la tecla. El registro no mide el inicio audible.')
    if any(e.get('event') in ('prism_output', 'tolk_output') and 'read_perf' not in e for e in entries):
        print('Sin identificador de lectura se estima con el último bloque anterior.')
    print(f'{len(rows)} pulsaciones con sello preciso')
    print(f"Sin salida asociada en la ventana temporal: {sum(r['total_ms'] is None for r in rows)} "
          "(incluye teclas sin anuncio previsto).")
    for line in summary(rows):
        print(line)
    transport = transport_report(entries, rows, args.transport)
    if args.transport and not transport:
        print('Sesión sin traza de campaña AACTX1.')
    for line in transport:
        print(line)
    if args.rows:
        print('Tecla, ' + ', '.join(field for field, _ in STAGES) + ', texto')
        for row in rows:
            cells = [f"{row[f]:7.2f}" if row[f] is not None else '     -' for f, _ in STAGES]
            print(f"{row['key']:>16} {' '.join(cells)}  {row['text'][:60]!r}")
    if args.debug_log:
        for line in debug_stats(args.debug_log, entries):
            print(line)


if __name__ == '__main__':
    main()
