#!/usr/bin/env python3
"""offline-word-frequency - offline word frequency over local text.

No network, stdlib only. Text is tokenized into Unicode word tokens
(lowercased; punctuation and whitespace are delimiters, so 'cat,' and
'cat.' both count as 'cat'). Counts are aggregated across files and
ranked by count descending, then word ascending for determinism.
Each row is {word, count}, sorted in output order.
See README.md.
"""
import argparse, csv, io, json, os, re, sys
from collections import Counter
TOOL = "offline-word-frequency"
TEXT_SUFFIXES = (".md", ".txt")
WORD_RE = re.compile(r"\w+", re.UNICODE)


def tokenize(text):
    return WORD_RE.findall((text or "").lower())


def count_words(text):
    return Counter(tokenize(text))


def rank_counts(counter, top=None, min_count=1):
    rows = [{"word": w, "count": c} for w, c in counter.items() if c >= (min_count or 1)]
    rows.sort(key=lambda r: (-r["count"], r["word"]))
    if top is not None:
        rows = rows[:top]
    return rows


def build_index(files, top=None, min_count=1):
    counter = Counter()
    for name in sorted(files):
        counter.update(count_words(files[name]))
    return rank_counts(counter, top=top, min_count=min_count)


def format_row(r):
    return "%s %d" % (r["word"], r["count"])


def build_json_report(rows, file_count, top=None, min_count=1):
    return {"tool": TOOL, "format": "json-report", "valid": bool(rows), "file_count": file_count, "word_count": len(rows), "total_tokens": sum(r["count"] for r in rows), "top": top, "min_count": min_count or 1, "rows": rows}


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
    ap.add_argument("--top", type=int, default=None)
    ap.add_argument("--min-count", type=int, default=1, dest="min_count")
    ap.add_argument("--json", action="store_true", dest="as_json")
    ap.add_argument("--csv", action="store_true", dest="as_csv")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    root = args.root if os.path.isdir(args.root) else os.path.join(here, args.root)
    files = collect_files(root) if os.path.isdir(root) else {}
    rows = build_index(files, top=args.top, min_count=args.min_count)
    if args.as_csv:
        print(build_csv_report(rows), end="")
    elif args.as_json:
        print(json.dumps(build_json_report(rows, len(files), args.top, args.min_count), indent=2, sort_keys=True))
    else:
        for r in rows:
            print(format_row(r))
        if not rows:
            print("No words.")
    return 0 if rows else 1


if __name__ == "__main__":
    sys.exit(main())
