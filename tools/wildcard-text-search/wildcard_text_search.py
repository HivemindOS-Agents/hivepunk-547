#!/usr/bin/env python3
"""wildcard-text-search - offline wildcard pattern search over local text.

No network, stdlib only. Pattern: '*' matches any run of characters
(translated greedily to '.*'), '?' matches any single character,
every other character is literal (regex-escaped). Matching is
case-insensitive, per line (a match cannot cross lines). Empty
pattern matches nothing, and empty (zero-length) matches are
skipped, so '*' on 'abc' yields one match, not a trailing empty one.
Each match is {file, line, column, text}, 1-based, column at match
start, sorted by (file, line, column). See README.md.
"""
import argparse, csv, io, json, os, re, sys
TOOL = "wildcard-text-search"
TEXT_SUFFIXES = (".md", ".txt")


def pattern_to_regex(pattern):
    parts = []
    for ch in pattern or "":
        if ch == "*":
            parts.append(".*")
        elif ch == "?":
            parts.append(".")
        else:
            parts.append(re.escape(ch))
    return re.compile("".join(parts), re.IGNORECASE)


def search_text(text, filename, pattern):
    if not pattern:
        return []
    rx = pattern_to_regex(pattern)
    out = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for m in rx.finditer(line):
            if m.start() == m.end():
                continue
            out.append({"file": filename, "line": lineno, "column": m.start() + 1, "text": line.strip()})
    out.sort(key=lambda r: (r["file"], r["line"], r["column"]))
    return out


def build_index(files, pattern):
    rows = []
    for name in sorted(files):
        rows.extend(search_text(files[name], name, pattern))
    rows.sort(key=lambda r: (r["file"], r["line"], r["column"]))
    return rows


def format_row(r):
    return "%s:%d:%d %s" % (r["file"], r["line"], r["column"], r["text"])


def build_json_report(rows, pattern, file_count):
    return {"tool": TOOL, "format": "json-report", "pattern": pattern or "", "valid": bool(rows), "file_count": file_count, "match_count": len(rows), "matches": rows}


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
    ap = argparse.ArgumentParser(description="Offline wildcard (* and ?) pattern search over local text files.")
    ap.add_argument("--root", default="data")
    ap.add_argument("--pattern", default="")
    ap.add_argument("--json", action="store_true", dest="as_json")
    ap.add_argument("--csv", action="store_true", dest="as_csv")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    root = args.root if os.path.isdir(args.root) else os.path.join(here, args.root)
    files = collect_files(root)
    rows = build_index(files, args.pattern)
    if args.as_csv:
        print(build_csv_report(rows), end="")
    elif args.as_json:
        print(json.dumps(build_json_report(rows, args.pattern, len(files)), indent=2, sort_keys=True))
    else:
        for r in rows:
            print(format_row(r))
        if not rows:
            print("No matches.")
    return 0 if rows else 1


if __name__ == "__main__":
    sys.exit(main())
