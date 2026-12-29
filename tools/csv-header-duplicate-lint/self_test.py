import argparse
import contextlib
import io
import json
import os.path
import sys
import tempfile

import csv_header_duplicate


def call_main(argv):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = csv_header_duplicate.main(argv)
    return code, buf.getvalue()


def write_file(directory, name, text):
    path = os.path.join(directory, name)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)
    return path


def main():
    failures = []

    findings, count = csv_header_duplicate.scan_text("id,Name, name ,ID,,name\n1,Alice,Alice,1,,Alice\n")
    expected = [
        {"line": 1, "column": 3, "kind": "duplicate_header", "header": "name", "first_seen_column": 2},
        {"line": 1, "column": 4, "kind": "duplicate_header", "header": "ID", "first_seen_column": 1},
        {"line": 1, "column": 6, "kind": "duplicate_header", "header": "name", "first_seen_column": 2},
    ]
    if findings != expected:
        failures.append("scan_text duplicate findings mismatch: " + repr(findings))
    if count != 5:
        failures.append("scan_text count mismatch: " + repr(count))

    findings2, count2 = csv_header_duplicate.scan_text("\n\na,b,c\n1,2,3\n")
    if findings2 != [] or count2 != 3:
        failures.append("clean case mismatch: " + repr((findings2, count2)))

    findings3, count3 = csv_header_duplicate.scan_text("\n\nA,a\n")
    expected3 = [{"line": 3, "column": 2, "kind": "duplicate_header", "header": "a", "first_seen_column": 1}]
    if findings3 != expected3 or count3 != 2:
        failures.append("first non-empty line mismatch: " + repr((findings3, count3)))

    findings4, count4 = csv_header_duplicate.scan_text("")
    if findings4 != [] or count4 != 0:
        failures.append("empty input mismatch: " + repr((findings4, count4)))

    with tempfile.TemporaryDirectory() as directory:
        dup_path = write_file(directory, "dup.csv", "id,Name, name ,ID,,name\n1,Alice,Alice,1,,Alice\n")
        code, out = call_main([dup_path])
        expected_text = "line:1 duplicate_header: 'name' at column 3 (first seen at column 2)\nline:1 duplicate_header: 'ID' at column 4 (first seen at column 1)\nline:1 duplicate_header: 'name' at column 6 (first seen at column 2)\n"
        if code != 1 or out != expected_text:
            failures.append("CLI text duplicate mismatch: " + repr((code, out)))

        code, out = call_main([dup_path, "--json"])
        data = json.loads(out)
        if code != 1 or data != {"file": dup_path, "ok": False, "count": 5, "duplicates": 3, "findings": expected}:
            failures.append("CLI JSON duplicate mismatch: " + repr((code, data)))

        clean_path = write_file(directory, "clean.csv", "a,b,c\n1,2,3\n")
        code, out = call_main([clean_path])
        if code != 0 or out != "OK: 0 duplicate headers (3 headers checked)\n":
            failures.append("CLI text clean mismatch: " + repr((code, out)))

        code, out = call_main([clean_path, "--json"])
        data = json.loads(out)
        if code != 0 or data != {"file": clean_path, "ok": True, "count": 3, "duplicates": 0, "findings": []}:
            failures.append("CLI JSON clean mismatch: " + repr((code, data)))

    if failures:
        for item in failures:
            print("FAIL: " + item)
        return 1
    print("all tests passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
