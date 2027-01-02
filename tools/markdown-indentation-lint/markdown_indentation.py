"""Check Markdown indentation: tabs, mixed indentation, width not multiple of 4."""
import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

_FENCE_RE = re.compile(r"^( {0,3})(`{3,}|~{3,})")


@dataclass
class Issue:
    line: int
    column: int
    code: str
    message: str


def _fence_marker(line):
    m = _FENCE_RE.match(line)
    if m is None:
        return None
    return m.group(2)


def lint_text(text):
    issues = []
    in_fence = False
    fence_char = ""
    fence_len = 0
    lines = text.splitlines()
    for idx in range(len(lines)):
        line = lines[idx]
        lineno = idx + 1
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
        # tab-character: first tab anywhere on the line. A tab inside the
        # leading whitespace is reported at column 1 (start of the
        # indentation); a tab after content keeps its character column.
        tab_at = line.find("\t")
        if tab_at != -1:
            before = line[:tab_at]
            if before.strip(" \t") == "":
                column = 1
            else:
                column = tab_at + 1
            issues.append(Issue(lineno, column, "tab-character", "tab character found; use spaces for indentation"))
        # leading whitespace
        stripped = line.lstrip(" \t")
        leading = line[: len(line) - len(stripped)]
        if not leading or not stripped:
            continue
        has_tab = "\t" in leading
        has_space = " " in leading
        if has_tab and has_space:
            issues.append(Issue(lineno, 1, "mixed-indentation", "leading indentation mixes spaces and tabs"))
        elif has_space and not has_tab:
            width = len(leading)
            if width % 4 != 0:
                issues.append(Issue(lineno, 1, "indentation-width", "indentation width %d is not a multiple of 4 spaces" % width))
    return issues


def lint_file(path):
    text = Path(path).read_text(encoding="utf-8")
    return lint_text(text)


def format_issue(path, issue):
    return "%s:%d:%d: %s %s" % (path, issue.line, issue.column, issue.code, issue.message)


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]
    parser = argparse.ArgumentParser(description="Check Markdown indentation (tabs, mixed indentation, width not a multiple of 4 spaces).")
    parser.add_argument("files", nargs="+", help="Markdown files to check")
    args = parser.parse_args(argv)
    found = 0
    for path in args.files:
        try:
            issues = lint_file(path)
        except OSError as exc:
            print("%s: error: %s" % (path, exc), file=sys.stderr)
            return 2
        for issue in issues:
            print(format_issue(path, issue))
            found += 1
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
