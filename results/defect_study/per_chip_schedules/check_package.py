"""Independent exact witness, rank, schedule and yield audit.

This checker does not import the search driver, summary script or cdist.replay.
It propagates binary Pauli frames exactly through the circuit and checks the
record parities. It verifies witnesses, not distance lower bounds.
Run circuit checks only on a compute node with chip and chip_shares importable.
Usage: python check_package.py PACKAGE OUTPUT_JSON
"""
import collections
import copy
import json
import random
import sys
from pathlib import Path


def schedule_key(s):
    return tuple(s['px']), tuple(s['pz'])


def check_schedule(px, pz):
    assert len(px) == len(pz) == 6
    assert len(set(px)) == len(set(pz)) == 6
    assert all(isinstance(t, int) and 0 <= t < 7 for t in px + pz)
    # Each data qubit has one gate per slot. The comparison condition is the
    # cancellation of the nine pairs of X/Z check intersections.
    for side in (0, 3):
        assert set(px[side:side + 3]).isdisjoint(pz[side:side + 3])
    for a in range(3):
        for b in range(3):
            assert (px[a] < pz[b]) == (px[b + 3] < pz[a + 3])
    xspan, zspan = max(px) - min(px), max(pz) - min(pz)
    return 3 + max(xspan, zspan)


def rank(rows):
    rows = list(rows)
    pivot = 0
    for col in range(144):
        hit = next((i for i in range(pivot, len(rows)) if rows[i] & (1 << col)), None)
        if hit is None:
            continue
        rows[pivot], rows[hit] = rows[hit], rows[pivot]
        for i in range(pivot + 1, len(rows)):
            if rows[i] & (1 << col):
                rows[i] ^= rows[pivot]
        pivot += 1
    return pivot


def matrices():
    a = [(3, 0), (0, 1), (0, 2)]
    b = [(0, 3), (1, 0), (2, 0)]
    hx, hz = [], []
    def q(i, j):
        return (i % 12) * 6 + j % 6
    for i in range(12):
        for j in range(6):
            hx.append(sum(1 << q(i + u, j + v) for u, v in a) +
                      sum(1 << (72 + q(i + u, j + v)) for u, v in b))
            hz.append(sum(1 << q(i - u, j - v) for u, v in b) +
                      sum(1 << (72 + q(i - u, j - v)) for u, v in a))
    return hx, hz


def accepted_record(r):
    return (not r.get('error') and r.get('status') == 'exact' and
            isinstance(r.get('lb'), int) and r['lb'] >= 10 and r['lb'] == r.get('ub') and
            r.get('witness_ok') is True and r.get('replay_ok') is True)


def check_keep(keep, sacrificed, retained):
    assert len(keep) == retained
    assert all(len(row) == 12 and all(bit in (0, 1) for bit in row)
               for row in keep + sacrificed)
    encode = lambda row: sum(bit << i for i, bit in enumerate(row))
    assert rank([encode(row) for row in keep]) == retained
    assert rank([encode(row) for row in sacrificed]) == 12 - retained
    assert all(sum(a * b for a, b in zip(row, lost)) % 2 == 0
               for row in keep for lost in sacrificed)


NOISE = {'X_ERROR', 'Y_ERROR', 'Z_ERROR', 'DEPOLARIZE1', 'DEPOLARIZE2'}


