"""Check Markdown for inconsistent emphasis markers (* vs _ and ** vs __).

Stdlib only. Fenced code blocks and inline code spans are ignored.
The first marker seen for each level (single or strong) sets the expected
style; later markers of the other character are reported. Each emphasised
pair is reported once, at its closing marker.
"""
import argparse
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Finding:
    line: int
    column: int
    code: str
    message: str
    source: str = "<text>"


def _fence_marker(stripped):
    backtick = "`" * 3
    tilde = "~" * 3
    if stripped.startswith(backtick):
        return ("`", len(stripped) - len(stripped.lstrip("`")))
    if stripped.startswith(tilde):
        return ("~", len(stripped) - len(stripped.lstrip("~")))
    return None


def _strip_code_spans(line):
    chars = list(line)
    i = 0
    n = len(line)
    while i < n:
        if line[i] != "`":
            i += 1
            continue
        j = i
        while j < n and line[j] == "`":
            j += 1
        run = j - i
        k = j
        closing_end = -1
        while k < n:
            if line[k] == "`":
                m = k
                while m < n and line[m] == "`":
                    m += 1
                if m - k == run:
                    closing_end = m
                    break
                k = m
            else:
                k += 1
        if closing_end == -1:
            i = j
            continue
        for p in range(i, closing_end):
            chars[p] = " "
        i = closing_end
    return "".join(chars)


def _is_escaped(line, pos):
    count = 0
    k = pos - 1
    while k >= 0 and line[k] == "\\":
        count += 1
        k -= 1
    return count % 2 == 1


def _runs(line, line_no):
    found = []
    leading = len(line) - len(line.lstrip(" "))
    i = 0
    n = len(line)
    while i < n:
        ch = line[i]
        if ch not in "*_" or _is_escaped(line, i):
            i += 1
            continue
        j = i
        while j < n and line[j] == ch:
            j += 1
        run = j - i
        prev = line[i - 1] if i > 0 else ""
        nxt = line[j] if j < n else ""
        if run == 1:
            is_list = ch == "*" and i == leading and (nxt in " \t" or nxt == "")
            intra_word = ch == "_" and prev.isalnum() and nxt.isalnum()
            flanking = (prev in " \t" or prev == "") and (nxt in " \t" or nxt == "")
            if not is_list and not intra_word and not flanking:
                found.append((line_no, i + 1, ch, "em"))
        elif run == 2:
            flanking = (prev in " \t" or prev == "") and (nxt in " \t" or nxt == "")
            intra_word = ch == "_" and prev.isalnum() and nxt.isalnum()
            if not flanking and not intra_word:
                found.append((line_no, i + 1, ch, "strong"))
        i = j
    return found


def _pairs(runs):
    pairs = []
    pending = {}
    for run in runs:
        line_no, col, ch, kind = run
        key = (kind, ch)
        if key in pending:
            opening = pending[key]
            pairs.append((opening, run))
            del pending[key]
        else:
            pending[key] = run
    pairs.sort(key=lambda pair: (pair[0][0], pair[0][1]))
    return pairs


def check_text(text, source="<text>"):
    findings = []
    runs = []
    in_fence = False
    fence_char = ""
    fence_len = 0
    lines = text.splitlines()
    for idx, raw in enumerate(lines):
        line_no = idx + 1
        marker = _fence_marker(raw.lstrip(" "))
        if in_fence:
            if marker is not None and marker[0] == fence_char and marker[1] >= fence_len:
                in_fence = False
            continue
        if marker is not None:
            in_fence = True
            fence_char = marker[0]
            fence_len = marker[1]
            continue
        clean = _strip_code_spans(raw)
        runs.extend(_runs(clean, line_no))
    first = {}
    for opening, closing in _pairs(runs):
        line_no, col, ch, kind = opening
        close_line, close_col = closing[0], closing[1]
        if kind not in first:
            first[kind] = ch
            continue
        if ch != first[kind]:
            if kind == "em":
                code = "mixed-emphasis-marker"
                msg = "single emphasis uses '" + ch + "' but first style was '" + first[kind] + "'"
            else:
                code = "mixed-strong-marker"
                msg = "strong emphasis uses '" + ch + "' but first style was '" + first[kind] + "'"
            findings.append(Finding(close_line, close_col, code, msg, source))
    findings.sort(key=lambda f: (f.line, f.column, f.code))
    return findings


def check_file(path):
    text = Path(path).read_text(encoding="utf-8")
    return check_text(text, source=str(path))


def main(argv):
    parser = argparse.ArgumentParser(description="Check Markdown emphasis markers for * vs _ and ** vs __ mixing.")
    parser.add_argument("files", nargs="+", help="Markdown files to check")
    args = parser.parse_args(argv)
    total = 0
    for name in args.files:
        try:
            results = check_file(name)
        except OSError as exc:
            print(str(name) + ": error: " + str(exc), file=sys.stderr)
            return 2
        for f in results:
            print(str(f.source) + ":" + str(f.line) + ":" + str(f.column) + ": " + f.code + ": " + f.message)
            total += 1
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
