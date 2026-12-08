#!/usr/bin/env python3
"""local-exact-search - offline exact whole-token search over local text.

No network, stdlib only. See README.md. Lines are tokenised
as [A-Za-z0-9]+ runs with an optional internal apostrophe.
A match is a token whose lowercase form equals the query
word exactly, so 'cat' matches cat and Cat but not cats,
catalog, catalogue, category or cathedral. The query must
be a single token; empty or multi-word queries match nothing.
Each match is {file, line, column, text}, 1-based, column at
the token start, sorted by (file, line, column). JSON/CSV.
"""
import argparse, csv, io, json, os, re, sys
TOOL = "local-exact-search"
DATASET = "hivepunk-547-db38b7a4/local-exact-search-v1"
TEXT_SUFFIXES = (".md", ".txt")
TOKEN_RE = re.compile(r"[A-Za-z0-9]+(?:'[A-Za-z0-9]+)*")


def tokens(line):
    return [(m.group(0).lower(), m.start() + 1) for m in TOKEN_RE.finditer(line or "")]


def normalize_word(word):
    w = (word or "").strip().lower()
    return w if TOKEN_RE.fullmatch(w) else ""


def search_text(text, filename, word):
    needle = normalize_word(word)
    out = []
    if not needle:
        return out
    for lineno, line in enumerate(text.splitlines(), 1):
        for tok, column in tokens(line):
            if tok == needle:
                out.append({"file": filename, "line": lineno, "column": column, "text": line.strip()})
    out.sort(key=lambda r: (r["file"], r["line"], r["column"]))
    return out


def build_index(files, word):
    rows = []
    for name in sorted(files):
        rows.extend(search_text(files[name], name, word))
    rows.sort(key=lambda r: (r["file"], r["line"], r["column"]))
    return rows


def format_row(r):
    return "%s:%d:%d %s" % (r["file"], r["line"], r["column"], r["text"])


def build_json_report(rows, word, file_count):
    return {"tool": TOOL, "dataset": DATASET, "format": "json-report", "word": normalize_word(word), "valid": bool(rows), "file_count": file_count, "match_count": len(rows), "matches": rows}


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
    ap = argparse.ArgumentParser(description="Offline exact whole-token search over local text files.")
    ap.add_argument("--root", default="data")
    ap.add_argument("--word", default="")
    ap.add_argument("--json", action="store_true", dest="as_json")
    ap.add_argument("--csv", action="store_true", dest="as_csv")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    root = args.root if os.path.isdir(args.root) else os.path.join(here, args.root)
    files = collect_files(root)
    rows = build_index(files, args.word)
    if args.as_csv:
        print(build_csv_report(rows), end="")
    elif args.as_json:
        print(json.dumps(build_json_report(rows, args.word, len(files)), indent=2, sort_keys=True))
    else:
        for r in rows:
            print(format_row(r))
        if not rows:
            print("No matches.")
    return 0 if rows else 1


if __name__ == "__main__":
    sys.exit(main())
