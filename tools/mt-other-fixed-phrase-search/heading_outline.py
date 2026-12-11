#!/usr/bin/env python3
"""mt-other-heading-outline - offline Markdown heading outline checker.

No network, stdlib only. Scans ATX headings outside fenced code
blocks, reports level jumps greater than one and empty headings.
With --strict exit 1 when problems are found; without it problems
are printed but exit is 0 unless the file is missing or has no
headings. --json emits the full report dict.
"""
import argparse, json, os, re, sys
TOOL = "mt-other-heading-outline"
_HEADING = re.compile(r"^( {0,3})(#{1,6})(?:[ \t]+(.*))?[ \t]*$")
_FENCES = ("`" * 3, "~~~" )
def scan_text(text, filename="", strict=False):
    headings = []
    errors = []
    in_fence = False
    fence = None
    for lineno, raw in enumerate((text or "").splitlines(), 1):
        stripped = raw.lstrip()
        if not in_fence:
            matched_fence = next((f for f in _FENCES if stripped.startswith(f)), None)
            if matched_fence:
                in_fence = True; fence = matched_fence; continue
        else:
            if stripped.startswith(fence):
                in_fence = False; fence = None
            continue
        m = _HEADING.match(raw)
        if not m:
            continue
        level = len(m.group(2))
        title = (m.group(3) or "").strip().rstrip("#").strip() if m.group(3) else ""
        headings.append({"line": lineno, "level": level, "text": title})
        if not title:
            errors.append({"file": filename, "line": lineno, "type": "empty_heading", "message": "empty heading at level %d" % level})
    for prev, cur in zip(headings, headings[1:]):
        if cur["level"] > prev["level"] + 1:
            errors.append({"file": filename, "line": cur["line"], "type": "skipped_level", "message": "heading jumps from level %d to %d" % (prev["level"], cur["level"])})
    errors.sort(key=lambda e: e["line"])
    return {"tool": TOOL, "file": filename, "strict": bool(strict), "valid": not errors and bool(headings), "heading_count": len(headings), "headings": headings, "errors": errors}
def scan_file(path, strict=False):
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except FileNotFoundError:
        return {"tool": TOOL, "file": str(path), "strict": bool(strict), "valid": False, "heading_count": 0, "headings": [], "errors": [{"file": str(path), "line": 0, "type": "file_not_found", "message": "file not found: %s" % path}]}
    return scan_text(text, filename=str(path), strict=strict)
def format_report(report):
    lines = []
    status = "OK" if report["valid"] else "PROBLEMS"
    lines.append("%s: %s (%d headings)" % (status, report["file"], report["heading_count"]))
    for h in report["headings"]:
        lines.append("H%d:%d %s" % (h["level"], h["line"], h["text"]))
    for e in report["errors"]:
        lines.append("ERROR: %s:%d: %s: %s" % (e.get("file") or report["file"], e.get("line", 0), e.get("type", "error"), e.get("message", "")))
    return "\n".join(lines)
def main(argv=None):
    ap = argparse.ArgumentParser(description="Offline Markdown heading outline checker: list ATX headings, report skipped levels and empty headings.")
    ap.add_argument("path", nargs="?", default="sample_data.md", help="Markdown file to check (default: sample_data.md)")
    ap.add_argument("--strict", action="store_true", help="Exit 1 when outline problems are found")
    ap.add_argument("--json", action="store_true", dest="as_json")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    path = args.path if os.path.exists(args.path) else os.path.join(here, args.path)
    report = scan_file(path, strict=args.strict)
    report["file"] = args.path
    for e in report["errors"]:
        e["file"] = args.path
    if args.as_json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(format_report(report))
    if not report["heading_count"]:
        return 1
    if args.strict and report["errors"]:
        return 1
    return 0
if __name__ == "__main__":
    sys.exit(main())