def witness_frame(circuit, faults, keep=None):
    """Exact Clifford error propagation, with channel-location validation.

    Trimmed historical witnesses retain tick and Pauli targets. Match each to a
    unique allowed physical error channel at that tick before propagation.
    """
    instructions = list(circuit.flattened())
    channels, tick = collections.defaultdict(list), 0
    for index, inst in enumerate(instructions):
        if inst.name == 'TICK':
            tick += 1
        elif inst.name in NOISE:
            channels[tick].append((index, inst))
    injections = collections.defaultdict(list)
    locations = set()
    for fault in faults:
        paulis = fault['paulis']
        # This builder places readout noise in explicit Pauli channels. A bare
        # record flip would have no allowed physical location in its circuit.
        assert paulis and fault['flipped_measurement'] is None
        candidates = []
        for index, inst in channels[fault['tick']]:
            if not any(inst.gate_args_copy()):
                continue
            targets = [t.value for t in inst.targets_copy()]
            if any(p not in 'XYZ' or q not in targets for p, q in paulis):
                continue
            if inst.name in {'X_ERROR', 'Y_ERROR', 'Z_ERROR'}:
                valid = len(paulis) == 1 and paulis[0][0] == inst.name[0]
            elif inst.name == 'DEPOLARIZE1':
                valid = len(paulis) == 1
            else:
                qset = {q for _, q in paulis}
                valid = len(qset) == len(paulis) and any(qset <= set(targets[k:k + 2]) for k in range(0, len(targets), 2))
            if valid:
                candidates.append(index)
        assert len(candidates) == 1, ('ambiguous or impossible physical location', fault, candidates)
        index = candidates[0]
        location = (index, tuple(map(tuple, paulis)))
        assert location not in locations, 'duplicate physical fault'
        locations.add(location)
        injections[index].extend(paulis)
    x, z = set(), set()
    measurements, detectors, observables = [], [], collections.defaultdict(int)
    for index, inst in enumerate(instructions):
        for p, q in injections[index]:
            if p in 'XY':
                x.symmetric_difference_update({q})
            if p in 'YZ':
                z.symmetric_difference_update({q})
        gate = inst.name
        targets = inst.targets_copy()
        qs = [t.value for t in targets]
        if gate in NOISE or gate in {'TICK', 'QUBIT_COORDS', 'SHIFT_COORDS'}:
            continue
        if gate in {'R', 'RX', 'RY'}:
            x.difference_update(qs)
            z.difference_update(qs)
        elif gate == 'CX':
            for control, target in zip(qs[::2], qs[1::2]):
                if control in x:
                    x.symmetric_difference_update({target})
                if target in z:
                    z.symmetric_difference_update({control})
        elif gate == 'H':
            for q in qs:
                if (q in x) != (q in z):
                    x.symmetric_difference_update({q})
                    z.symmetric_difference_update({q})
        elif gate in {'M', 'MX', 'MY', 'MR', 'MRX', 'MRY'}:
            for q in qs:
                bit = (q in x) if gate in {'M', 'MR'} else (q in z) if gate in {'MX', 'MRX'} else ((q in x) != (q in z))
                measurements.append(int(bit))
                if gate.startswith('MR'):
                    x.discard(q)
                    z.discard(q)
        elif gate in {'DETECTOR', 'OBSERVABLE_INCLUDE'}:
            parity = 0
            for t in targets:
                assert t.is_measurement_record_target
                absolute = len(measurements) + t.value
                parity ^= measurements[absolute]
            if gate == 'DETECTOR':
                detectors.append(parity)
            else:
                observables[int(inst.gate_args_copy()[0])] ^= parity
        else:
            raise AssertionError(('unsupported Clifford instruction', gate))
    obs = [observables[i] for i in range(circuit.num_observables)]
    if keep is not None:
        obs = [sum(a * b for a, b in zip(row, obs)) % 2 for row in keep]
    return not any(detectors) and any(obs), sum(detectors), [i for i, bit in enumerate(obs) if bit]


