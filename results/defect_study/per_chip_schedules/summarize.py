"""Rebuild the per-map choices and versioned yields from individual records.

No distance search or circuit construction. Python standard library only.
Usage: python summarize.py [PACKAGE_DIRECTORY]
"""
import collections
import copy
import csv
import json
import math
import sys
from pathlib import Path


def signature(r):
    return tuple(r['px']), tuple(r['pz'])


def certified(r):
    return (r.get('status') == 'exact' and not r.get('error') and
            (r.get('lb') or 0) >= 10 and r.get('witness_ok') is True and
            r.get('replay_ok') is True and r.get('lb') == r.get('ub'))


def period(s):
    return max(max(s[k]) - min(s[k]) + 3 for k in ('px', 'pz'))


def read_records(root):
    out = []
    for p in sorted((root / 'logs').glob('*.jsonl')):
        for line in p.read_text().splitlines():
            r = json.loads(line)
            if 'basis' in r:
                out.append(r)
    return out


def options(g, records):
    """Keep whole-chip pairs; half-chip results remain separate evidence."""
    pairs = collections.defaultdict(dict)
    for r in records:
        if r.get('map_id') != g['map_id'] or not certified(r):
            continue
        if r['dead_x'] != g['dead_x'] or r['dead_z'] != g['dead_z']:
            continue
        if r.get('tag', '').startswith('ctl_') or r.get('tag') == 'h_alt':
            continue
        if r.get('keep') and r['basis'] == 'Z':
            continue
        if r.get('shuffle') is not None:
            continue  # unshuffled certificates are available for credited choices
        reduced = bool(r.get('keep'))
        # A full Z certificate also applies to the retained Z observables.
        if r['basis'] == 'Z':
            pairs[(signature(r), False)]['Z'] = r
            pairs[(signature(r), True)]['Z'] = r
        elif r['basis'] == 'X':
            k = signature(r), reduced
            previous = pairs[k].get('X')
            if previous is None or r['record_id'] < previous['record_id']:
                pairs[k]['X'] = r
    queue = [signature(s) for s in g['queue']]
    good = []
    for (s, reduced), pair in pairs.items():
        if set(pair) != {'X', 'Z'}:
            continue
        # Prefer no cost, then the historical frozen queue rank. For sacrifice,
        # BEST8 is preferred before the alternative queue as in YIELD4.
        rank = queue.index(s) if s in queue else None
        best8 = s == ((5, 6, 1, 2, 3, 4), (3, 2, 4, 0, 1, 5))
        priority = (reduced, -1 if reduced and best8 else (rank if rank is not None else 1000), s)
        good.append((priority, s, reduced, pair, rank))
    return sorted(good, key=lambda x: x[0])


def choose(g, records, authors):
    base = {k: v for k, v in g.items() if k != 'queue'}
    rr = [r for r in records if r.get('map_id') == g['map_id']]
    best = ((5, 6, 1, 2, 3, 4), (3, 2, 4, 0, 1, 5))
    for b in 'XZ':
        original = [r for r in rr if signature(r) == best and r['basis'] == b and
                    r['dead_x'] == g['dead_x'] and r['dead_z'] == g['dead_z'] and not r.get('keep')]
        original = [r for r in original if r.get('status') == 'exact' and not r.get('error')]
        base[f'best8_whole_{b.lower()}'] = original[0]['lb'] if original else None
        base[f'best8_whole_{b.lower()}_record'] = original[0]['record_id'] if original else None
    candidates = options(g, records)
    if not candidates:
        base.update(outcome='not rescued', px=None, pz=None, timesteps_per_cycle=None,
                    fits_eight_timesteps=None, authors_index=None, our_queue_rank=None,
                    retained_logical_qubits=12, certified_x=None, certified_z=None,
                    x_record=None, z_record=None, keep=None, sacrificed=None)
    else:
        _, s, reduced, pair, rank = candidates[0]
        x, z = pair['X'], pair['Z']
        base.update(outcome='rescued with a cost' if reduced else 'rescued',
                    px=list(s[0]), pz=list(s[1]), timesteps_per_cycle=period(x),
                    fits_eight_timesteps=period(x) == 8,
                    authors_index=authors.get(s), our_queue_rank=rank,
                    retained_logical_qubits=len(x['keep']) if reduced else 12,
                    certified_x=x['lb'], certified_z=z['lb'],
                    x_record=x['record_id'], z_record=z['record_id'],
                    keep=x.get('keep'), sacrificed=x.get('sacrificed'))
    base['best8_already_passes_whole_chip'] = all((base[f'best8_whole_{b}'] or 0) >= 10 for b in 'xz')
    return base


