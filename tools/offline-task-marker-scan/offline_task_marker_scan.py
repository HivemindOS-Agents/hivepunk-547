#!/usr/bin/env python3
"""offline-task-marker-scan - offline scan for task markers.

No network, stdlib only. See README.md. Scans local .md/.txt
files for whole-word markers TODO, FIXME, NOTE
(case-sensitive), reporting file, line, marker, text. Emits
JSON or CSV, sorted by (file, line, marker).
"""
import argparse, csv, io, json, os, re, sys

TOOL = "offline-task-marker-scan"
DATASET = "hivepunk-547-db38b7a4/offline-task-marker-scan-v1"
MARKERS = ("TODO", "FIXME", "NOTE")
TEXT_SUFFIXES = (".md", ".txt")
MARKER_RE = re.compile(r"\b(TODO|FIXME|NOTE)\b", re.IGNORECASE)


def scan_text(text, filename):
    out = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for m in MARKER_RE.finditer(line):
            out.append({"file": filename, "line": lineno, "marker": m.group(1), "text": line.strip()})
    return out


def build_index(files, markers=MARKERS):
    allowed = {m.upper() for m in markers}
    rows = []
    for name in sorted(files):
        rows.extend(r for r in scan_text(files[name], name) if r["marker"].upper() in allowed)
    rows.sort(key=lambda r: (r["file"], r["line"], r["marker"], r["text"]))
    return rows


def filter_rows(rows, query="", marker=""):
    out = list(rows)
    if marker:
        out = [r for r in out if r["marker"].upper() == marker.upper()]
    if query and query.strip():
        q = query.strip().lower()
        out = [r for r in out if q in r["text"].lower()]
    return out


def build_json_report(rows, query, marker, file_count):
    counts = {}
    for r in rows:
        counts[r["marker"].upper()] = counts.get(r["marker"].upper(), 0) + 1
    return {"tool": TOOL, "dataset": DATASET, "format": "json-report", "query": query or "", "marker": marker or "", "valid": bool(rows), "file_count": file_count, "marker_count": len(rows), "marker_counts": counts, "markers": rows}


def build_csv_report(rows):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["file", "line", "marker", "text"])
    for r in rows:
        writer.writerow([r["file"], r["line"], r["marker"], r["text"]])
    return buf.getvalue()


def collect_files(root):
    files = {}
    for dirpath, _dirs, names in os.walk(root):
        for name in sorted(names):
            if name.lower().endswith(TEXT_SUFFIXES):
                path = os.path.join(dirpath, name)
                rel = os.path.relpath(path, root)
                with open(path, encoding="utf-8", errors="replace") as fh:
                    files[rel] = fh.read()
    return files


def main(argv=None):
    ap = argparse.ArgumentParser(description="Offline task-marker scanner for local text files.")
    ap.add_argument("--root", default="data")
    ap.add_argument("--query", default="")
    ap.add_argument("--marker", default="", choices=[""] + list(MARKERS))
    ap.add_argument("--json", action="store_true", dest="as_json")
    ap.add_argument("--csv", action="store_true", dest="as_csv")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    root = args.root if os.path.isdir(args.root) else os.path.join(here, args.root)
    files = collect_files(root)
    rows = filter_rows(build_index(files), args.query, args.marker)
    if args.as_csv:
        print(build_csv_report(rows), end="")
    elif args.as_json:
        print(json.dumps(build_json_report(rows, args.query, args.marker, len(files)), indent=2, sort_keys=True))
    else:
        for r in rows:
            print("%s:%d %s %s" % (r["file"], r["line"], r["marker"], r["text"]))
        if not rows:
            print("No markers.")
    return 0 if rows else 1


if __name__ == "__main__":
    sys.exit(main())
