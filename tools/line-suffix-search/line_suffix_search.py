#!/usr/bin/env python3
"""line-suffix-search - offline literal suffix search over local text.

No network, stdlib only. Reports lines whose stripped text ends
with a literal suffix (per line, so a match cannot cross lines,
and a suffix occurring mid-line does not count). Case-sensitive
by default; --ignore-case lowercases both line and suffix for
comparison while reporting original text. Empty suffix matches
nothing. Each row is {file, line, column, text} with column at
the start of the suffix in the stripped line, sorted by
(file, line, column). See README.md.
"""
import argparse, csv, io, json, os, sys
TOOL = "line-suffix-search"
TEXT_SUFFIXES = (".md", ".txt")


def search_text(text, filename, suffix, ignore_case=False):
    if not suffix:
        return []
    needle = suffix.lower() if ignore_case else suffix
    out = []
    for lineno, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        hay = stripped.lower() if ignore_case else stripped
        if hay.endswith(needle):
            column = len(stripped) - len(needle) + 1
            out.append({"file": filename, "line": lineno, "column": column, "text": stripped})
    out.sort(key=lambda r: (r["file"], r["line"], r["column"]))
    return out


def build_index(files, suffix, ignore_case=False):
    rows = []
    for name in sorted(files):
        rows.extend(search_text(files[name], name, suffix, ignore_case))
    rows.sort(key=lambda r: (r["file"], r["line"], r["column"]))
    return rows


def format_row(r):
    return "%s:%d:%d %s" % (r["file"], r["line"], r["column"], r["text"])


def build_json_report(rows, suffix, file_count, ignore_case=False):
    return {"tool": TOOL, "format": "json-report", "suffix": suffix or "", "ignore_case": bool(ignore_case), "valid": bool(rows), "file_count": file_count, "match_count": len(rows), "matches": rows}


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
    ap = argparse.ArgumentParser(description="Offline literal suffix search over local text files.")
    ap.add_argument("--root", default="data")
    ap.add_argument("--suffix", default="")
    ap.add_argument("--ignore-case", action="store_true", dest="ignore_case")
    ap.add_argument("--json", action="store_true", dest="as_json")
    ap.add_argument("--csv", action="store_true", dest="as_csv")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    root = args.root if os.path.isdir(args.root) else os.path.join(here, args.root)
    files = collect_files(root) if os.path.isdir(root) else {}
    rows = build_index(files, args.suffix, args.ignore_case)
    if args.as_csv:
        print(build_csv_report(rows), end="")
    elif args.as_json:
        print(json.dumps(build_json_report(rows, args.suffix, len(files), args.ignore_case), indent=2, sort_keys=True))
    else:
        for r in rows:
            print(format_row(r))
        if not rows:
            print("No matches.")
    return 0 if rows else 1


if __name__ == "__main__":
    sys.exit(main())
