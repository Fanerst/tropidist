"""Independent standard-library audit of tables and saved certificate metadata.

This does not simulate circuits or independently prove the engine lower bounds.
Usage: python audit_metadata.py [PACKAGE_DIRECTORY]
"""
import collections
import copy
import json
import math
import sys
from pathlib import Path


def check_pair(g, index):
    assert g['outcome'] in ('rescued', 'rescued with a cost')
    assert len(set(g['px'])) == len(set(g['pz'])) == 6
    p = max(max(g[k]) - min(g[k]) for k in ('px', 'pz')) + 3
    assert p == g['timesteps_per_cycle'] == 8 and g['fits_eight_timesteps']
    for basis in 'XZ':
        r = index[g[basis.lower() + '_record']]
        assert r['basis'] == basis
        assert r['dead_x'] == g['dead_x'] and r['dead_z'] == g['dead_z']
        assert r['px'] == g['px'] and r['pz'] == g['pz']
        assert r.get('status') == 'exact' and not r.get('error')
        assert r['lb'] == r['ub'] == g['certified_' + basis.lower()] >= 10
        assert r.get('witness_ok') is True and r.get('replay_ok') is True
        assert len(r['faults']) == r['ub']
        if basis == 'X' and g['outcome'] == 'rescued with a cost':
            assert len(r['keep']) == g['retained_logical_qubits'] < 12


def main(root):
    rows = json.loads((root / 'per_map.json').read_text())
    manifest = json.loads((root / 'manifest.json').read_text())
    index = {}
    for p in (root / 'logs').glob('*.jsonl'):
        for line in p.read_text().splitlines():
            r = json.loads(line)
            if 'basis' in r:
                assert r['record_id'] not in index
                index[r['record_id']] = r
    assert len(rows) == len({r['map_id'] for r in rows}) == 101
    by_m = {m: collections.Counter(r['outcome'] for r in rows if r['m'] == m) for m in range(2, 7)}
    assert {m: sum(c.values()) for m, c in by_m.items()} == {2: 4, 3: 15, 4: 18, 5: 22, 6: 42}
    n_pairs = 0
    for g in rows:
        if g['outcome'] != 'not rescued':
            check_pair(g, index)
            n_pairs += 1
    controls = [r for r in index.values() if r.get('tag', '').startswith('ctl_')]
    assert controls
    for r in controls:
        expected = 9 if r['tag'] == 'ctl_fail_Z' else 10
        assert r['status'] == 'exact' and r['lb'] == r['ub'] == expected
        assert r['witness_ok'] and r['replay_ok']
    rejected = []
    valid = next(g for g in rows if g['outcome'] == 'rescued')
    for name, mutate in (
        ('wrong dead-check list', lambda g: g['dead_x'].append(999)),
        ('wrong period label', lambda g: g.update(timesteps_per_cycle=9)),
        ('wrong certified distance', lambda g: g.update(certified_x=9)),
        ('wrong schedule', lambda g: g['px'].__setitem__(0, g['px'][1])),
    ):
        bad = copy.deepcopy(valid)
        mutate(bad)
        try:
            check_pair(bad, index)
        except AssertionError:
            rejected.append(name)
        else:
            raise AssertionError('wrong control accepted: ' + name)
    bad_index = copy.deepcopy(index)
    bad_index[valid['x_record']]['status'] = 'timeout'
    try:
        check_pair(valid, bad_index)
    except AssertionError:
        rejected.append('timeout with unchanged saved bounds and witness')
    else:
        raise AssertionError('timeout control accepted')
    reach = {int(k): v for k, v in manifest['baseline_reach'].items()}
    failure_share = {int(k): v for k, v in manifest['rank_preserving_failure_share'].items()}
    cells = {m: reach[m] for m in (0, 1, 2, 3, 4, 5, 6, 8, 10)}
    for m, counts in by_m.items():
        cells[m] += failure_share[m] * counts['rescued'] / sum(counts.values())
    cells[7] = (cells[6] + cells[8]) / 2
    cells[9] = (cells[8] + cells[10]) / 2
    yields = {}
    for y in (0.999, 0.9998):
        live = y ** 20
        p = live ** 144
        total = 0
        for m in range(11):
            total += p * cells[m]
            p *= (144 - m) / (m + 1) * (1 - live) / live
        yields[str(y)] = y ** 288 * total
    measurements = json.loads((root / 'measurements.json').read_text())
    version = ('feng_v2' if measurements.get('feng_v2', {}).get('new_target_records_available')
               else 'feng_v1')
    expected = measurements[version]['per_chip']
    assert all(abs(yields[y] - expected[y]) < 1e-12 for y in yields)
    out = dict(status='PASS', target_maps=101, certificate_pairs=n_pairs,
               measurement=version,
               historical_control_records=sum(r.get('measurement') not in ('FENG_V1', 'FENG_V2') for r in controls),
               new_control_records=sum(r.get('measurement') == 'FENG_V1' for r in controls),
               feng_v2_control_records=sum(r.get('measurement') == 'FENG_V2' for r in controls),
               wrong_controls_rejected=rejected,
               independent_formula_yield=yields,
               limit='Metadata only. No new distance search or circuit replay executed by this audit.')
    (root / 'metadata_audit.json').write_text(json.dumps(out, indent=2) + '\n')
    print(json.dumps(out, indent=2))


if __name__ == '__main__':
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent)
