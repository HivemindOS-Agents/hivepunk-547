#!/usr/bin/env python3
"""offline-phrase-search - offline phrase search over local text.

No network, stdlib only. See README.md. Lines and the query
phrase are tokenised as lowercase [a-z0-9]+ runs with an
optional internal apostrophe (e.g. don't). A match is a
consecutive run of tokens equal to the phrase tokens, so
"quick brown" matches "quick,   brown" but not
"quick red brown". Each match is {file, line, column, text},
1-based, column at the first token, sorted as usual.
Emits JSON or CSV.
"""
import argparse, csv, io, json, os, re, sys
TOOL = "offline-phrase-search"
DATASET = "hivepunk-547-db38b7a4/offline-phrase-search-v1"
TEXT_SUFFIXES = (".md", ".txt")
TOKEN_RE = re.compile(r"[A-Za-z0-9]+(?:'[A-Za-z0-9]+)*")


def tokens(line):
    return [(m.group(0).lower(), m.start() + 1) for m in TOKEN_RE.finditer(line or "")]


def phrase_tokens(phrase):
    return [t for t, _c in tokens(phrase)]


def search_text(text, filename, phrase):
    needle = phrase_tokens(phrase)
    out = []
    if not needle:
        return out
    width = len(needle)
    for lineno, line in enumerate(text.splitlines(), 1):
        toks = tokens(line)
        words = [t for t, _c in toks]
        for start in range(0, len(words) - width + 1):
            if words[start:start + width] == needle:
                out.append({"file": filename, "line": lineno, "column": toks[start][1], "text": line.strip()})
    out.sort(key=lambda r: (r["file"], r["line"], r["column"]))
    return out


def build_index(files, phrase):
    rows = []
    for name in sorted(files):
        rows.extend(search_text(files[name], name, phrase))
    rows.sort(key=lambda r: (r["file"], r["line"], r["column"]))
    return rows


def format_row(r):
    return "%s:%d:%d %s" % (r["file"], r["line"], r["column"], r["text"])


def build_json_report(rows, phrase, file_count):
    return {"tool": TOOL, "dataset": DATASET, "format": "json-report", "phrase": (phrase or "").strip().lower(), "valid": bool(rows), "file_count": file_count, "match_count": len(rows), "matches": rows}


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
    ap = argparse.ArgumentParser(description="Offline phrase search over local text files.")
    ap.add_argument("--root", default="data")
    ap.add_argument("--phrase", default="")
    ap.add_argument("--json", action="store_true", dest="as_json")
    ap.add_argument("--csv", action="store_true", dest="as_csv")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    root = args.root if os.path.isdir(args.root) else os.path.join(here, args.root)
    files = collect_files(root)
    rows = build_index(files, args.phrase)
    if args.as_csv:
        print(build_csv_report(rows), end="")
    elif args.as_json:
        print(json.dumps(build_json_report(rows, args.phrase, len(files)), indent=2, sort_keys=True))
    else:
        for r in rows:
            print(format_row(r))
        if not rows:
            print("No matches.")
    return 0 if rows else 1


if __name__ == "__main__":
    sys.exit(main())
