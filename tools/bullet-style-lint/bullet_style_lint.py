#!/usr/bin/env python3
"""Flag mixed markdown bullet markers (-, *, +) outside fenced code.

The first bullet marker seen in a file is treated as canonical for that
file; every later bullet using a different marker is an issue. Bullets
inside fenced code blocks (backtick or tilde fences) are ignored.
A horizontal rule such as --- or *** is not a bullet: a marker must be
followed by whitespace or end of line.
"""
import json
import re
import sys

BACKTICK_FENCE = chr(96) * 3
TILDE_FENCE = "~" * 3
MARKERS = ("-", "*", "+")

_BULLET_RE = re.compile(r"^(?P<indent>[ \t]*)(?P<marker>[-*+])(?:[ \t]+|[ \t]*$)")
_FENCE_RE = re.compile(r"^[ \t]{0,3}(?P<fence>`{3,}|~{3,})")


def _fence_char(line):
    m = _FENCE_RE.match(line)
    if not m:
        return None
    return m.group("fence")[0]


def find_mixed_bullets(text):
    """Return list of issue dicts for mixed markers in markdown text.

    Each issue: line (1-based), column (1-based, of marker), marker,
    expected (first marker), message. Empty list means clean.
    """
    issues = []
    first_marker = None
    in_fence = False
    fence_char = None
    for lineno, line in enumerate(text.splitlines(), start=1):
        ch = _fence_char(line)
        if ch is not None:
            if not in_fence:
                in_fence = True
                fence_char = ch
            elif ch == fence_char:
                in_fence = False
                fence_char = None
            continue
        if in_fence:
            continue
        m = _BULLET_RE.match(line)
        if not m:
            continue
        marker = m.group("marker")
        if first_marker is None:
            first_marker = marker
        elif marker != first_marker:
            issues.append({
                "line": lineno,
                "column": len(m.group("indent")) + 1,
                "marker": marker,
                "expected": first_marker,
                "message": "mixed bullet marker %r (first marker was %r)" % (marker, first_marker),
            })
    return issues


def check_text(text, filename="<text>"):
    """Return issues for text, each annotated with file."""
    out = []
    for issue in find_mixed_bullets(text):
        row = {"file": filename}
        row.update(issue)
        out.append(row)
    return out


def check_file(path):
    """Return (issues, error). error is None on success, else a string."""
    try:
        with open(path, "r", encoding="utf-8") as fh:
            text = fh.read()
    except FileNotFoundError:
        return [], "no such file: %s" % path
    except IsADirectoryError:
        return [], "is a directory: %s" % path
    except UnicodeDecodeError as exc:
        return [], "not valid UTF-8: %s (%s)" % (path, exc)
    except OSError as exc:
        return [], "unreadable: %s (%s)" % (path, exc)
    return check_text(text, filename=path), None


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    json_mode = False
    paths = []
    for arg in argv:
        if arg == "--json":
            json_mode = True
        elif arg in ("-h", "--help"):
            print("Usage: bullet_style_lint.py [--json] FILE [FILE ...]")
            return 0
        elif arg.startswith("-") and arg != "-":
            print("unknown option: %s" % arg, file=sys.stderr)
            return 2
        else:
            paths.append(arg)
    if not paths:
        print("Usage: bullet_style_lint.py [--json] FILE [FILE ...]", file=sys.stderr)
        return 2
    all_issues = []
    errors = []
    for path in paths:
        issues, error = check_file(path)
        if error is not None:
            errors.append({"file": path, "error": error})
            print(error, file=sys.stderr)
        else:
            all_issues.extend(issues)
    if json_mode:
        payload = {"ok": not all_issues and not errors, "issues": all_issues, "errors": errors}
        print(json.dumps(payload, indent=2))
    else:
        if errors:
            for e in errors:
                print("ERROR: %s" % e["error"], file=sys.stderr)
        for issue in all_issues:
            print("%s:%d:%d: %s" % (issue["file"], issue["line"], issue["column"], issue["message"]))
        if not all_issues and not errors:
            print("OK: %d file(s) clean" % len(paths))
    if errors:
        return 2
    return 1 if all_issues else 0


if __name__ == "__main__":
    sys.exit(main())
