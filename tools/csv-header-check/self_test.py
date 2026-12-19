#!/usr/bin/env python3
"""Self-test for csv_header_check: runs CLI on temp files, no network."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from csv_header_check import check_headers, check_file  # noqa: E402

HERE = Path(__file__).parent
TOOL = HERE / "csv_header_check.py"
FAILURES = []


def expect(label, cond):
    print(("PASS " if cond else "FAIL ") + label)
    if not cond:
        FAILURES.append(label)


def run_cli(path, *extra):
    return subprocess.run([sys.executable, str(TOOL), str(path), *extra],
                          capture_output=True, text=True)


def main():
    # Unit checks on check_headers
    expect("clean headers", check_headers(["a", "b", "c"]) == [])
    kinds = [i["kind"] for i in check_headers(["a", "", "a", " b "])]
    expect("empty detected", "empty" in kinds)
    expect("duplicate detected", "duplicate" in kinds)
    expect("whitespace-padded detected", "whitespace-padded" in kinds)
    expect("issue columns", [i["column"] for i in check_headers(["a", "", "a"]) ] == [2, 3])

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        clean = tmp / "clean.csv"; clean.write_text("a,b,c\n1,2,3\n", encoding="utf-8")
        bad = tmp / "bad.csv"; bad.write_text("name, name,,name\n1,2,3,4\n", encoding="utf-8")
        empty = tmp / "empty.csv"; empty.write_text("", encoding="utf-8")
        missing = tmp / "missing.csv"

        r = run_cli(clean); expect("CLI clean exit 0", r.returncode == 0 and "OK" in r.stdout)
        r = run_cli(bad); expect("CLI issues exit 1", r.returncode == 1)
        expect("CLI issues mention padded+empty+dup", all(s in r.stdout for s in ("whitespace-padded", "empty", "duplicate")))
        r = run_cli(missing); expect("CLI missing exit 2", r.returncode == 2)
        r = run_cli(empty); expect("CLI empty-file exit 2", r.returncode == 2)
        r = run_cli(tmp); expect("CLI directory exit 2", r.returncode == 2)
        issues, err = check_file(bad); expect("check_file bad finds 3 issues", err is None and len(issues) == 3)
        issues, err = check_file(missing); expect("check_file missing error", err is not None and issues is None)
        r = run_cli(bad, "--json")
        data = json.loads(r.stdout) if r.stdout else {}
        expect("CLI --json parses", r.returncode == 1 and data.get("ok") is False and len(data.get("issues", [])) == 3)
        r = run_cli(clean, "--json"); expect("CLI --json clean", r.returncode == 0 and json.loads(r.stdout).get("ok") is True)

    if FAILURES:
        print(f"{len(FAILURES)} check(s) failed")
        return 1
    print("all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
