"""Check Markdown thematic breaks for mixed markers, spacing, and count.

Stdlib-only. Fenced code blocks are ignored. A candidate line is a non-blank
line whose characters are only '-', '_', '*' and whitespace, and which
contains at least one marker character.
"""
import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import List

FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
MARKERS = "-_ *"
MARKER_CHARS = "-_ *".replace(" ", "")


@dataclass
class Issue:
    line: int
    code: str
    message: str


def _fence_marker(line):
    match = FENCE_RE.match(line)
    if match is None:
        return None
    return match.group(1)


def _check_candidate(line, line_number, issues):
    stripped = line.strip()
    if not stripped:
        return
    for ch in stripped:
        if ch not in "-_ *\t":
            return
    markers = [ch for ch in stripped if ch in "-_ *".replace(" ", "")]
    if not markers:
        return
    if len(set(markers)) > 1:
        issues.append(Issue(line_number, "mixed-markers", "thematic break mixes marker characters: " + "".join(sorted(set(markers)))))
    if len(markers) < 3:
        issues.append(Issue(line_number, "too-few-markers", "thematic break has fewer than 3 markers (" + str(len(markers)) + ")"))
    positions = [i for i, ch in enumerate(stripped) if ch in "-_ *".replace(" ", "")]
    gaps = [positions[i + 1] - positions[i] - 1 for i in range(len(positions) - 1)]
    if gaps and (len(set(gaps)) > 1 or max(gaps) > 1):
        issues.append(Issue(line_number, "inconsistent-spacing", "thematic break markers are not separated by a single uniform gap"))


def lint_text(text):
    issues = []
    in_fence = False
    fence_char = ""
    fence_len = 0
    lines = text.splitlines()
    for index in range(len(lines)):
        line = lines[index]
        line_number = index + 1
        marker = _fence_marker(line)
        if marker is not None:
            if not in_fence:
                in_fence = True
                fence_char = marker[0]
                fence_len = len(marker)
            elif marker[0] == fence_char and len(marker) >= fence_len:
                in_fence = False
                fence_char = ""
                fence_len = 0
            continue
        if in_fence:
            continue
        _check_candidate(line, line_number, issues)
    return issues


def lint_file(path):
    text = Path(path).read_text(encoding="utf-8")
    return lint_text(text)


def main():
    parser = argparse.ArgumentParser(description="Lint Markdown thematic breaks.")
    parser.add_argument("files", nargs="+", help="Markdown files to check")
    args = parser.parse_args(sys.argv[1:])
    total = 0
    for name in args.files:
        try:
            issues = lint_file(name)
        except OSError as exc:
            print(str(name) + ": error: " + str(exc), file=sys.stderr)
            return 2
        for issue in issues:
            print(str(name) + ":" + str(issue.line) + ": " + issue.code + ": " + issue.message)
            total += 1
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
