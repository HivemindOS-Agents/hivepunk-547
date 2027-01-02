"""Check Markdown for multiple consecutive blank lines and trailing blank lines at EOF.

Stdlib only. Blank lines inside fenced code blocks are ignored for the
consecutive-blank rule.
"""

import argparse
import sys
from pathlib import Path

RULE_CONSECUTIVE = "multiple-consecutive-blank-lines"
RULE_TRAILING = "trailing-blank-lines-at-eof"

_FENCE = "`" * 3
_TILDE_FENCE = "~" * 3


def _is_fence(line):
    stripped = line.lstrip()
    return stripped.startswith(_FENCE) or stripped.startswith(_TILDE_FENCE)


def check_text(text, max_consecutive=1):
    """Return a list of findings for *text*.

    Each finding is a dict with keys: line (1-based int), rule (str),
    message (str). Empty list means clean.
    """
    findings = []
    if text == "":
        return findings
    lines = text.splitlines()
    in_fence = False
    run_start = None
    run_length = 0

    def flush_run():
        if run_start is not None and run_length > max_consecutive:
            findings.append(
                {
                    "line": run_start,
                    "rule": RULE_CONSECUTIVE,
                    "message": f"{run_length} consecutive blank lines (max allowed: {max_consecutive})",
                }
            )

    for index, line in enumerate(lines):
        lineno = index + 1
        if _is_fence(line):
            flush_run()
            run_start = None
            run_length = 0
            in_fence = not in_fence
            continue
        if line.strip() == "":
            if in_fence:
                continue
            if run_start is None:
                run_start = lineno
                run_length = 1
            else:
                run_length += 1
        else:
            flush_run()
            run_start = None
            run_length = 0
    flush_run()

    # Trailing blank lines at EOF: count blank lines at the end.
    # "a\n" -> splitlines ["a"] -> 0 trailing. "a\n\n" -> ["a", ""] -> 1.
    if not in_fence:
        trailing = 0
        for line in reversed(lines):
            if line.strip() == "":
                trailing += 1
            else:
                break
        if trailing >= 1:
            findings.append(
                {
                    "line": len(lines) - trailing + 1,
                    "rule": RULE_TRAILING,
                    "message": f"{trailing} trailing blank line(s) at end of file",
                }
            )
    return findings


def check_file(path, max_consecutive=1):
    """Return findings for the file at *path* (a string)."""
    text = Path(path).read_text(encoding="utf-8")
    return check_text(text, max_consecutive=max_consecutive)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Check Markdown for multiple consecutive blank lines and trailing blank lines at EOF."
    )
    parser.add_argument("paths", nargs="+", help="Markdown file(s) to check")
    parser.add_argument(
        "--max-consecutive",
        type=int,
        default=1,
        help="maximum allowed consecutive blank lines (default: 1)",
    )
    args = parser.parse_args(argv)
    if args.max_consecutive < 0:
        parser.error("--max-consecutive must be >= 0")
    found_any = False
    exit_code = 0
    for path in args.paths:
        try:
            findings = check_file(path, max_consecutive=args.max_consecutive)
        except OSError as exc:
            print(f"{path}: error: {exc}", file=sys.stderr)
            exit_code = 2
            continue
        except UnicodeDecodeError as exc:
            print(f"{path}: error: invalid UTF-8: {exc}", file=sys.stderr)
            exit_code = 2
            continue
        for finding in findings:
            found_any = True
            print(f"{path}:{finding['line']}: {finding['rule']}: {finding['message']}")
    if exit_code == 0 and found_any:
        exit_code = 1
    return exit_code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
