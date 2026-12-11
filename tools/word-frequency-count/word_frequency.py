#!/usr/bin/env python3
"""word-frequency-count - offline word frequency counter.

No network, stdlib only. Text is lowercased, then tokens are
maximal [a-z0-9]+ sequences, so punctuation, hyphens and
apostrophes separate tokens ("dog-dog" -> dog, dog; "sat's" ->
sat, s). Total is the number of tokens, unique is the number
of distinct tokens, and counts are per distinct token.
Rows are sorted by count descending, then word ascending.
"""
import argparse, csv, io, json, os, re, sys
from collections import Counter
TOOL = "word-frequency-count"
TEXT_SUFFIXES = (".md", ".txt")
TOKEN_RE = re.compile(r"[a-z0-9]+")
def tokenize(text):
    return TOKEN_RE.findall((text or "").lower())
def count_words(text):
    tokens = tokenize(text)
    counts = Counter(tokens)
    return (len(tokens), len(counts), counts)
def count_files(files):
    counts = Counter()
    total = 0
    for name in sorted(files):
        t, u, c = count_words(files[name])
        total += t
        counts.update(c)
    return (total, len(counts), counts)
def sorted_rows(counts, top=0):
    rows = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    return rows[:top] if top else rows
def format_row(row):
    word, count = row
    return "%s %d" % (word, count)
def build_json_report(total, counts, top=0, file_count=0):
    rows = [{"word": w, "count": c} for w, c in sorted_rows(counts, top)]
    return {"tool": TOOL, "format": "json-report", "valid": total > 0, "file_count": file_count, "total_words": total, "unique_words": len(counts), "returned": len(rows), "words": rows}
def build_csv_report(counts, top=0):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["word", "count"])
    for word, count in sorted_rows(counts, top):
        w.writerow([word, count])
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
    ap = argparse.ArgumentParser(description="Offline word frequency counter for local text files.")
    ap.add_argument("--root", default="data")
    ap.add_argument("--top", type=int, default=0)
    ap.add_argument("--json", action="store_true", dest="as_json")
    ap.add_argument("--csv", action="store_true", dest="as_csv")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    root = args.root if os.path.isdir(args.root) else os.path.join(here, args.root)
    files = collect_files(root) if os.path.isdir(root) else {}
    total, unique, counts = count_files(files)
    top = args.top if args.top and args.top > 0 else 0
    if args.as_csv:
        print(build_csv_report(counts, top), end="")
    elif args.as_json:
        print(json.dumps(build_json_report(total, counts, top, len(files)), indent=2, sort_keys=True))
    else:
        for row in sorted_rows(counts, top):
            print(format_row(row))
        if not counts:
            print("No words.")
    return 0 if total else 1
if __name__ == "__main__":
    sys.exit(main())
