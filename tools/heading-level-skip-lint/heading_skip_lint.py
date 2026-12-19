#!/usr/bin/env python3
"""Offline Markdown heading-level skip linter.

Detects heading-level skips such as h1 followed by h3.
ATX headings (# to ######) are checked; headings inside fenced
code blocks are ignored. The first heading is checked against
level 0, so a document starting at h2 is reported as a skip.
Decreases (e.g. h3 to h1) and single-step increases are fine.

CLI exit codes: 0 = no skips, 1 = skips found, 2 = unreadable file.
"""
import argparse
import json
import sys
from pathlib import Path


def _fence_marker(line):
    stripped = line.lstrip()
    for marker in ("`" * 3, "~" * 3):
        if stripped.startswith(marker):
            return marker[0]
    return None


def find_skips(text):
    """Return list of dicts: {line, previous, level, text}."""
    skips = []
    previous = 0
    in_fence = None
    lines = text.splitlines()
    for lineno, line in enumerate(lines, 1):
        marker = _fence_marker(line)
        if marker is not None:
            if in_fence is None:
                in_fence = marker
            elif marker == in_fence:
                in_fence = None
            continue
        if in_fence is not None:
            continue
        stripped = line.lstrip()
        if not stripped.startswith("#"):
            continue
        level = 0
        while level < len(stripped) and stripped[level] == "#":
            level += 1
        if level > 6:
            continue
        rest = stripped[level:]
        if rest and not rest[0].isspace():
            continue  # e.g. '#hashtag' is not a heading
        title = rest.strip().strip("#").strip()
        if level > previous + 1:
            skips.append({
                "line": lineno,
                "previous": previous,
                "level": level,
                "text": title,
            })
        previous = level
    return skips


def check_file(path):
    """Return (skips, error). error is None on success."""
    try:
        text = Path(path).read_text(encoding="utf-8")
    except OSError as exc:
        return None, str(exc)
    except UnicodeDecodeError as exc:
        return None, str(exc)
    return find_skips(text), None


def main(argv=None):
    parser = argparse.ArgumentParser(description="Lint Markdown heading-level skips.")
    parser.add_argument("files", nargs="+", help="Markdown files to check")
    parser.add_argument("--json", action="store_true", help="emit JSON results")
    args = parser.parse_args(argv)
    results = []
    exit_code = 0
    for name in args.files:
        skips, error = check_file(name)
        if error is not None:
            results.append({"file": name, "error": error, "skips": []})
            exit_code = 2
        else:
            results.append({"file": name, "error": None, "skips": skips})
            if skips and exit_code == 0:
                exit_code = 1
    if args.json:
        print(json.dumps(results, indent=2))
    else:
        for r in results:
            if r["error"] is not None:
                print(f"{r['file']}: error: {r['error']}", file=sys.stderr)
            for s in r["skips"]:
                print(f"{r['file']}:{s['line']}: heading skip h{s['previous']} -> h{s['level']}: {s['text']}")
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
