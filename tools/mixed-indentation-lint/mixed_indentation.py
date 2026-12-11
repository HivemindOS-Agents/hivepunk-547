#!/usr/bin/env python3
"""mixed-indentation-lint - offline mixed indentation checker.

No network, stdlib only. Reports each line whose leading
indentation (the run of spaces and tabs before the first
non-whitespace character) contains both a tab and a space,
with file, line, 1-based column of the first leading
character that introduces the second kind, count of all
leading whitespace characters, kind mixed_indentation,
and tabs/spaces counts. Tabs-only and spaces-only leading
indentation pass. Tabs after the first non-whitespace
character are not leading indentation and pass.
Whitespace-only lines are skipped. With --strict exit 1
when a finding is found; without it findings are printed
but exit stays 0 unless the file is missing. --json emits
the full report dict.
"""
import argparse, json, os, sys
TOOL = "mixed-indentation-lint"
KIND = "mixed_indentation"

def scan_text(text, filename="", strict=False):
    findings = []
    for lineno, raw in enumerate((text or "").splitlines(), 1):
        if raw.strip(" \t") == "":
            continue
        prefix_len = len(raw) - len(raw.lstrip(" \t"))
        prefix = raw[:prefix_len]
        tabs = prefix.count("\t")
        spaces = prefix.count(" ")
        if tabs == 0 or spaces == 0:
            continue
        first = prefix[0]
        column = 1
        for i, ch in enumerate(prefix, 1):
            if ch != first:
                column = i
                break
        findings.append({"file": filename, "line": lineno, "column": column, "count": prefix_len, "kind": KIND, "tabs": tabs, "spaces": spaces})
    return {"tool": TOOL, "file": filename, "strict": bool(strict), "valid": not findings, "finding_count": len(findings), "findings": findings, "errors": []}

def scan_file(path, strict=False):
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except FileNotFoundError:
        return {"tool": TOOL, "file": str(path), "strict": bool(strict), "valid": False, "finding_count": 0, "findings": [], "errors": [{"file": str(path), "line": 0, "type": "file_not_found", "message": "file not found: %s" % path}]}
    return scan_text(text, filename=str(path), strict=strict)

def format_report(report):
    status = "PROBLEMS" if report["errors"] else ("FOUND" if report["finding_count"] else "OK")
    lines = ["%s: %s (%d findings)" % (status, report["file"], report["finding_count"])]
    for f in report["findings"]:
        lines.append("%s:%d:%d %s x%d tabs=%d spaces=%d" % (f.get("file") or report["file"], f["line"], f["column"], f["kind"], f["count"], f["tabs"], f["spaces"]))
    for e in report["errors"]:
        lines.append("ERROR: %s:%d: %s: %s" % (e.get("file") or report["file"], e.get("line", 0), e.get("type", "error"), e.get("message", "")))
    return "\n".join(lines)

def main(argv=None):
    ap = argparse.ArgumentParser(description="Offline mixed indentation checker: report lines whose leading indentation mixes tabs and spaces.")
    ap.add_argument("path", nargs="?", default="sample_data.txt", help="Text file to check (default: sample_data.txt)")
    ap.add_argument("--strict", action="store_true", help="Exit 1 when mixed indentation is found")
    ap.add_argument("--json", action="store_true", dest="as_json")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    path = args.path if os.path.exists(args.path) else os.path.join(here, args.path)
    report = scan_file(path, strict=args.strict)
    report["file"] = args.path
    for f in report["findings"]:
        f["file"] = args.path
    for e in report["errors"]:
        e["file"] = args.path
    if args.as_json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(format_report(report))
    if report["errors"]:
        return 1
    if args.strict and report["finding_count"]:
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())
