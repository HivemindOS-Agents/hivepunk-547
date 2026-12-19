"""Offline linter for Markdown headings with empty or whitespace-only text.

Checks ATX headings (lines starting with 1-6 '#' characters). A heading is
reported when, after the '#' characters, there is no text, only whitespace,
or only an optional closing '#' sequence. Headings inside fenced code
blocks are ignored. Setext (underline-style) headings are not checked.

CLI: python3 empty_heading_lint.py [--json] FILE [FILE ...]
Exit codes: 0 = clean, 1 = empty headings found, 2 = unreadable/usage error.
"""
import argparse
import json
import re
import sys

BT = "`" * 3

_ATX = re.compile(r"^ {0,3}(#{1,6})(.*)$")
_FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")


def _is_fence(line):
    m = _FENCE.match(line)
    return m.group(1) if m else None


def _heading_text_content(rest):
    """Return heading text after stripping an optional closing sequence."""
    if rest is None:
        return ""
    text = rest.strip()
    if text and all(ch == "#" for ch in text):
        return ""
    text = re.sub(r"[ \t]+#+$", "", text)
    return text.strip()


def find_empty_headings(text, source="<string>"):
    """Return list of issues: dicts with line, level, source, kind."""
    issues = []
    in_fence = False
    fence_char = None
    fence_len = 0
    for lineno, line in enumerate(text.splitlines(), start=1):
        fence = _is_fence(line)
        if fence:
            if not in_fence:
                in_fence = True
                fence_char = fence[0]
                fence_len = len(fence)
            elif fence[0] == fence_char and len(fence) >= fence_len:
                in_fence = False
                fence_char = None
                fence_len = 0
            continue
        if in_fence:
            continue
        m = _ATX.match(line)
        if not m:
            continue
        level = len(m.group(1))
        remainder = m.group(2)
        # '#hashtag' (no space after hashes) is not an ATX heading.
        if remainder and remainder[0] not in " \t":
            continue
        if remainder.strip() == "":
            # No characters at all after the hashes vs. spaces/tabs only.
            kind = "empty" if remainder == "" else "whitespace-only"
            issues.append({"source": source, "line": lineno, "level": level, "kind": kind})
            continue
        content = _heading_text_content(remainder)
        if content == "":
            issues.append({"source": source, "line": lineno, "level": level, "kind": "empty"})
    return issues


def check_text(text, source="<string>"):
    return find_empty_headings(text, source=source)


def check_file(path):
    """Return (issues, error). error is None on success, else a string."""
    try:
        with open(path, "r", encoding="utf-8") as fh:
            text = fh.read()
    except (OSError, UnicodeDecodeError) as exc:
        return [], str(exc)
    return find_empty_headings(text, source=path), None


def main(argv=None):
    parser = argparse.ArgumentParser(description="Lint Markdown headings with empty text.")
    parser.add_argument("--json", action="store_true", help="Output JSON.")
    parser.add_argument("files", nargs="+", help="Markdown files to check.")
    args = parser.parse_args(argv)
    all_issues = []
    errors = []
    for path in args.files:
        issues, err = check_file(path)
        if err is not None:
            errors.append({"source": path, "error": err})
        else:
            all_issues.extend(issues)
    if args.json:
        print(json.dumps({"issues": all_issues, "errors": errors}, indent=2))
    else:
        for e in errors:
            print(f"{e['source']}: error: {e['error']}", file=sys.stderr)
        for i in all_issues:
            print(f"{i['source']}:{i['line']}: empty heading (level {i['level']}, {i['kind']})")
    if errors:
        return 2
    return 1 if all_issues else 0


if __name__ == "__main__":
    raise SystemExit(main())
