#!/usr/bin/env python3
"""final-newline-lint - offline final newline checker.

No network, stdlib only. Reports files with no final
newline and files with extra trailing blank lines beyond
the single final newline, with file, line, column, count
and kind. Kinds: no_final_newline (line and column point
just after the last character, count 1) and
extra_trailing_blank_lines (line is the first extra
blank line, column 1, count is the number of extra
trailing blank lines). Empty text passes. With the
allow-extra flag extra trailing blank lines pass, but a
missing final newline is still reported. With strict exit
1 when a finding is found; without it findings are
printed but exit stays 0 unless the file is missing.
The json flag emits the full report dict.
"""
import argparse, json, os, sys
TOOL = "final-newline-lint"

def scan_text(text, filename="", allow_extra=False, strict=False):
    findings = []
    text = text or ""
    if text != "":
        if not text.endswith("\n"):
            last = text.rsplit("\n", 1)[-1]
            findings.append({"file": filename, "line": text.count("\n") + 1, "column": len(last) + 1, "count": 1, "kind": "no_final_newline", "allow_extra": bool(allow_extra)})
        elif not allow_extra:
            body = text[:-1]
            lines = body.split("\n")
            extra = 0
            for raw in reversed(lines):
                if raw.strip() == "":
                    extra += 1
                else:
                    break
            # A file that is only newlines: lines are all blank,
            # but the final newline itself is not extra.
            if extra == len(lines) and len(lines) > 1:
                extra = len(lines) - 1
                first_extra = 1
            elif extra:
                first_extra = len(lines) - extra + 1
            else:
                first_extra = 0
            if extra:
                # Single blank line from a lone newline is not extra.
                if text == "\n":
                    extra = 0
            if extra:
                findings.append({"file": filename, "line": first_extra, "column": 1, "count": extra, "kind": "extra_trailing_blank_lines", "allow_extra": bool(allow_extra)})
    return {"tool": TOOL, "file": filename, "strict": bool(strict), "valid": not findings, "allow_extra": bool(allow_extra), "finding_count": len(findings), "findings": findings, "errors": []}

def scan_file(path, allow_extra=False, strict=False):
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except FileNotFoundError:
        return {"tool": TOOL, "file": str(path), "strict": bool(strict), "valid": False, "allow_extra": bool(allow_extra), "finding_count": 0, "findings": [], "errors": [{"file": str(path), "line": 0, "type": "file_not_found", "message": "file not found: %s" % path}]}
    return scan_text(text, filename=str(path), allow_extra=allow_extra, strict=strict)

def format_report(report):
    status = "PROBLEMS" if report["errors"] else ("FOUND" if report["finding_count"] else "OK")
    lines = ["%s: %s (%d findings)" % (status, report["file"], report["finding_count"])]
    for f in report["findings"]:
        lines.append("%s:%d:%d %s x%d" % (f.get("file") or report["file"], f["line"], f["column"], f["kind"], f["count"]))
    for e in report["errors"]:
        lines.append("ERROR: %s:%d: %s: %s" % (e.get("file") or report["file"], e.get("line", 0), e.get("type", "error"), e.get("message", "")))
    return "\n".join(lines)

def main(argv=None):
    ap = argparse.ArgumentParser(description="Offline final newline checker: report missing final newlines and extra trailing blank lines.")
    ap.add_argument("path", nargs="?", default="sample_data.txt", help="Text file to check (default: sample_data.txt)")
    ap.add_argument("--allow-extra", action="store_true", dest="allow_extra", help="Allow extra trailing blank lines beyond the final newline")
    ap.add_argument("--strict", action="store_true", help="Exit 1 when a final-newline problem is found")
    ap.add_argument("--json", action="store_true", dest="as_json")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    path = args.path if os.path.exists(args.path) else os.path.join(here, args.path)
    report = scan_file(path, allow_extra=args.allow_extra, strict=args.strict)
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
