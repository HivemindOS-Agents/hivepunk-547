#!/usr/bin/env python3
"""mt-other-todo-scan - offline TODO/FIXME/XXX marker scanner.

No network, stdlib only. Scans text for whole-word TODO, FIXME
and XXX markers outside any other interpretation, reporting
file, line, 1-based column and the full line text. With
--strict exit 1 when markers are found; without it markers
are printed but exit stays 0 unless the file is missing.
--json emits the full report dict.
"""
import argparse, json, os, re, sys
TOOL = "mt-other-todo-scan"
_MARKER = re.compile(r"\b(TODO|FIXME|XXX)\b")
def scan_text(text, filename="", strict=False):
    markers = []
    for lineno, raw in enumerate((text or "").splitlines(), 1):
        for m in _MARKER.finditer(raw):
            markers.append({"file": filename, "line": lineno, "column": m.start() + 1, "marker": m.group(1), "text": raw})
    return {"tool": TOOL, "file": filename, "strict": bool(strict), "valid": True, "marker_count": len(markers), "markers": markers, "errors": []}
def scan_file(path, strict=False):
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except FileNotFoundError:
        return {"tool": TOOL, "file": str(path), "strict": bool(strict), "valid": False, "marker_count": 0, "markers": [], "errors": [{"file": str(path), "line": 0, "type": "file_not_found", "message": "file not found: %s" % path}]}
    return scan_text(text, filename=str(path), strict=strict)
def format_report(report):
    lines = []
    status = "FOUND" if report["marker_count"] else "OK"
    if report["errors"]:
        status = "PROBLEMS"
    lines.append("%s: %s (%d markers)" % (status, report["file"], report["marker_count"]))
    for mk in report["markers"]:
        lines.append("%s:%d:%d %s %s" % (mk.get("file") or report["file"], mk["line"], mk["column"], mk["marker"], mk["text"]))
    for e in report["errors"]:
        lines.append("ERROR: %s:%d: %s: %s" % (e.get("file") or report["file"], e.get("line", 0), e.get("type", "error"), e.get("message", "")))
    return "\n".join(lines)
def main(argv=None):
    ap = argparse.ArgumentParser(description="Offline scanner: find TODO, FIXME and XXX markers with file, line and column.")
    ap.add_argument("path", nargs="?", default="sample_data.txt", help="Text file to scan (default: sample_data.txt)")
    ap.add_argument("--strict", action="store_true", help="Exit 1 when markers are found")
    ap.add_argument("--json", action="store_true", dest="as_json")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    path = args.path if os.path.exists(args.path) else os.path.join(here, args.path)
    report = scan_file(path, strict=args.strict)
    report["file"] = args.path
    for mk in report["markers"]:
        mk["file"] = args.path
    for e in report["errors"]:
        e["file"] = args.path
    if args.as_json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(format_report(report))
    if report["errors"]:
        return 1
    if args.strict and report["marker_count"]:
        return 1
    return 0
if __name__ == "__main__":
    sys.exit(main())
