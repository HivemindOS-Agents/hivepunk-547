#!/usr/bin/env python3
"""offline-word-frequency - offline word frequency over local text.

No network, stdlib only. See README.md. Tokens are lowercase
[a-z0-9]+ runs. Reports corpus counts sorted by (-count, word),
with per-file counts per word. --query keeps only tokens starting
with the (lowercased) prefix; --top limits rows. Emits JSON/CSV.
"""
import argparse, csv, io, json, os, re, sys
TOOL = "offline-word-frequency"
DATASET = "hivepunk-547-db38b7a4/offline-word-frequency-v1"
TEXT_SUFFIXES = (".md", ".txt")
TOKEN_RE = re.compile(r"[a-z0-9]+")

def tokenize(text):
    return TOKEN_RE.findall(text.lower())

def frequency(files, query="", top=0):
    prefix = (query or "").strip().lower()
    corpus = {}
    per_file = {}
    for name in sorted(files):
        counts = {}
        for tok in tokenize(files[name]):
            if prefix and not tok.startswith(prefix):
                continue
            counts[tok] = counts.get(tok, 0) + 1
        per_file[name] = counts
        for tok, c in counts.items():
            corpus[tok] = corpus.get(tok, 0) + c
    rows = [{"word": w, "count": c, "files": {f: per_file[f][w] for f in sorted(per_file) if w in per_file[f]}} for w, c in corpus.items()]
    rows.sort(key=lambda r: (-r["count"], r["word"]))
    if top and top > 0:
        rows = rows[:top]
    return rows

def build_json_report(rows, query, file_count, total_tokens):
    return {"tool": TOOL, "dataset": DATASET, "format": "json-report", "query": query or "", "file_count": file_count, "total_tokens": total_tokens, "valid": bool(rows), "word_count": len(rows), "words": rows}

def build_csv_report(rows):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["word", "count", "file_count", "files"])
    for r in rows:
        w.writerow([r["word"], r["count"], len(r["files"]), ";".join("%s:%d" % (f, c) for f, c in sorted(r["files"].items()))])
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
    ap.add_argument("--query", default="")
    ap.add_argument("--top", type=int, default=0)
    ap.add_argument("--json", action="store_true", dest="as_json")
    ap.add_argument("--csv", action="store_true", dest="as_csv")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    root = args.root if os.path.isdir(args.root) else os.path.join(here, args.root)
    files = collect_files(root)
    total = sum(len(tokenize(t)) for t in files.values())
    rows = frequency(files, args.query, args.top)
    if args.as_csv:
        print(build_csv_report(rows), end="")
    elif args.as_json:
        print(json.dumps(build_json_report(rows, args.query, len(files), total), indent=2, sort_keys=True))
    else:
        for r in rows:
            print("%s count=%d" % (r["word"], r["count"]))
        if not rows:
            print("No words.")
    return 0 if rows else 1

if __name__ == "__main__":
    sys.exit(main())
