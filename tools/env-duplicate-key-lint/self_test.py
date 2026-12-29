import argparse
import contextlib
import io
import json
import os.path
import sys
import tempfile

import env_duplicate


def check(name, condition, detail):
    if not condition:
        raise AssertionError(name + ': ' + repr(detail))


def run_cli(path, as_json):
    buf = io.StringIO()
    argv = [path]
    if as_json:
        argv.append('--json')
    with contextlib.redirect_stdout(buf):
        code = env_duplicate.main(argv)
    return code, buf.getvalue()


def main():
    findings, ok_count, total_keys = env_duplicate.scan_text('FOO=1\nBAR=2\nFOO=3\n')
    check('dup-count', len(findings) == 1, findings)
    check('dup-line', findings[0]['line'] == 3, findings)
    check('dup-key', findings[0]['key'] == 'FOO', findings)
    check('dup-type', findings[0]['type'] == 'duplicate_key', findings)
    check('dup-first-line', findings[0]['first_line'] == 1, findings)
    check('dup-ok-count', ok_count == 2, ok_count)
    check('dup-total', total_keys == 3, total_keys)

    findings, ok_count, total_keys = env_duplicate.scan_text('# FOO=9\n\nFOO=1\nfoo=2\nexport BAZ=3\nBAZ=4\nnoequals\n')
    check('case-and-comment-count', len(findings) == 1, findings)
    check('export-dup', findings[0]['key'] == 'BAZ' and findings[0]['line'] == 6 and findings[0]['first_line'] == 5, findings)
    check('case-ok-count', ok_count == 3, ok_count)
    check('case-total', total_keys == 4, total_keys)

    findings, ok_count, total_keys = env_duplicate.scan_text('A=1\nB=2\n')
    check('clean-findings', findings == [], findings)
    check('clean-ok-count', ok_count == 2, ok_count)
    check('clean-text', env_duplicate.format_text({'file': 'x', 'findings': [], 'ok_count': 2, 'total_keys': 2}) == 'OK: 2 keys\n', 'text')

    fixture = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fixtures', 'sample.txt')
    result = env_duplicate.scan_file(fixture)
    check('fixture-count', len(result['findings']) == 2, result)
    check('fixture-first', result['findings'][0] == {'line': 4, 'type': 'duplicate_key', 'key': 'FOO', 'first_line': 2}, result)
    check('fixture-second', result['findings'][1] == {'line': 6, 'type': 'duplicate_key', 'key': 'BAR', 'first_line': 3}, result)
    check('fixture-ok-count', result['ok_count'] == 4, result)
    check('fixture-total', result['total_keys'] == 6, result)

    with tempfile.TemporaryDirectory() as tmp:
        dup_path = os.path.join(tmp, 'dup.env')
        with open(dup_path, 'w', encoding='utf-8') as handle:
            handle.write('FOO=1\nFOO=2\n')
        code, out = run_cli(dup_path, False)
        check('cli-text-code', code == 1, code)
        check('cli-text', out == 'line:2: duplicate_key FOO first seen line 1\n', out)
        code, out = run_cli(dup_path, True)
        check('cli-json-code', code == 1, code)
        parsed = json.loads(out)
        check('cli-json', parsed['findings'][0]['key'] == 'FOO' and parsed['ok_count'] == 1 and parsed['total_keys'] == 2, parsed)
        clean_path = os.path.join(tmp, 'clean.env')
        with open(clean_path, 'w', encoding='utf-8') as handle:
            handle.write('A=1\nB=2\n')
        code, out = run_cli(clean_path, False)
        check('cli-clean-code', code == 0, code)
        check('cli-clean-text', out == 'OK: 2 keys\n', out)
        code, out = run_cli(clean_path, True)
        check('cli-clean-json-code', code == 0, code)
        parsed = json.loads(out)
        check('cli-clean-json', parsed['findings'] == [] and parsed['ok_count'] == 2, parsed)

    sys.stdout.write('all checks passed\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())
