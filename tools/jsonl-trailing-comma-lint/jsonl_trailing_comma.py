"""Validate JSONL files for trailing commas and blank lines."""
import argparse
import json
import sys
from pathlib import Path


def find_trailing_commas(line):
    found = []
    in_string = False
    escaped = False
    index = 0
    length = len(line)
    while index < length:
        ch = line[index]
        if in_string:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_string = False
            index = index + 1
        elif ch == '"':
            in_string = True
            index = index + 1
        elif ch == ",":
            ahead = index + 1
            while ahead < length and line[ahead] in " \t":
                ahead = ahead + 1
            if ahead < length and line[ahead] in "}]":
                found.append({"kind": "trailing_comma", "column": index + 1, "context": line[index:ahead + 1]})
            index = index + 1
        else:
            index = index + 1
    return found


def check_line(line, number, allow_blank=False):
    issues = []
    if line.strip() == "":
        if not allow_blank:
            issues.append({"line": number, "kind": "blank_line", "detail": "blank line"})
        return issues
    trailing = find_trailing_commas(line)
    for item in trailing:
        issues.append({"line": number, "kind": item["kind"], "column": item["column"], "detail": item["context"]})
    if trailing:
        return issues
    try:
        json.loads(line)
    except json.JSONDecodeError as err:
        issues.append({"line": number, "kind": "invalid_json", "column": err.colno, "detail": err.msg})
    return issues


def validate_text(text, allow_blank=False):
    lines = text.splitlines()
    issues = []
    for position, line in enumerate(lines):
        issues.extend(check_line(line, position + 1, allow_blank))
    return {"file": "<text>", "lines": len(lines), "ok": len(issues) == 0, "issues": issues}


def validate_file(path_text, allow_blank=False):
    path = Path(path_text)
    text = path.read_text(encoding="utf-8")
    result = validate_text(text, allow_blank)
    result["file"] = path_text
    return result


def format_text(result):
    rows = []
    rows.append(str(result["file"]) + ": " + str(result["lines"]) + " lines, " + str(len(result["issues"])) + " issue(s), ok=" + str(result["ok"]))
    for issue in result["issues"]:
        rows.append("  line " + str(issue["line"]) + " " + issue["kind"] + " col " + str(issue.get("column", "")) + " " + issue["detail"])
    return "\n".join(rows) + "\n"


def main(argv):
    parser = argparse.ArgumentParser(description="Lint JSONL files for trailing commas and blank lines")
    parser.add_argument("path", help="JSONL file to check")
    parser.add_argument("--json", action="store_true", help="emit JSON")
    parser.add_argument("--allow-blank", action="store_true", help="do not flag blank lines")
    args = parser.parse_args(argv)
    try:
        result = validate_file(args.path, args.allow_blank)
    except OSError as err:
        sys.stderr.write("error: " + str(err) + "\n")
        return 2
    if args.json:
        sys.stdout.write(json.dumps(result, indent=2) + "\n")
    else:
        sys.stdout.write(format_text(result))
    if result["ok"]:
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