def yield_formula(pass_by_m, junction_yield):
    pc = 1 - junction_yield ** 20
    data = junction_yield ** 288
    out = 0.0
    for m in range(145):
        if m in pass_by_m:
            p = pass_by_m[m]
        else:
            lo, hi = [k for k in pass_by_m if k < m], [k for k in pass_by_m if k > m]
            p = (pass_by_m[max(lo)] + pass_by_m[min(hi)]) / 2 if lo and hi else 0
        out += math.comb(144, m) * pc ** m * (1 - pc) ** (144 - m) * p
    return data * out


def measurement(manifest, choices):
    reach = {int(k): v for k, v in manifest['baseline_reach'].items() if int(k) in (0, 1, 2, 3, 4, 5, 6, 8, 10)}
    f = {int(k): v for k, v in manifest['rank_preserving_failure_share'].items()}
    counts = {m: collections.Counter(g['outcome'] for g in choices if g['m'] == m) for m in range(2, 7)}
    p, with_cost = dict(reach), dict(reach)
    for m in counts:
        n = sum(counts[m].values())
        p[m] += f[m] * counts[m]['rescued'] / n
        with_cost[m] += f[m] * (counts[m]['rescued'] + counts[m]['rescued with a cost']) / n
    corrected = dict(reach)
    for g in choices:
        if g['best8_already_passes_whole_chip']:
            corrected[g['m']] += 1 / 200
    return dict(counts=counts, pass_by_m=p,
                best8={str(y): yield_formula(reach, y) for y in (0.999, 0.9998)},
                best8_four_whole_chip_corrections={str(y): yield_formula(corrected, y) for y in (0.999, 0.9998)},
                per_chip={str(y): yield_formula(p, y) for y in (0.999, 0.9998)},
                per_chip_with_logical_cost={str(y): yield_formula(with_cost, y) for y in (0.999, 0.9998)})


def write_table(path, rows):
    with path.open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        for row in rows:
            w.writerow({k: json.dumps(v, separators=(',', ':')) if isinstance(v, (list, dict)) else v for k, v in row.items()})


