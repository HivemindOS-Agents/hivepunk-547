#!/usr/bin/env python3
"""bom-lint - offline UTF-8 byte-order mark checker.

No network, stdlib only. Reports a UTF-8 byte-order mark
(three bytes EF BB BF) at the very start of a file, with
file, line 1, column 1, count 3 and kind utf8_bom.
BOM bytes elsewhere in the file are ignored. Empty files
and files without a leading BOM pass. With the allow-bom
flag a leading BOM passes. With strict exit 1 when a
finding is found; without it findings are printed but
exit stays 0 unless the file is missing. The json flag
emits the full report dict.
"""
import argparse, json, os, sys
TOOL = "bom-lint"
BOM = b"\xef\xbb\xbf"

def scan_bytes(data, filename="", allow_bom=False, strict=False):
    findings = []
    if data is None:
        data = b""
    if isinstance(data, str):
        data = data.encode("utf-8")
    if data[:3] == BOM and not allow_bom:
        findings.append({"file": filename, "line": 1, "column": 1, "count": 3, "kind": "utf8_bom", "allow_bom": bool(allow_bom)})
    return {"tool": TOOL, "file": filename, "strict": bool(strict), "valid": not findings, "allow_bom": bool(allow_bom), "finding_count": len(findings), "findings": findings, "errors": []}

def scan_text(text, filename="", allow_bom=False, strict=False):
    # Text starting with U+FEFF is the decoded form of a leading BOM.
    if isinstance(text, str) and text.startswith("\ufeff"):
        return scan_bytes(BOM + text[1:].encode("utf-8"), filename=filename, allow_bom=allow_bom, strict=strict)
    if isinstance(text, str):
        return scan_bytes(text.encode("utf-8"), filename=filename, allow_bom=allow_bom, strict=strict)
    return scan_bytes(text, filename=filename, allow_bom=allow_bom, strict=strict)

def scan_file(path, allow_bom=False, strict=False):
    try:
        with open(path, "rb") as fh:
            data = fh.read()
    except FileNotFoundError:
        return {"tool": TOOL, "file": str(path), "strict": bool(strict), "valid": False, "allow_bom": bool(allow_bom), "finding_count": 0, "findings": [], "errors": [{"file": str(path), "line": 0, "type": "file_not_found", "message": "file not found: %s" % path}]}
    return scan_bytes(data, filename=str(path), allow_bom=allow_bom, strict=strict)

def format_report(report):
    status = "PROBLEMS" if report["errors"] else ("FOUND" if report["finding_count"] else "OK")
    lines = ["%s: %s (%d findings)" % (status, report["file"], report["finding_count"])]
    for f in report["findings"]:
        lines.append("%s:%d:%d %s x%d" % (f.get("file") or report["file"], f["line"], f["column"], f["kind"], f["count"]))
    for e in report["errors"]:
        lines.append("ERROR: %s:%d: %s: %s" % (e.get("file") or report["file"], e.get("line", 0), e.get("type", "error"), e.get("message", "")))
    return "\n".join(lines)

def main(argv=None):
    ap = argparse.ArgumentParser(description="Offline UTF-8 BOM checker: report a byte-order mark at file start.")
    ap.add_argument("path", nargs="?", default="sample_data.txt", help="File to check (default: sample_data.txt)")
    ap.add_argument("--allow-bom", action="store_true", dest="allow_bom", help="Allow a UTF-8 byte-order mark at file start")
    ap.add_argument("--strict", action="store_true", help="Exit 1 when a UTF-8 BOM is found")
    ap.add_argument("--json", action="store_true", dest="as_json")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    path = args.path if os.path.exists(args.path) else os.path.join(here, args.path)
    report = scan_file(path, allow_bom=args.allow_bom, strict=args.strict)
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
