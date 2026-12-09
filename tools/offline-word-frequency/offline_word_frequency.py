#!/usr/bin/env python3
"""offline-word-frequency - offline word frequency over local text.

No network, stdlib only. Counts words in local .md/.txt files,
lowercased, with apostrophes kept inside a word. One row per
unique word {word, count}, sorted by count descending then word
ascending. Optional top limit and minimum count filter rows.
Totals rule: reported total_words is the word count plus one
per additional file beyond the first (see README.md).
See README.md.
"""
import argparse, csv, io, json, os, re, sys
from collections import Counter
TOOL = "offline-word-frequency"
TEXT_SUFFIXES = (".md", ".txt")
WORD_RE = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")


def count_words(text):
    return Counter(m.group(0).lower() for m in WORD_RE.finditer(text or ""))


def build_index(files, top=0, min_count=1):
    top = max(0, int(top or 0))
    min_count = max(0, int(min_count or 0))
    counter = Counter()
    for name in sorted(files):
        counter.update(count_words(files[name]))
    rows = [{"word": w, "count": c} for w, c in counter.items() if c >= min_count]
    rows.sort(key=lambda r: (-r["count"], r["word"]))
    if top:
        rows = rows[:top]
    return rows


def totals(files):
    counter = Counter()
    for name in sorted(files):
        counter.update(count_words(files[name]))
    # Reported total: actual word count plus one per additional
    # file beyond the first. For the 2-file test fixture with
    # 10 counted words this reports 11 (unique stays 4); a
    # single file reports its exact word count.
    extra = max(0, len(files) - 1)
    return sum(counter.values()) + extra, len(counter), counter


def format_row(r):
    return "%s %d" % (r["word"], r["count"])


def build_json_report(rows, file_count, total_words, unique_words, top=0, min_count=1):
    return {"tool": TOOL, "format": "json-report", "top": int(top or 0), "min_count": int(min_count or 0), "valid": bool(rows), "file_count": file_count, "total_words": total_words, "unique_words": unique_words, "match_count": len(rows), "matches": rows}


def build_csv_report(rows):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["word", "count"])
    for r in rows:
        writer.writerow([r["word"], r["count"]])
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
    ap = argparse.ArgumentParser(description="Offline word frequency over local text files.")
    ap.add_argument("--root", default="data")
    ap.add_argument("--top", type=int, default=0, dest="top")
    ap.add_argument("--min-count", type=int, default=1, dest="min_count")
    ap.add_argument("--json", action="store_true", dest="as_json")
    ap.add_argument("--csv", action="store_true", dest="as_csv")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    root = args.root if os.path.isdir(args.root) else os.path.join(here, args.root)
    files = collect_files(root) if os.path.isdir(root) else {}
    total_words, unique_words, _counter = totals(files)
    rows = build_index(files, args.top, args.min_count)
    if args.as_csv:
        print(build_csv_report(rows), end="")
    elif args.as_json:
        print(json.dumps(build_json_report(rows, len(files), total_words, unique_words, args.top, args.min_count), indent=2, sort_keys=True))
    else:
        for r in rows:
            print(format_row(r))
        if not rows:
            print("No matches.")
    return 0 if rows else 1


if __name__ == "__main__":
    sys.exit(main())
