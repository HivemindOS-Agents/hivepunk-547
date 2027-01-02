"""Bullet list marker linter for Markdown.

Stdlib-only checker reporting mixed/inconsistent bullet markers
at the same indent level and indent jumps between consecutive bullets.
"""
import argparse
import json
import re
import sys
from collections import OrderedDict
from pathlib import Path

BULLET_RE = re.compile(r"^([ \t]*)([-+*])[ \t]+")
MAX_STEP = 2


def _indent_width(raw):
    width = 0
    for ch in raw:
        if ch == "\t":
            width += 4 - (width % 4)
        else:
            width += 1
    return width


def check_text(text, filename="<memory>"):
    findings = []
    first_marker_by_indent = {}
    previous_indent = None
    lines = text.splitlines()
    for index, line in enumerate(lines):
        match = BULLET_RE.match(line)
        if not match:
            continue
        indent = _indent_width(match.group(1))
        marker = match.group(2)
        line_number = index + 1
        if indent in first_marker_by_indent:
            first = first_marker_by_indent[indent]
            if marker != first:
                findings.append({
                    "file": filename,
                    "line": line_number,
                    "indent": indent,
                    "marker": marker,
                    "code": "mixed-marker",
                    "message": f"marker '{marker}' differs from first marker '{first}' at indent {indent}",
                })
        else:
            first_marker_by_indent[indent] = marker
        if previous_indent is not None and indent - previous_indent > MAX_STEP:
            findings.append({
                "file": filename,
                "line": line_number,
                "indent": indent,
                "marker": marker,
                "code": "indent-jump",
                "message": f"indent jumps from {previous_indent} to {indent} spaces (step > {MAX_STEP})",
            })
        previous_indent = indent
    return findings


def check_file(path):
    return check_text(Path(path).read_text(encoding="utf-8"), filename=str(path))


def main(argv=None):
    parser = argparse.ArgumentParser(description="Lint Markdown bullet markers and indents.")
    parser.add_argument("files", nargs="*", help="Markdown files; reads stdin if none")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    args = parser.parse_args(argv)
    all_findings = []
    if args.files:
        for name in args.files:
            all_findings.extend(check_file(name))
    else:
        all_findings.extend(check_text(sys.stdin.read(), filename="<stdin>"))
    if args.format == "json":
        sys.stdout.write(json.dumps({"findings": all_findings, "count": len(all_findings)}, indent=2) + "\n")
    else:
        for item in all_findings:
            sys.stdout.write(f"{item['file']}:{item['line']}: {item['code']}: {item['message']}\n")
    return 1 if all_findings else 0


if __name__ == "__main__":
    sys.exit(main())
