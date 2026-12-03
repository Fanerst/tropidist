"""Resume only unresolved m=2..4 maps using the published period-eight pool.

Run on a compute node with tropidist on PYTHONPATH. No downloads or installs.
Usage: python run_rescue.py PACKAGE OUT_JSONL SHARD SHARDS PROCESSES WALL_SECONDS
"""
import json
import multiprocessing as mp
import os
import sys
import time
from pathlib import Path

from summarize import certified, options, period, read_records, signature


def invoke(job):
    import run_chips
    run_chips.init(job['limit'])
    r = run_chips.work(job)
    r['period'] = period(job)
    return r


def main(root, out_path, shard, shards, processes, wall):
    manifest = json.loads((root / 'manifest.json').read_text())
    history = read_records(root)
    original = [r for r in history if r.get('measurement') not in ('FENG_V1', 'FENG_V2')]
    maps = [g for g in manifest['maps'] if g['m'] <= 4 and not options(g, original)]
    maps = [g for g in maps[shard::shards] if not options(g, history)]
    all8 = [s for s in manifest['schedules'] if s['period'] == 8]
    assert len(all8) == 100
    start, serial = time.monotonic(), 0
    out_path.parent.mkdir(parents=True, exist_ok=True)
    stream = out_path.open('x')

    def emit(r):
        nonlocal serial
        serial += 1
        r.update(record_id=f'{out_path.stem}:R{serial:04}', measurement='FENG_V1',
                 elapsed=round(time.monotonic() - start, 2))
        stream.write(json.dumps(r) + '\n')
        stream.flush()
        return r

    pool = mp.get_context('spawn').Pool(processes)
    try:
        controls = []
        for name, j in manifest['controls'].items():
            job = {k: v for k, v in j.items() if k != 'expect'}
            job.update(key='gross', cycles=3, tag=name, limit=900,
                       expected=j['expect'], map_id=None)
            controls.append((pool.apply_async(invoke, (job,)), j['expect']))
        for pending, expected in controls:
            r = emit(pending.get())
            assert (r.get('status') == 'exact' and r.get('lb') == r.get('ub') == expected and
                    r.get('witness_ok') and r.get('replay_ok') and not r.get('error')), r
        print('controls passed; target maps', [g['map_id'] for g in maps], flush=True)
        states = []
        for g in maps:
            rr = [r for r in history if r.get('map_id') == g['map_id'] and
                  r.get('tag', '').startswith('alt_')]
            queue = [signature(s) for s in g['queue']]
            def priority(s):
                same = [r for r in rr if signature(r) == signature(s) and r['basis'] == g['failing_basis']]
                ok = any(certified(r) for r in same)
                loss = any((r.get('ub') or 100) <= 9 and r.get('witness_ok') and r.get('replay_ok') for r in same)
                rank = queue.index(signature(s)) if signature(s) in queue else 1000 + s['authors_index']
                return (not ok, loss, rank, s['authors_index'])
            candidates = sorted(all8, key=priority)
            # Completed losses already exclude these schedules. Retain their records
            # in the package, but do not spend this grant repeating them.
            candidates = [s for s in candidates if not any(
                signature(r) == signature(s) and (r.get('ub') or 100) <= 9 and
                r.get('witness_ok') and r.get('replay_ok') for r in rr)]
            states.append(dict(g=g, candidates=candidates, i=0, pending=None, done=False,
                               exhausted=False, pair={}, stop_reason=None))
        active = {}
        while True:
            changed = False
            for result, state in list(active.items()):
                if not result.ready():
                    continue
                r = emit(result.get())
                del active[result]
                changed = True
                state['pending'] = None
                if certified(r):
                    state['pair'][r['basis']] = r
                else:
                    state['pair'] = {}
                    state['i'] += 1
                if set(state['pair']) == {'X', 'Z'}:
                    state['done'] = True
                    print('rescued', state['g']['map_id'], r['authors_index'],
                          {b: state['pair'][b]['lb'] for b in 'XZ'}, flush=True)
            for state in states:
                if len(active) >= processes:
                    break
                if state['done'] or state['exhausted'] or state['pending'] is not None:
                    continue
                if state['i'] >= len(state['candidates']):
                    state['exhausted'] = True
                    state['stop_reason'] = 'candidate pool exhausted without an exact pair'
                    continue
                g = state['g']
                s = state['candidates'][state['i']]
                if not state['pair']:
                    for b in 'XZ':
                        old = next((r for r in history if r.get('map_id') == g['map_id'] and
                                    signature(r) == signature(s) and r['basis'] == b and
                                    r['dead_x'] == g['dead_x'] and r['dead_z'] == g['dead_z'] and
                                    not r.get('keep') and not r.get('shuffle') and certified(r)), None)
                        if old:
                            state['pair'][b] = old
                b = next((b for b in (g['failing_basis'], 'X' if g['failing_basis'] == 'Z' else 'Z')
                          if b not in state['pair']), None)
                if b is None:
                    state['done'] = True
                    continue
                limit = 3600 if not g['dead_x' if b == 'X' else 'dead_z'] else 900
                if time.monotonic() - start + limit + 310 >= wall:
                    state['exhausted'] = True
                    state['stop_reason'] = 'not enough wall time to launch the next basis'
                    continue
                job = dict(key='gross', cycles=3, px=s['px'], pz=s['pz'],
                           dead_x=g['dead_x'], dead_z=g['dead_z'], basis=b,
                           limit=limit, tag=f'alt_{b}', map_id=g['map_id'],
                           authors_index=s['authors_index'])
                result = pool.apply_async(invoke, (job,))
                state['pending'] = result
                active[result] = state
                changed = True
            if not active and all(s['done'] or s['exhausted'] for s in states):
                break
            if not changed:
                time.sleep(0.2)
        emit(dict(tag='summary', target_maps=[g['map_id'] for g in maps],
                  rescued=[s['g']['map_id'] for s in states if s['done']],
                  unresolved=[s['g']['map_id'] for s in states if not s['done']],
                  pool_size=100, wall_limit=wall,
                  map_stops=[dict(map_id=s['g']['map_id'], rescued=s['done'],
                                  schedules_remaining=len(s['candidates']) - s['i'],
                                  reason=s['stop_reason']) for s in states]))
    finally:
        pool.close()
        pool.join()
        stream.close()


if __name__ == '__main__':
    main(Path(sys.argv[1]), Path(sys.argv[2]), *map(int, sys.argv[3:7]))
