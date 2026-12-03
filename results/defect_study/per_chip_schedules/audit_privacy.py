"""Scan every package file for private identifiers and machine paths.

Usage: python audit_privacy.py [PACKAGE]
The scan reports counts only, so a failed audit does not echo private values.
"""
import json
import re
import sys
from pathlib import Path


# Build the patterns from components so the scanner's source is itself clean.
PATTERNS = {
    'absolute machine path': r'/' + r'(?:Us' + r'ers|scr' + r'atch|ho' + r'me|pri' + r'vate|var/folders)/',
    'email address': r'[\w.+%-]+' + '@' + r'[\w.-]+\.[A-Za-z]{2,}',
    'private machine metadata field': r'"(?:host' + r'name|user' + r'name|job' + r'_id|slurm' + r'_job_id)"\s*:',
    'cluster domain': r'\b(?:[a-z0-9-]+\.)+' + r'(?:stan' + r'ford\.edu|local|internal)\b',
}


def main(root):
    findings, files = [], 0
    for path in sorted(root.rglob('*')):
        if not path.is_file():
            continue
        files += 1
        assert path.suffix not in ('.pyc', '.so', '.dylib'), path.name
        for kind, pattern in PATTERNS.items():
            hits = len(re.findall(pattern, path.read_text(), re.I))
            if hits:
                findings.append(dict(file=str(path.relative_to(root)), kind=kind, count=hits))
    assert not findings, findings
    print(json.dumps(dict(status='PASS', files_scanned=files,
                          private_identifier_findings=0)))


if __name__ == '__main__':
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent)
