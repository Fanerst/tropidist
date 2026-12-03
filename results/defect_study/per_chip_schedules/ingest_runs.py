"""Trim new run records without copying machine metadata into the package.

Usage: python ingest_runs.py PACKAGE RAW_JSONL [RAW_JSONL ...]
Only complete JSON lines are accepted. Raw files remain private and unchanged.
"""
import json
import sys
from pathlib import Path


FIELDS = set(('key px pz dead_x dead_z basis cycles tag status lb ub witness_ok '
              'replay_ok replay_full_ok faults witness seconds run_seconds rank '
              'period keep sacrificed obs_full shuffle config limit map_id '
              'authors_index record_id measurement elapsed expected target_maps '
              'rescued unresolved pool_size wall_limit map_stops').split())


def main(root, sources):
    count = 0
    for source in sources:
        records = []
        for line in source.read_text().splitlines():
            raw = json.loads(line)
            row = {k: v for k, v in raw.items() if k in FIELDS}
            if raw.get('error'):
                row['error'] = 'engine error; details retained privately'
            assert row['measurement'] in ('FENG_V1', 'FENG_V2')
            assert row['record_id'].startswith('feng_')
            records.append(row)
        assert records
        # The record prefix is assigned by the driver, independent of job IDs.
        prefix = records[0]['record_id'].split(':')[0]
        assert all(r['record_id'].startswith(prefix + ':') for r in records)
        assert prefix.replace('_', '').isalnum()
        destination = root / 'logs' / (prefix + '.jsonl')
        text = ''.join(json.dumps(r, separators=(',', ':')) + '\n' for r in records)
        destination.write_text(text)
        count += len(records)
    print('Imported', count, 'trimmed records')


if __name__ == '__main__':
    main(Path(sys.argv[1]), [Path(p) for p in sys.argv[2:]])
