#!/usr/bin/env python3
"""jsonl-required-keys - offline JSONL required-key checker.

No network, stdlib only. Verifies each non-empty line is valid
JSON, that required keys are present in each object, and reports
file/line errors for blank keys (empty or whitespace-only) and
duplicate keys (detected via object_pairs_hook, so duplicates
normally lost by json parsing are still seen). Blank lines are
skipped. Exit 0 when valid, else 1.
"""
import argparse, json, os, sys
TOOL = "jsonl-required-keys"

def normalize_required(required):
    out = []
    for item in required or []:
        for part in str(item).split(","):
            part = part.strip()
            if part and part not in out:
                out.append(part)
    return out

def _parse_line(line):
    duplicates = []
    blank_keys = []
    def hook(pairs):
        keys = [k for k, _v in pairs]
        seen = set()
        for k in keys:
            if k in seen and k not in duplicates:
                duplicates.append(k)
            seen.add(k)
            if isinstance(k, str) and k.strip() == "" and k not in blank_keys:
                blank_keys.append(k)
        return dict(pairs)
    value = json.loads(line, object_pairs_hook=hook)
    return value, duplicates, blank_keys

def check_text(text, required=(), filename=""):
    required = normalize_required(list(required))
    errors = []
    invalid_json_lines = []
    missing_key_lines = []
    blank_key_lines = []
    duplicate_key_lines = []
    record_count = 0
    blank_line_count = 0
    for lineno, line in enumerate((text or "").splitlines(), 1):
        if line.strip() == "":
            blank_line_count += 1
            continue
        record_count += 1
        try:
            value, duplicates, blank_keys = _parse_line(line)
        except Exception as e:
            invalid_json_lines.append(lineno)
            errors.append({"file": filename, "line": lineno, "type": "invalid_json", "message": "invalid JSON: %s" % e, "keys": []})
            continue
        if duplicates:
            duplicate_key_lines.append(lineno)
            errors.append({"file": filename, "line": lineno, "type": "duplicate_key", "message": "duplicate keys: " + ", ".join(repr(k) for k in duplicates), "keys": duplicates})
        if blank_keys:
            blank_key_lines.append(lineno)
            errors.append({"file": filename, "line": lineno, "type": "blank_key", "message": "blank keys present", "keys": blank_keys})
        if not isinstance(value, dict):
            errors.append({"file": filename, "line": lineno, "type": "not_object", "message": "not a JSON object: %s" % type(value).__name__, "keys": []})
            if required:
                missing_key_lines.append(lineno)
                errors.append({"file": filename, "line": lineno, "type": "missing_keys", "message": "missing keys: " + ", ".join(required), "keys": list(required)})
            continue
        missing = [k for k in required if k not in value]
        if missing:
            missing_key_lines.append(lineno)
            errors.append({"file": filename, "line": lineno, "type": "missing_keys", "message": "missing keys: " + ", ".join(missing), "keys": missing})
    return {"tool": TOOL, "file": filename, "valid": not errors, "required": required, "record_count": record_count, "blank_line_count": blank_line_count, "invalid_json_lines": invalid_json_lines, "missing_key_lines": missing_key_lines, "blank_key_lines": blank_key_lines, "duplicate_key_lines": duplicate_key_lines, "errors": errors}

def check_file(path, required=()):
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except FileNotFoundError:
        req = normalize_required(list(required))
        return {"tool": TOOL, "file": str(path), "valid": False, "required": req, "record_count": 0, "blank_line_count": 0, "invalid_json_lines": [], "missing_key_lines": [], "blank_key_lines": [], "duplicate_key_lines": [], "errors": [{"file": str(path), "line": 0, "type": "file_not_found", "message": "file not found: %s" % path, "keys": []}]}
    return check_text(text, required, filename=str(path))

def format_report(report):
    lines = []
    if report["valid"]:
        lines.append("OK: %s (%d records)" % (report["file"], report["record_count"]))
    else:
        lines.append("INVALID: %s" % report["file"])
        for e in report["errors"]:
            loc = "%s:%d" % (e.get("file") or report["file"], e.get("line", 0))
            lines.append("ERROR: %s: %s: %s" % (loc, e.get("type", "error"), e.get("message", "")))
    return "\n".join(lines)

def main(argv=None):
    ap = argparse.ArgumentParser(description="Offline JSONL checker: valid JSON per non-empty line, required keys present, no blank or duplicate keys.")
    ap.add_argument("path", nargs="?", default="sample_data.jsonl", help="JSONL file to check (default: sample_data.jsonl)")
    ap.add_argument("--require", action="append", default=[], metavar="KEY", help="Required key; repeat or comma-separate")
    ap.add_argument("--json", action="store_true", dest="as_json")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    path = args.path if os.path.exists(args.path) else os.path.join(here, args.path)
    report = check_file(path, args.require)
    report["file"] = args.path
    for e in report["errors"]:
        e["file"] = args.path
    if args.as_json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(format_report(report))
    return 0 if report["valid"] else 1

if __name__ == "__main__":
    sys.exit(main())
