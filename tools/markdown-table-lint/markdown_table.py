"""Markdown table linter: ragged rows, column counts, separator rows."""
import argparse
import json
import re
import sys
from pathlib import Path

_SEPARATOR_CELL = re.compile(r"^:?-+:?$")


def split_row(line):
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    cells = []
    cur = ""
    in_code = False
    i = 0
    while i < len(s):
        ch = s[i]
        if ch == "`":
            in_code = not in_code
            cur = cur + ch
            i = i + 1
            continue
        if ch == "\\" and i + 1 < len(s) and s[i + 1] == "|":
            cur = cur + "|"
            i = i + 2
            continue
        if ch == "|" and not in_code:
            cells.append(cur.strip())
            cur = ""
            i = i + 1
            continue
        cur = cur + ch
        i = i + 1
    cells.append(cur.strip())
    return cells


def is_separator_cells(cells):
    if not cells:
        return False
    for cell in cells:
        if not _SEPARATOR_CELL.match(cell.strip()):
            return False
    return True


def looks_like_separator(line):
    s = line.strip()
    if "-" not in s or "|" not in s:
        return False
    allowed = set("|-: \t")
    for ch in s:
        if ch not in allowed:
            return False
    return True


def _issue(line_no, code, message, expected=None, actual=None):
    item = {"line": line_no, "code": code, "message": message}
    if expected is not None:
        item["expected"] = expected
    if actual is not None:
        item["actual"] = actual
    return item


def lint_text(text):
    lines = text.splitlines()
    issues = []
    i = 0
    while i < len(lines):
        if "|" not in lines[i]:
            i = i + 1
            continue
        block = []
        while i < len(lines) and "|" in lines[i] and lines[i].strip() != "":
            block.append((i + 1, lines[i]))
            i = i + 1
        if len(block) < 2:
            continue
        header_no, header_text = block[0]
        header_cells = split_row(header_text)
        expected = len(header_cells)
        if expected == 0:
            continue
        sep_no, sep_text = block[1]
        sep_cells = split_row(sep_text)
        if is_separator_cells(sep_cells):
            if len(sep_cells) != expected:
                issues.append(_issue(sep_no, "separator-count", "Separator row has different column count than header", expected, len(sep_cells)))
            # Misaligned: separator dashes far shorter than header text is allowed
            # in Markdown, so only flag empty/degenerate cells (already regex-checked)
            # plus a count mismatch above. Also flag single-dash separators as weak.
            for cell in sep_cells:
                stripped = cell.strip().strip(":")
                if len(stripped) < 1:
                    issues.append(_issue(sep_no, "invalid-separator", "Separator cell has no dashes"))
            body = block[2:]
        elif looks_like_separator(sep_text):
            issues.append(_issue(sep_no, "invalid-separator", "Separator row is malformed or misaligned (expected cells like ---, :-:, ---:)"))
            body = block[2:]
        else:
            issues.append(_issue(sep_no, "missing-separator", "Table header is not followed by a separator row"))
            body = block[1:]
        for line_no, row_text in body:
            cells = split_row(row_text)
            if len(cells) != expected:
                issues.append(_issue(line_no, "ragged-row", "Row has different column count than header", expected, len(cells)))
    return issues


def lint_file(path):
    return lint_text(Path(path).read_text(encoding="utf-8"))


def main():
    parser = argparse.ArgumentParser(description="Lint Markdown tables for ragged rows and bad separators.")
    parser.add_argument("path", nargs="?", default="-", help="Markdown file path, or - for stdin")
    parser.add_argument("--json", dest="as_json", action="store_true", help="Emit JSON")
    args = parser.parse_args(sys.argv[1:])
    if args.path == "-":
        text = sys.stdin.read()
        issues = lint_text(text)
        source = "-"
    else:
        issues = lint_file(args.path)
        source = args.path
    if args.as_json:
        payload = {"source": source, "ok": not issues, "issues": issues}
        sys.stdout.write(json.dumps(payload, indent=2) + "\n")
    elif issues:
        for item in issues:
            sys.stdout.write(str(item["line"]) + ":" + item["code"] + ":" + item["message"] + "\n")
    else:
        sys.stdout.write("ok\n")
    sys.exit(1 if issues else 0)


if __name__ == "__main__":
    main()