def main(root):
    manifest = json.loads((root / 'manifest.json').read_text())
    records = read_records(root)
    authors = {signature(s): s['authors_index'] for s in manifest['schedules']}
    historical = [r for r in records if r.get('measurement') not in ('FENG_V1', 'FENG_V2')]
    v1_records = [r for r in records if r.get('measurement') != 'FENG_V2']
    old = [choose(g, historical, authors) for g in manifest['maps']]
    v1 = [choose(g, v1_records, authors) for g in manifest['maps']]
    final = [choose(g, records, authors) for g in manifest['maps']]
    for old_g, v1_g, final_g in zip(old, v1, final):
        final_g['historical_outcome'] = old_g['outcome']
        final_g['feng_v1_outcome'] = v1_g['outcome']
        final_g['credited_measurement'] = ('FENG_V2' if final_g['outcome'] != 'not rescued' and
                                          v1_g['outcome'] == 'not rescued' else
                                          'FENG_V1' if v1_g['outcome'] != 'not rescued' and
                                          old_g['outcome'] == 'not rescued' else
                                          'HISTORICAL' if old_g['outcome'] != 'not rescued' else None)
    for name, rows in (('choices_yield4', old), ('choices_feng_v1', v1), ('per_map', final)):
        (root / f'{name}.json').write_text(json.dumps(rows, indent=2) + '\n')
        write_table(root / f'{name}.csv', rows)
    measures = dict(historical_yield4=measurement(manifest, old))
    remaining = [g['map_id'] for g in final if g['m'] <= 4 and g['outcome'] == 'not rescued']
    for name, version, choices in (('feng_v1', 'FENG_V1', v1), ('feng_v2', 'FENG_V2', final)):
        new_records = [r for r in records if r.get('measurement') == version]
        new_target_records = [r for r in new_records if r.get('map_id') is not None]
        unresolved_now = [g['map_id'] for g in choices if g['m'] <= 4 and g['outcome'] == 'not rescued']
        measures[name] = measurement(manifest, choices)
        measures[name].update(
            status='NOT_MEASURED' if not new_target_records else 'PARTIAL' if unresolved_now else 'MEASURED',
            new_records_available=len(new_records), new_target_records_available=len(new_target_records),
            remaining_m2_to_m4=unresolved_now,
            note=('These values repeat the historical audit; no new measured yield. '
                  'New controls, if present, do not measure target rescues.' if not new_target_records else
                  'Separate versioned measurement from fetched engine records. Both bases must have exact '
                  'bounds >= 10 and saved Stim-replayed witnesses. Historical YIELD measurements are unchanged.'))
    projected = copy.deepcopy(old)
    assumptions = []
    for g in projected:
        if g['m'] <= 4 and g['outcome'] == 'not rescued':
            g['outcome'] = 'rescued'
            assumptions.append(g['map_id'])
    projection = measurement(manifest, projected)
    measures['conditional_full_m2_to_m4'] = dict(status='CONDITIONAL, NOT MEASURED',
                                                assumed_new_rescues=assumptions,
                                                pass_by_m=projection['pass_by_m'],
                                                per_chip=projection['per_chip'])
    (root / 'measurements.json').write_text(json.dumps(measures, indent=2) + '\n')
    yield_rows = []
    for name in ('historical_yield4', 'feng_v1', 'feng_v2', 'conditional_full_m2_to_m4'):
        item = measures[name]
        for y, value in item['per_chip'].items():
            yield_rows.append(dict(measurement=name, status=item.get('status', 'HISTORICAL'),
                                   junction_yield=y, chip_yield=value, percent=100 * value))
    write_table(root / 'yield_table.csv', yield_rows)
    stops = {'FENG_V1': {}, 'FENG_V2': {}}
    for path in sorted((root / 'logs').glob('*.jsonl')):
        for line in path.read_text().splitlines():
            r = json.loads(line)
            if r.get('measurement') in stops and r.get('tag') == 'summary':
                for item in r.get('map_stops', []):
                    stops[r['measurement']][item['map_id']] = item
    for name, version, before, after in (('feng_v1', 'FENG_V1', old, v1),
                                          ('feng_v2', 'FENG_V2', v1, final)):
        current_gap = []
        for before_g, after_g, final_g in zip(before, after, final):
            if before_g['m'] > 4 or before_g['outcome'] != 'not rescued':
                continue
            runs = [r for r in records if r.get('measurement') == version and
                    r.get('map_id') == before_g['map_id']]
            current_gap.append(dict(
                map_id=before_g['map_id'], m=before_g['m'], dead_x=before_g['dead_x'], dead_z=before_g['dead_z'],
                outcome=after_g['outcome'], authors_index=after_g['authors_index'],
                x_record=after_g['x_record'], z_record=after_g['z_record'],
                new_schedules_launched=sorted({r['authors_index'] for r in runs}),
                new_status_counts=dict(collections.Counter(r.get('status') for r in runs)),
                driver_stop=stops[version].get(before_g['map_id']),
                remaining_difference=(
                    'Closed by an exact whole-chip pair, with Stim replay, on a period-eight schedule.'
                    if after_g['outcome'] == 'rescued' else
                    'No new target record retrieved.' if not runs else
                    'No qualifying exact pair before the rerun deadline. Timeouts remain unresolved; '
                    'the full pool is not excluded.'),
                new_records=[{k: r.get(k) for k in ('record_id', 'authors_index', 'basis', 'status',
                                                  'lb', 'ub', 'limit', 'seconds', 'error')} for r in runs],
                measurement=version, feng_v2_outcome=final_g['outcome'],
                feng_v2_authors_index=final_g['authors_index'],
                feng_v2_x_record=final_g['x_record'], feng_v2_z_record=final_g['z_record']))
        (root / f'gap_{name}.json').write_text(json.dumps(current_gap, indent=2) + '\n')
        write_table(root / f'gap_{name}.csv', current_gap)
    unresolved = []
    for g in old:
        if g['m'] > 4 or g['outcome'] != 'not rescued':
            continue
        runs = [r for r in historical if r.get('map_id') == g['map_id'] and r.get('tag', '').startswith('alt_')]
        queues = {signature(s): i for i, s in enumerate(next(x for x in manifest['maps'] if x['map_id'] == g['map_id'])['queue'])}
        tried = sorted({queues[signature(r)] for r in runs})
        z_ok = any(certified(r) and r['basis'] == 'Z' for r in runs)
        unresolved.append(dict(map_id=g['map_id'], m=g['m'], dead_x=g['dead_x'], dead_z=g['dead_z'],
                               released_sample_index=g['released_sample_index'], ranks_tried=tried,
                               first_basis_certified=z_ok,
                               status_counts=dict(collections.Counter(r.get('status') for r in runs)),
                               reason=('X timed out after Z certified 10; 900 s per run and global deadline' if z_ok else
                                       'no completed qualifying Z; global deadline left queue ranks untried'),
                               records=[r['record_id'] for r in runs]))
    (root / 'unresolved_yield2.json').write_text(json.dumps(unresolved, indent=2) + '\n')
    write_table(root / 'unresolved_yield2.csv', unresolved)
    non8 = [dict(record_id=r['record_id'], map_id=r.get('map_id'), px=r['px'], pz=r['pz'],
                 timesteps_per_cycle=period(r), status=r.get('status'), lb=r.get('lb'), ub=r.get('ub'),
                 credited=False) for r in records if r.get('px') and period(r) != 8]
    write_table(root / 'non_eight_timestep_trials.csv', non8)
    print(json.dumps(measures, indent=2))
    print('historically unresolved YIELD2:', [g['map_id'] for g in unresolved])
    print('currently unresolved m2..4:', remaining)
    print('non-eight-step records:', len(non8))


if __name__ == '__main__':
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent)