def main(root, output):
    import chip
    import chip_shares
    manifest = json.loads((root / 'manifest.json').read_text())
    choices = json.loads((root / 'per_map.json').read_text())
    records = {}
    for p in (root / 'logs').glob('*.jsonl'):
        for line in p.read_text().splitlines():
            r = json.loads(line)
            if 'basis' in r:
                assert r['record_id'] not in records
                records[r['record_id']] = r
    assert len(choices) == len({g['map_id'] for g in choices}) == 101
    assert len({(tuple(g['dead_x']), tuple(g['dead_z'])) for g in choices}) == 101
    hx, hz = matrices()
    assert rank(hx) == rank(hz) == 66
    authors = {schedule_key(s): s for s in manifest['schedules']}
    checked, cache, rejected = [], {}, []
    for g in choices:
        assert rank([row for i, row in enumerate(hx) if i not in g['dead_x']]) == 66
        assert rank([row for i, row in enumerate(hz) if i not in g['dead_z']]) == 66
        assert len(g['dead_x']) + len(g['dead_z']) == g['m']
        if g['outcome'] == 'not rescued':
            assert g['px'] is None and g['x_record'] is None and g['z_record'] is None
            continue
        p = check_schedule(g['px'], g['pz'])
        assert p == g['timesteps_per_cycle'] == 8 and g['fits_eight_timesteps'] is True
        assert authors[schedule_key(g)]['authors_index'] == g['authors_index']
        if g['outcome'] == 'rescued with a cost':
            check_keep(g['keep'], g['sacrificed'], g['retained_logical_qubits'])
        for b in 'XZ':
            r = records[g[f'{b.lower()}_record']]
            assert accepted_record(r)
            assert r['basis'] == b and r['dead_x'] == g['dead_x'] and r['dead_z'] == g['dead_z']
            assert schedule_key(r) == schedule_key(g)
            if b == 'X' and g['outcome'] == 'rescued with a cost':
                assert r['keep'] == g['keep'] and r['sacrificed'] == g['sacrificed']
            assert len(r['faults']) == r['ub'] == g[f'certified_{b.lower()}']
            ck = (schedule_key(r), tuple(r['dead_x']), tuple(r['dead_z']), b)
            if ck not in cache:
                cache[ck] = chip.build_chip('gross', b, 3, 1e-3,
                                           chip.B.to_dicts(tuple(r['px']), tuple(r['pz'])),
                                           tuple(r['dead_x']), tuple(r['dead_z']))
            ok, det, obs = witness_frame(cache[ck], r['faults'], r.get('keep'))
            assert ok, (r['record_id'], det, obs)
            checked.append(dict(record_id=r['record_id'], map_id=g['map_id'], basis=b,
                                weight=r['ub'], silent_detectors=True, flipped_observables=obs))
    control_witnesses = []
    for r in records.values():
        if not r.get('tag', '').startswith('ctl_'):
            continue
        expected_distance = 9 if r['tag'] == 'ctl_fail_Z' else 10
        assert r['status'] == 'exact' and r['lb'] == r['ub'] == expected_distance
        assert len(r['faults']) == expected_distance and not r.get('error')
        ck = (schedule_key(r), tuple(r['dead_x']), tuple(r['dead_z']), r['basis'])
        if ck not in cache:
            cache[ck] = chip.build_chip('gross', r['basis'], 3, 1e-3,
                                       chip.B.to_dicts(tuple(r['px']), tuple(r['pz'])),
                                       tuple(r['dead_x']), tuple(r['dead_z']))
        ok, det, obs = witness_frame(cache[ck], r['faults'])
        assert ok, (r['record_id'], det, obs)
        control_witnesses.append(dict(record_id=r['record_id'], weight=expected_distance))
    # Deliberately wrong controls exercise distinct failure conditions.
    valid = next(g for g in choices if g['outcome'] == 'rescued')
    r = records[valid['x_record']]
    ck = (schedule_key(r), tuple(r['dead_x']), tuple(r['dead_z']), 'X')
    ok, det, obs = witness_frame(cache[ck], r['faults'][1:])
    assert not ok
    rejected.append(dict(control='remove one fault from a valid witness', detectors=det, observables=obs))
    bad_faults = copy.deepcopy(r['faults'])
    bad_faults[0]['paulis'][0][1] = cache[ck].num_qubits + 1
    try:
        witness_frame(cache[ck], bad_faults)
        raise RuntimeError('impossible physical location was accepted')
    except AssertionError:
        rejected.append(dict(control='place a fault outside the physical circuit'))
    bad_faults = copy.deepcopy(r['faults'])
    bad_faults[0]['paulis'] = []
    bad_faults[0]['flipped_measurement'] = 0
    try:
        witness_frame(cache[ck], bad_faults)
        raise RuntimeError('unphysical record flip was accepted')
    except AssertionError:
        rejected.append(dict(control='invent a readout-flip location absent from the circuit'))
    bad = copy.deepcopy(r)
    bad['ub'] = bad['lb'] = 9
    assert not accepted_record(bad)
    rejected.append(dict(control='claim a distance-nine record is a rescue'))
    bad = copy.deepcopy(r)
    bad['status'] = 'timeout'
    assert not accepted_record(bad)
    rejected.append(dict(control='claim a timeout is an exact rescue despite unchanged bounds and witness'))
    try:
        px = list(valid['px'])
        px[0] = px[1]
        check_schedule(px, valid['pz'])
        raise RuntimeError('duplicate-slot control was accepted')
    except AssertionError:
        rejected.append(dict(control='duplicate CNOT slot'))
    assert check_schedule(valid['px'], valid['pz']) != 9
    rejected.append(dict(control='label an eight-timestep schedule as nine'))
    reduced = next(g for g in choices if g['outcome'] == 'rescued with a cost')
    bad_keep = copy.deepcopy(reduced['keep'])
    bad_keep[-1] = bad_keep[0]
    try:
        check_keep(bad_keep, reduced['sacrificed'], reduced['retained_logical_qubits'])
        raise RuntimeError('dependent retained observables were accepted')
    except AssertionError:
        rejected.append(dict(control='count dependent retained observables as separate logical qubits'))
    # Independent count and formula check through the paper's implementation.
    tab, n, paper = chip_shares.main()
    pass_table = {m: sum(v for d, v in t.items() if d >= 10) for m, t in tab[chip_shares.BEST8].items()}
    failshare = {int(k): v for k, v in manifest['rank_preserving_failure_share'].items()}
    for m in range(2, 7):
        units = [g for g in choices if g['m'] == m]
        rescued = sum(g['outcome'] == 'rescued' for g in units)
        pass_table[m] += failshare[m] * rescued / len(units)
    newtab = {None: tab[None], chip_shares.BEST8: {m: {10: p, 0: 1 - p} for m, p in pass_table.items()}}
    yield_check = {y: row['best8_d10'] for y, row in chip_shares.yields(newtab, dmins=(10,)).items()}
    measurements = json.loads((root / 'measurements.json').read_text())
    version = ('feng_v2' if measurements.get('feng_v2', {}).get('new_target_records_available')
               else 'feng_v1')
    expected = measurements[version]['per_chip']
    assert all(abs(yield_check[y] - expected[y]) < 1e-12 for y in expected)
    output.write_text(json.dumps(dict(status='PASS', measurement=version,
                                     exact_pauli_frame_witnesses=len(checked),
                                     ranks_checked=101, checks=checked, control_witnesses=control_witnesses,
                                     retained_logical_rank=11, rejected_controls=rejected,
                                     paper_formula_yield=yield_check,
                                     limitation='Witnesses and algebra checked independently; lower bounds remain tropidist certificates.'), indent=2) + '\n')
    print('PASS', len(checked), 'witnesses;', len(rejected), 'wrong controls rejected;', yield_check)


if __name__ == '__main__':
    main(Path(sys.argv[1]), Path(sys.argv[2]))
