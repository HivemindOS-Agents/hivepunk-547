"""Flag opening code fences with no language identifier.

A fence is a line with up to three leading spaces followed by three or more
backticks or tildes. The opening fence is flagged when the rest of the line
(info string) is empty. Closing fences are tracked with the same marker
character and at least the opening length.
"""
import argparse
import json
import sys
from pathlib import Path

BT = chr(96)


def _fence_match(line):
    """Return (column, marker, run_length, info) or None.

    column is 1-based position of the first fence character.
    Line must not be indented by four or more spaces (indented code block).
    """
    stripped = line.lstrip(" ")
    indent = len(line) - len(stripped)
    if indent > 3 or not stripped:
        return None
    if stripped[0] not in (BT, "~"):
        return None
    marker = stripped[0]
    run = 0
    while run < len(stripped) and stripped[run] == marker:
        run += 1
    if run < 3:
        return None
    info = stripped[run:].strip()
    return (indent + 1, marker, run, info)


def find_no_language_fences(text):
    """Return list of dicts {line, column, marker, fence_length} for opening
    fences with no language/info identifier. Lines are 1-based."""
    issues = []
    in_fence = False
    open_marker = None
    open_len = 0
    for lineno, line in enumerate(text.splitlines(), start=1):
        match = _fence_match(line)
        if match is None:
            continue
        column, marker, run, info = match
        if not in_fence:
            if not info:
                issues.append({
                    "line": lineno,
                    "column": column,
                    "marker": marker,
                    "fence_length": run,
                })
            in_fence = True
            open_marker = marker
            open_len = run
        else:
            # Closing fence: same marker, run >= opening, empty info.
            if marker == open_marker and run >= open_len and not info:
                in_fence = False
                open_marker = None
                open_len = 0
    return issues


def check_file(path):
    """Return (issues_with_path, error_or_None). Unreadable -> error string."""
    p = Path(path)
    try:
        if p.is_dir():
            return None, "is a directory"
        text = p.read_text(encoding="utf-8")
    except FileNotFoundError:
        return None, "no such file"
    except IsADirectoryError:
        return None, "is a directory"
    except UnicodeDecodeError:
        return None, "not valid UTF-8"
    except OSError as exc:
        return None, str(exc)
    issues = []
    for issue in find_no_language_fences(text):
        issues.append({"path": str(path), **issue})
    return issues, None


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Flag opening code fences with no language identifier.")
    parser.add_argument("files", nargs="+", help="Markdown/text files to check")
    parser.add_argument("--json", action="store_true", help="Output JSON")
    parser.add_argument("--allow-no-language", action="store_true",
                        help="Allow fences with no language (never flag them)")
    args = parser.parse_args(argv)

    all_issues = []
    unreadable = False
    for path in args.files:
        issues, error = check_file(path)
        if error is not None:
            unreadable = True
            print(f"{path}: error: {error}", file=sys.stderr)
            continue
        if not args.allow_no_language:
            all_issues.extend(issues)

    if args.json:
        print(json.dumps(all_issues, indent=2))
    else:
        for issue in all_issues:
            print(f"{issue['path']}:{issue['line']}:{issue['column']}: "
                  f"opening fence with no language identifier")

    if unreadable:
        return 2
    if all_issues:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
