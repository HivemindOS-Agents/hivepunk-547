"""Flag lines longer than a configurable limit, ignoring fenced code blocks.

Exit codes: 0 = clean, 1 = issues found, 2 = unreadable / usage error.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

DEFAULT_MAX_LEN = 80
BACKTICK_FENCE = "`" * 3
TILDE_FENCE = "~" * 3


def _fence_marker(stripped):
    """Return (char, length) if a stripped line starts with a fence, else None."""
    for fence in (BACKTICK_FENCE, TILDE_FENCE):
        if stripped.startswith(fence):
            char = fence[0]
            length = 0
            for ch in stripped:
                if ch == char:
                    length += 1
                else:
                    break
            return char, length
    return None


def find_long_lines(text, max_len=DEFAULT_MAX_LEN, filename="<string>"):
    """Return findings for lines in *text* longer than *max_len*.

    Lines inside fenced code blocks (and the fence lines themselves)
    are ignored. Length is the character count excluding the trailing
    newline / carriage return. Each finding is a dict with keys:
    file, line (1-based), column (limit+1), length, limit, text, kind.
    """
    if max_len < 1:
        raise ValueError("max_len must be >= 1")
    findings = []
    in_fence = False
    fence_char = ""
    fence_len = 0
    for lineno, raw in enumerate(text.splitlines(), start=1):
        stripped = raw.lstrip()
        marker = _fence_marker(stripped)
        if in_fence:
            if marker and marker[0] == fence_char and marker[1] >= fence_len:
                in_fence = False
            continue
        if marker:
            in_fence = True
            fence_char, fence_len = marker
            continue
        if len(raw) > max_len:
            findings.append({
                "file": filename,
                "line": lineno,
                "column": max_len + 1,
                "length": len(raw),
                "limit": max_len,
                "text": raw,
                "kind": "long_line",
            })
    return findings


def scan_file(path, max_len=DEFAULT_MAX_LEN):
    """Read *path* and return its findings. Raises OSError if unreadable."""
    text = Path(path).read_text(encoding="utf-8", errors="strict")
    return find_long_lines(text, max_len=max_len, filename=str(path))


def format_report(findings):
    lines = []
    for f in findings:
        lines.append(
            f"{f['file']}:{f['line']}:{f['column']}: {f['kind']}: "
            f"length {f['length']} exceeds limit {f['limit']}"
        )
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Flag lines over a configurable maximum length, ignoring fenced code blocks."
    )
    parser.add_argument("files", nargs="*", help="Files to check")
    parser.add_argument("--max-len", type=int, default=DEFAULT_MAX_LEN,
                        help=f"Maximum allowed line length (default: {DEFAULT_MAX_LEN})")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args(argv)

    if args.max_len < 1:
        parser.error("--max-len must be >= 1")
    if not args.files:
        if args.json:
            print(json.dumps({"ok": False, "limit": args.max_len, "issues": [],
                              "errors": ["no files given"]}, indent=2))
        else:
            print("error: no files given", file=sys.stderr)
        return 2

    all_findings = []
    errors = []
    for name in args.files:
        try:
            all_findings.extend(scan_file(name, max_len=args.max_len))
        except (OSError, UnicodeDecodeError) as exc:
            errors.append(f"{name}: {exc}")

    if args.json:
        print(json.dumps({
            "ok": not all_findings and not errors,
            "limit": args.max_len,
            "files": list(args.files),
            "issues": all_findings,
            "errors": errors,
        }, indent=2))
    else:
        report = format_report(all_findings)
        if report:
            print(report)
        for err in errors:
            print(f"error: {err}", file=sys.stderr)

    if errors:
        return 2
    if all_findings:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
