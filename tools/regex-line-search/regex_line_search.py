#!/usr/bin/env python3
"""regex-line-search - offline regular-expression search over local text.

No network, stdlib only. A Python regular expression is applied
per line (so a match cannot cross lines); zero-length matches are
skipped. Each match is {file, line, column, text}, 1-based,
column at match start, sorted by (file, line, column).
Invalid regex exits 2. See README.md.
"""
import argparse, csv, io, json, os, re, sys
TOOL = "regex-line-search"
TEXT_SUFFIXES = (".md", ".txt")

def compile_pattern(pattern, ignore_case=False):
    flags = re.IGNORECASE if ignore_case else 0
    return re.compile(pattern, flags)

def search_text(text, filename, pattern, ignore_case=False):
    if not pattern:
        return []
    rx = compile_pattern(pattern, ignore_case)
    out = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for m in rx.finditer(line):
            if m.end() == m.start():
                continue
            out.append({"file": filename, "line": lineno, "column": m.start() + 1, "text": line.strip(), "match": m.group(0)})
    out.sort(key=lambda r: (r["file"], r["line"], r["column"]))
    return out

def build_index(files, pattern, ignore_case=False):
    rows = []
    for name in sorted(files):
        rows.extend(search_text(files[name], name, pattern, ignore_case))
    rows.sort(key=lambda r: (r["file"], r["line"], r["column"]))
    return rows

def format_row(r):
    return "%s:%d:%d %s" % (r["file"], r["line"], r["column"], r["text"])

def build_json_report(rows, pattern, file_count, ignore_case=False):
    return {"tool": TOOL, "format": "json-report", "pattern": pattern or "", "ignore_case": bool(ignore_case), "valid": bool(rows), "file_count": file_count, "match_count": len(rows), "matches": rows}

def build_csv_report(rows):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["file", "line", "column", "match", "text"])
    for r in rows:
        writer.writerow([r["file"], r["line"], r["column"], r["match"], r["text"]])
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
    ap = argparse.ArgumentParser(description="Offline regular-expression search over local text files.")
    ap.add_argument("--root", default="data")
    ap.add_argument("--pattern", default="")
    ap.add_argument("--ignore-case", action="store_true", dest="ignore_case")
    ap.add_argument("--json", action="store_true", dest="as_json")
    ap.add_argument("--csv", action="store_true", dest="as_csv")
    args = ap.parse_args(argv)
    try:
        compile_pattern(args.pattern, args.ignore_case)
    except re.error as e:
        print("invalid pattern: %s" % e, file=sys.stderr)
        return 2
    here = os.path.dirname(os.path.abspath(__file__))
    root = args.root if os.path.isdir(args.root) else os.path.join(here, args.root)
    files = collect_files(root) if os.path.isdir(root) else {}
    rows = build_index(files, args.pattern, args.ignore_case) if args.pattern else []
    if args.as_csv:
        print(build_csv_report(rows), end="")
    elif args.as_json:
        print(json.dumps(build_json_report(rows, args.pattern, len(files), args.ignore_case), indent=2, sort_keys=True))
    else:
        for r in rows:
            print(format_row(r))
        if not rows:
            print("No matches.")
    return 0 if rows else 1

if __name__ == "__main__":
    sys.exit(main())
