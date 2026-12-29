"""Scan .env text for duplicate KEY= names (case-sensitive).

Blank lines and lines whose first non-space character is # are ignored.
A line is a key assignment when it contains '='; the key is the text
before the first '=', stripped of surrounding whitespace. A leading
'export ' prefix is stripped. Lines without '=' are ignored.
"""
import argparse
import json
import sys
from pathlib import Path


def scan_text(text):
    """Return (findings, ok_count, total_keys) for env text."""
    findings = []
    first_seen = {}
    total_keys = 0
    for lineno, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith('#'):
            continue
        if '=' not in line:
            continue
        key = line.split('=', 1)[0].strip()
        if key.startswith('export '):
            key = key[len('export '):].strip()
        if not key:
            continue
        total_keys += 1
        if key in first_seen:
            findings.append({
                'line': lineno,
                'type': 'duplicate_key',
                'key': key,
                'first_line': first_seen[key],
            })
        else:
            first_seen[key] = lineno
    ok_count = len(first_seen)
    return findings, ok_count, total_keys


def scan_file(path):
    text = Path(path).read_text(encoding='utf-8')
    findings, ok_count, total_keys = scan_text(text)
    return {
        'file': str(path),
        'findings': findings,
        'ok_count': ok_count,
        'total_keys': total_keys,
    }


def format_text(result):
    lines = []
    for item in result['findings']:
        lines.append('line:{line}: duplicate_key {key} first seen line {first_line}'.format(**item))
    if not lines:
        lines.append('OK: {ok_count} keys'.format(**result))
    return '\n'.join(lines) + '\n'


def main(argv=None):
    parser = argparse.ArgumentParser(description='Lint .env text for duplicate KEY= names')
    parser.add_argument('file', help='Path to .env file to scan')
    parser.add_argument('--json', action='store_true', help='Emit JSON output')
    args = parser.parse_args(argv)
    result = scan_file(args.file)
    if args.json:
        sys.stdout.write(json.dumps(result, indent=2) + '\n')
    else:
        sys.stdout.write(format_text(result))
    return 1 if result['findings'] else 0


if __name__ == '__main__':
    sys.exit(main())
