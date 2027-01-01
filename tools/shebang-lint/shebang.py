"""Offline stdlib validator for shebang lines."""

import argparse
import json
import sys
from pathlib import Path


def _finding(line, column, code, message):
    return {"line": line, "column": column, "code": code, "message": message}


def validate_text(text, require_shebang=True, allow_env=True):
    findings = []
    if text == "":
        if require_shebang:
            findings.append(_finding(1, 1, "MISSING_SHEBANG", "empty text has no shebang line"))
        return findings
    lines = text.splitlines()
    first = lines[0] if lines else ""
    stripped = first.lstrip(" \t")
    if stripped.startswith("#!") and not first.startswith("#!"):
        findings.append(_finding(1, len(first) - len(stripped) + 1, "LEADING_WHITESPACE", "shebang must start at column 1 with no leading whitespace"))
    elif first.startswith("#!"):
        rest = first[2:]
        tokens = rest.split()
        if not tokens:
            findings.append(_finding(1, 3, "EMPTY_SHEBANG", "shebang line names no interpreter"))
        elif not tokens[0].startswith("/"):
            findings.append(_finding(1, 3, "MALFORMED_SHEBANG", "interpreter must be an absolute path or /usr/bin/env form"))
        elif tokens[0].endswith("/env") or tokens[0] == "/usr/bin/env":
            if not allow_env:
                findings.append(_finding(1, 3, "ENV_NOT_ALLOWED", "env shebang is not allowed by --disallow-env"))
            if len(tokens) < 2:
                findings.append(_finding(1, 3, "MALFORMED_SHEBANG", "env shebang must name a program after env"))
            elif tokens[1].startswith("-"):
                findings.append(_finding(1, 3, "MALFORMED_SHEBANG", "env shebang program must not start with '-'"))
    elif require_shebang:
        findings.append(_finding(1, 1, "MISSING_SHEBANG", "first line must start with #!"))
    for idx, line in enumerate(lines[1:], start=2):
        if line.startswith("#!"):
            findings.append(_finding(idx, 1, "DUPLICATE_SHEBANG", "duplicate shebang line; only the first line may be a shebang"))
        else:
            s = line.lstrip(" \t")
            if s.startswith("#!"):
                findings.append(_finding(idx, len(line) - len(s) + 1, "DUPLICATE_SHEBANG", "duplicate shebang-like line after the first line"))
    findings.sort(key=lambda f: (f["line"], f["column"], f["code"]))
    return findings


def validate_file(path, require_shebang=True, allow_env=True):
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    return validate_text(text, require_shebang=require_shebang, allow_env=allow_env)


def format_text(findings, name="<stdin>"):
    if not findings:
        return name + ": ok"
    out = []
    for f in findings:
        out.append(f"{name}:{f['line']}:{f['column']}: {f['code']}: {f['message']}")
    return "\n".join(out)


def format_json(findings, name="<stdin>"):
    return json.dumps({"file": name, "count": len(findings), "findings": findings}, indent=2, sort_keys=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Validate shebang lines in a file or stdin.")
    parser.add_argument("file", nargs="?", default=None)
    parser.add_argument("--no-require", action="store_true", help="do not require a shebang")
    parser.add_argument("--disallow-env", action="store_true", help="disallow /usr/bin/env shebangs")
    parser.add_argument("--json", action="store_true", help="emit JSON")
    args = parser.parse_args(argv)
    if args.file:
        name = args.file
        findings = validate_file(args.file, require_shebang=not args.no_require, allow_env=not args.disallow_env)
    else:
        name = "<stdin>"
        text = sys.stdin.read()
        findings = validate_text(text, require_shebang=not args.no_require, allow_env=not args.disallow_env)
    if args.json:
        print(format_json(findings, name))
    else:
        print(format_text(findings, name))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
