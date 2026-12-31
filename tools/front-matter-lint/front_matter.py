"""Validate Markdown YAML front matter (flat key: value lines)."""
import argparse
import json
import re
import sys
from pathlib import Path

KEY_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_-]*)\s*:\s*(.*)$")
FENCES = ("---", "...")


def _strip_value(raw):
    value = raw.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("\"", "'"):
        return value[1:-1]
    return value


def _issue(line, code, message, key=None):
    item = {"line": line, "code": code, "message": message}
    if key is not None:
        item["key"] = key
    return item


def parse_text(text, required=("title", "date")):
    required = tuple(required)
    lines = text.splitlines()
    issues = []
    data = {}
    if not lines or lines[0].strip() not in FENCES:
        issues.append(_issue(1, "no_front_matter", "file does not start with a front-matter fence (---)"))
        return {"valid": False, "issues": issues, "front_matter": None, "file": "<memory>"}
    closing = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() in FENCES:
            closing = idx
            break
    if closing is None:
        issues.append(_issue(1, "missing_closing_fence", "front matter has no closing fence (---)"))
        body_end = len(lines)
    else:
        body_end = closing
    seen = {}
    for idx in range(1, body_end):
        lineno = idx + 1
        raw = lines[idx]
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if raw[0] in (" ", "\t"):
            continue
        match = KEY_RE.match(raw)
        if match is None:
            issues.append(_issue(lineno, "malformed_line", "line is not a flat 'key: value' pair: " + stripped))
            continue
        key = match.group(1)
        value = _strip_value(match.group(2))
        if key in seen:
            issues.append(_issue(lineno, "duplicate_key", "duplicate key '" + key + "' (first on line " + str(seen[key]) + ")", key))
            continue
        seen[key] = lineno
        data[key] = value
        if key in required and value == "":
            issues.append(_issue(lineno, "empty_required_field", "required field '" + key + "' is empty", key))
    if closing is not None:
        for key in required:
            if key not in data:
                issues.append(_issue(1, "missing_required_field", "required field '" + key + "' is missing", key))
    return {"valid": not issues, "issues": issues, "front_matter": data, "file": "<memory>"}


def validate_text(text, required=("title", "date")):
    return parse_text(text, required)


def validate_file(path, required=("title", "date")):
    path_obj = Path(path)
    try:
        text = path_obj.read_text(encoding="utf-8")
    except OSError as exc:
        report = {"valid": False, "issues": [_issue(0, "read_error", str(exc))], "front_matter": None, "file": str(path)}
        return report
    report = parse_text(text, required)
    report["file"] = str(path)
    return report


def format_text(report):
    lines = []
    lines.append(str(report["file"]) + ": " + ("OK" if report["valid"] else "INVALID"))
    for item in report["issues"]:
        lines.append(str(item["line"]) + ": " + item["code"] + ": " + item["message"])
    return "\n".join(lines) + "\n"


def format_json(report):
    return json.dumps(report, indent=2, ensure_ascii=False) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description="Validate Markdown YAML front matter")
    parser.add_argument("files", nargs="+", help="Markdown files to check")
    parser.add_argument("--require", default="title,date", help="comma-separated required keys (default: title,date)")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args(argv)
    required = tuple(part.strip() for part in args.require.split(",") if part.strip())
    reports = [validate_file(name, required) for name in args.files]
    if args.format == "json":
        sys.stdout.write(json.dumps(reports, indent=2, ensure_ascii=False) + "\n")
    else:
        for report in reports:
            sys.stdout.write(format_text(report))
    return 0 if all(item["valid"] for item in reports) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
