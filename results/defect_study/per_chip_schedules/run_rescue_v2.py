"""Two concurrent search streams for one remaining map, on a compute node.

Usage: python run_rescue_v2.py PACKAGE OUTPUT_JSONL MAP_INDEX [WALL_SECONDS] [--alternates-only]
The primary schedule gets up to four hours. Other published period-eight
schedules run concurrently, with one hour per X solve. Exact pairs alone count.
"""
import json
import multiprocessing as mp
import os
import signal
import sys
import time
from pathlib import Path

from summarize import certified, options, period, read_records, signature

TARGETS = ['Y2-03', 'Y2-09', 'Y2-12', 'Y2-14', 'Y2-18', 'Y2-25', 'Y2-27']


def invoke(job, connection):
    os.setsid()
    import run_chips
    run_chips.init(job['limit'])
    result = run_chips.work(job)
    result['period'] = period(job)
    connection.send(result)
    connection.close()


def stop(process):
    # Each child owns its process group, including its adapter subprocess.
    if process.is_alive():
        try:
            os.killpg(process.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
    process.join(3)
    if process.is_alive():
        os.killpg(process.pid, signal.SIGKILL)
        process.join()


def main(root, output, index, wall, alternates_only=False):
    manifest = json.loads((root / 'manifest.json').read_text())
    history = read_records(root)
    g = next(g for g in manifest['maps'] if g['map_id'] == TARGETS[index])
    assert not options(g, history), 'This map already has an exact pair'
    schedules = [s for s in manifest['schedules'] if s['period'] == 8]
    assert len(schedules) == 100
    primary = next(s for s in schedules if s['authors_index'] == 12)
    queue = [signature(s) for s in g['queue']]
    rr = [r for r in history if r.get('map_id') == g['map_id'] and
          r['dead_x'] == g['dead_x'] and r['dead_z'] == g['dead_z'] and
          not r.get('keep') and r.get('shuffle') is None]

    def loss(s):
        return any(signature(r) == signature(s) and (r.get('ub') or 100) <= 9 and
                   r.get('witness_ok') and r.get('replay_ok') for r in rr)

    def priority(s):
        z_ok = any(signature(r) == signature(s) and r['basis'] == 'Z' and certified(r) for r in rr)
        rank = queue.index(signature(s)) if signature(s) in queue else 1000 + s['authors_index']
        return not z_ok, rank, s['authors_index']

    alternatives = sorted([s for s in schedules if signature(s) != signature(primary) and not loss(s)], key=priority)
    if alternates_only:
        # Follow-ups use a fresh pool schedule, after the preceding map task
        # has terminated. Never repeat a FENG_V2 launch in this mode.
        attempted = {signature(r) for r in rr if r.get('measurement') == 'FENG_V2'}
        alternatives = [s for s in alternatives if signature(s) not in attempted]
        assert alternatives, 'No untried alternative remains'
    start, serial = time.monotonic(), 0
    ctx = mp.get_context('spawn')
    active = []
    output.parent.mkdir(parents=True, exist_ok=True)
    stream = output.open('x')

    def emit(row):
        nonlocal serial
        serial += 1
        row.update(record_id=f'{output.stem}:R{serial:04}', measurement='FENG_V2',
                   elapsed=round(time.monotonic() - start, 2))
        stream.write(json.dumps(row) + '\n')
        stream.flush()
        print(row['record_id'], row.get('map_id'), row.get('authors_index'),
              row.get('basis'), row.get('status'), row.get('lb'), row.get('ub'), flush=True)
        return row

    def launch(job, state):
        receive, send = ctx.Pipe(duplex=False)
        process = ctx.Process(target=invoke, args=(job, send))
        process.start()
        send.close()
        active.append(dict(process=process, pipe=receive, job=job, state=state,
                           started=time.monotonic()))

    def job_for(s, basis, limit, tag):
        return dict(key='gross', cycles=3, px=s['px'], pz=s['pz'], dead_x=g['dead_x'],
                    dead_z=g['dead_z'], basis=basis, limit=limit, tag=tag,
                    map_id=g['map_id'], authors_index=s['authors_index'])

    rescued, tried, reason = False, [], 'wall guard reached without an exact pair'
    try:
        for name, control in manifest['controls'].items():
            job = {k: v for k, v in control.items() if k != 'expect'}
            job.update(key='gross', cycles=3, limit=900, tag=name,
                       expected=control['expect'], map_id=None)
            launch(job, None)
        while active:
            for a in list(active):
                if not a['pipe'].poll():
                    if not a['process'].is_alive():
                        raise RuntimeError('control process exited without a result')
                    continue
                r = emit(a['pipe'].recv())
                a['process'].join()
                a['pipe'].close()
                active.remove(a)
                assert (r.get('status') == 'exact' and r.get('lb') == r.get('ub') == r['expected'] and
                        r.get('witness_ok') and r.get('replay_ok') and not r.get('error'))
            time.sleep(0.2)
        print('controls passed', g['map_id'], flush=True)
        if alternates_only:
            pending = [dict(schedule=alternatives.pop(0), primary=False, pair={})
                       for _ in range(min(2, len(alternatives)))]
        else:
            pending = [dict(schedule=primary, primary=True, pair={}),
                       dict(schedule=alternatives.pop(0), primary=False, pair={})]
        while pending or active:
            for a in list(active):
                if a['pipe'].poll():
                    r = a['pipe'].recv()
                elif not a['process'].is_alive():
                    r = dict(a['job'], status='error', error='worker exited without a result')
                elif time.monotonic() - a['started'] > a['job']['limit'] + 330:
                    stop(a['process'])
                    r = dict(a['job'], status='killed_at_guard')
                else:
                    continue
                r = emit(r)
                a['process'].join()
                a['pipe'].close()
                active.remove(a)
                rr.append(r)
                state = a['state']
                if certified(r):
                    state['pair'][r['basis']] = r
                    if set(state['pair']) == {'X', 'Z'}:
                        rescued = True
                        reason = 'exact pair with saved witnesses on the same schedule'
                        break
                    pending.insert(0, state)
                elif alternatives:
                    pending.append(dict(schedule=alternatives.pop(0), primary=False, pair={}))
            if rescued:
                break
            while pending and len(active) < 2:
                state = pending.pop(0)
                s = state['schedule']
                for b in 'XZ':
                    old = next((r for r in rr if signature(r) == signature(s) and
                                r['basis'] == b and certified(r)), None)
                    if old:
                        state['pair'][b] = old
                if set(state['pair']) == {'X', 'Z'}:
                    rescued = True
                    reason = 'exact pair with saved witnesses on the same schedule'
                    break
                b = next(b for b in ('Z', 'X') if b not in state['pair'])
                limit = 14400 if state['primary'] and b == 'X' else 3600 if b == 'X' else 900
                if time.monotonic() - start + limit + 340 >= wall:
                    continue
                tried.append(s['authors_index'])
                launch(job_for(s, b, limit, f'alt_{b}'), state)
                print('launched', g['map_id'], s['authors_index'], b, limit, flush=True)
            if rescued:
                break
            if not active and not pending:
                break
            time.sleep(0.2)
        for a in active:
            # Preserve an available completed result before cancelling other work.
            if a['pipe'].poll():
                emit(a['pipe'].recv())
            else:
                emit(dict(a['job'], status='cancelled_after_pair' if rescued else 'killed_at_guard'))
            stop(a['process'])
            a['pipe'].close()
        active.clear()
        if not rescued and not alternatives and time.monotonic() - start + 3940 < wall:
            reason = 'candidate pool exhausted without an exact pair'
        emit(dict(tag='summary', target_maps=[g['map_id']], rescued=[g['map_id']] if rescued else [],
                  unresolved=[] if rescued else [g['map_id']], pool_size=100, wall_limit=wall,
                  map_stops=[dict(map_id=g['map_id'], rescued=rescued,
                                  schedules_remaining=len(alternatives), reason=reason)]))
    finally:
        for a in active:
            stop(a['process'])
            a['pipe'].close()
        stream.close()


if __name__ == '__main__':
    main(Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3]),
         int(sys.argv[4]) if len(sys.argv) > 4 else 19400,
         '--alternates-only' in sys.argv[5:])
