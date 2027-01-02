"""Check Markdown ordered-list numbering for jumps, duplicates and resets.

Stdlib only. Each finding is one line:
    <source>:<line>: <code>: <message>
Codes: jump | duplicate | reset
"""
import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

ITEM_RE = re.compile(r"^( *)(\d+)([.)])[ \t]+\S")
BULLET_RE = re.compile(r"^( *)([-+*])[ \t]+\S")
FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
HEADING_RE = re.compile(r"^ {0,3}#{1,6}[ \t]")


@dataclass(frozen=True)
class Issue:
    source: str
    line: int
    code: str
    message: str

    def render(self):
        return f"{self.source}:{self.line}: {self.code}: {self.message}"


def _indent(raw):
    return len(raw.expandtabs(4).replace(" ", " "))


def _indent_width(raw):
    return len(raw.expandtabs(4))


def check_text(text, source="<string>"):
    issues = []
    # indent width -> [last_number, delimiter]
    state = {}
    in_fence = False
    fence_char = ""
    for lineno, line in enumerate(text.splitlines(), start=1):
        fence = FENCE_RE.match(line)
        if fence:
            mark = fence.group(1)
            if not in_fence:
                in_fence = True
                fence_char = mark[0]
            elif mark[0] == fence_char:
                in_fence = False
            continue
        if in_fence:
            continue
        item = ITEM_RE.match(line)
        if item is not None:
            width = _indent_width(item.group(1))
            num = int(item.group(2))
            delim = item.group(3)
            # A shallower item ends any deeper lists.
            for key in [k for k in state if k > width]:
                del state[key]
            prev = state.get(width)
            if prev is not None and prev[1] != delim:
                prev = None  # delimiter change starts a fresh list
            if prev is not None:
                last = prev[0]
                if num == last:
                    issues.append(Issue(source, lineno, "duplicate",
                                        f"number {num} repeats previous item"))
                elif num < last:
                    issues.append(Issue(source, lineno, "reset",
                                        f"number resets from {last} to {num}"))
                elif num > last + 1:
                    issues.append(Issue(source, lineno, "jump",
                                        f"expected {last + 1}, found {num}"))
            state[width] = (num, delim)
            continue
        bullet = BULLET_RE.match(line)
        if bullet is not None:
            width = _indent_width(bullet.group(1))
            for key in [k for k in state if k >= width]:
                del state[key]
            continue
        if not line.strip():
            continue  # blank lines do not end a list
        width = _indent_width(line[:len(line) - len(line.lstrip())])
        if HEADING_RE.match(line):
            state.clear()
        elif width == 0:
            # Top-level non-list text ends any list at its start.
            state.clear()
        # Indented lines are treated as wrapped list content: keep state.
    return issues


def check_file(path):
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    return check_text(text, source=path)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Check Markdown ordered-list numbering.")
    parser.add_argument("files", nargs="*", help="Markdown files; '-' or none = stdin")
    args = parser.parse_args(argv)
    issues = []
    try:
        if not args.files or args.files == ["-"]:
            issues.extend(check_text(sys.stdin.read(), source="<stdin>"))
        else:
            for name in args.files:
                if name == "-":
                    issues.extend(check_text(sys.stdin.read(), source="<stdin>"))
                else:
                    issues.extend(check_file(name))
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    for issue in issues:
        print(issue.render())
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())
