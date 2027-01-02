"""Stdlib Markdown code-fence linter: unclosed, mismatched, empty-language."""
import argparse
import sys
from pathlib import Path

BT = chr(96)


def _fence_info(line):
    stripped = line.lstrip(" ")
    indent = len(line) - len(stripped)
    if indent > 3 or not stripped:
        return None
    ch = stripped[0]
    if ch not in (BT, "~"):
        return None
    n = 0
    while n < len(stripped) and stripped[n] == ch:
        n += 1
    if n < 3:
        return None
    return (ch, n, stripped[n:])


def check_text(text):
    findings = []
    open_ch = None
    open_len = 0
    open_line = 0
    lines = text.splitlines()
    for idx, line in enumerate(lines, 1):
        info = _fence_info(line)
        if info is None:
            continue
        ch, length, rest = info
        if open_ch is None:
            open_ch, open_len, open_line = ch, length, idx
            if rest.strip() == "":
                findings.append({
                    "line": idx,
                    "code": "empty-language",
                    "message": "opening fence has no language tag",
                })
            continue
        if ch != open_ch:
            continue
        if length < open_len:
            findings.append({
                "line": idx,
                "code": "mismatched-fence-length",
                "message": "closing fence length " + str(length) + " is shorter than opening length " + str(open_len),
            })
            continue
        if rest.strip() != "":
            findings.append({
                "line": idx,
                "code": "mismatched-fence-length",
                "message": "closing fence has an info string",
            })
            continue
        open_ch, open_len, open_line = None, 0, 0
    if open_ch is not None:
        findings.append({
            "line": open_line,
            "code": "unclosed-fence",
            "message": "fence opened here is never closed",
        })
    findings.sort(key=lambda item: (item["line"], item["code"]))
    return findings


def check_file(path):
    text = Path(path).read_text(encoding="utf-8")
    return check_text(text)


def format_findings(path, findings):
    out = []
    for item in findings:
        out.append(str(path) + ":" + str(item["line"]) + ": " + item["code"] + ": " + item["message"])
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description="Lint Markdown code fences.")
    parser.add_argument("files", nargs="+", help="Markdown files to check")
    args = parser.parse_args(argv)
    total = 0
    for name in args.files:
        try:
            findings = check_file(name)
        except OSError as exc:
            print(str(name) + ": error: " + str(exc), file=sys.stderr)
            return 2
        for row in format_findings(name, findings):
            print(row)
        total += len(findings)
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
