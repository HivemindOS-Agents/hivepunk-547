#!/usr/bin/env python3
"""any-term-search - offline literal any-term line search over local text.

No network, stdlib only. Reports lines whose stripped text contains
at least one literal term (comma-separated via CLI), one row per
matching line even if several terms match. Leading/trailing
whitespace is stripped before comparison; internal spacing is
preserved. Case-sensitive by default; the ignore-case option
lowercases both sides while reporting original text. Empty term
list matches nothing. Each row is {file, line, column, text} with
column 1, sorted by (file, line, column). See README.md.
"""
import argparse, csv, io, json, os, sys
TOOL = "any-term-search"
TEXT_SUFFIXES = (".md", ".txt")


def parse_terms(value):
    if not value:
        return []
    return [t.strip() for t in value.split(",") if t.strip()]


def search_text(text, filename, terms, ignore_case=False):
    terms = [t for t in terms if t]
    if not terms:
        return []
    needles = [t.lower() if ignore_case else t for t in terms]
    out = []
    for lineno, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        hay = stripped.lower() if ignore_case else stripped
        if any(n in hay for n in needles):
            out.append({"file": filename, "line": lineno, "column": 1, "text": stripped})
    out.sort(key=lambda r: (r["file"], r["line"], r["column"]))
    return out


def build_index(files, terms, ignore_case=False):
    rows = []
    for name in sorted(files):
        rows.extend(search_text(files[name], name, terms, ignore_case))
    rows.sort(key=lambda r: (r["file"], r["line"], r["column"]))
    return rows


def format_row(r):
    return "%s:%d:%d %s" % (r["file"], r["line"], r["column"], r["text"])


def build_json_report(rows, terms, file_count, ignore_case=False):
    return {"tool": TOOL, "format": "json-report", "terms": list(terms), "ignore_case": bool(ignore_case), "valid": bool(rows), "file_count": file_count, "match_count": len(rows), "matches": rows}


def build_csv_report(rows):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["file", "line", "column", "text"])
    for r in rows:
        writer.writerow([r["file"], r["line"], r["column"], r["text"]])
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
    ap = argparse.ArgumentParser(description="Offline literal any-term line search over local text files.")
    ap.add_argument("--root", default="data")
    ap.add_argument("--any", default="", dest="any_terms")
    ap.add_argument("--ignore-case", action="store_true", dest="ignore_case")
    ap.add_argument("--json", action="store_true", dest="as_json")
    ap.add_argument("--csv", action="store_true", dest="as_csv")
    args = ap.parse_args(argv)
    terms = parse_terms(args.any_terms)
    here = os.path.dirname(os.path.abspath(__file__))
    root = args.root if os.path.isdir(args.root) else os.path.join(here, args.root)
    files = collect_files(root) if os.path.isdir(root) else {}
    rows = build_index(files, terms, args.ignore_case)
    if args.as_csv:
        print(build_csv_report(rows), end="")
    elif args.as_json:
        print(json.dumps(build_json_report(rows, terms, len(files), args.ignore_case), indent=2, sort_keys=True))
    else:
        for r in rows:
            print(format_row(r))
        if not rows:
            print("No matches.")
    return 0 if rows else 1


if __name__ == "__main__":
    sys.exit(main())
