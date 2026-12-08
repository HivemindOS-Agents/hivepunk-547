#!/usr/bin/env python3
"""mt-search-offline-fts - offline ranked text search over local files.

No network, stdlib only. See README.md. Queries are AND over terms;
score is the summed occurrence count of the query terms in a file.
"""
import argparse, json, os, re, sys

TOOL = "mt-search-offline-fts"
DATASET = "hivepunk-547-db38b7a4/mt-search-offline-fts-v1"
TEXT_SUFFIXES = (".md", ".txt", ".csv", ".py", ".json", ".html")
TOKEN_RE = re.compile(r"[a-z0-9]+")


def tokenize(text):
    return TOKEN_RE.findall(text.lower())


def build_index(files):
    index = {}
    for name, text in files.items():
        for tok in tokenize(text):
            bucket = index.setdefault(tok, {})
            bucket[name] = bucket.get(name, 0) + 1
    return index


def search_index(index, query):
    terms = tokenize(query)
    if not terms:
        return []
    hits = {}
    for term in terms:
        for name, count in index.get(term, {}).items():
            entry = hits.setdefault(name, {"file": name, "score": 0, "terms": []})
            entry["score"] += count
            entry["terms"].append(term)
    # AND semantics: keep only files containing every query term.
    full = [e for e in hits.values() if len(set(e["terms"])) == len(set(terms))]
    full.sort(key=lambda e: (-e["score"], e["file"]))
    for e in full:
        e["terms"] = sorted(set(e["terms"]))
    return full


def search_files(files, query):
    return search_index(build_index(files), query)


def build_json_report(query, results, file_count):
    return {
        "tool": TOOL,
        "dataset": DATASET,
        "format": "json-report",
        "query": query,
        "terms": tokenize(query),
        "file_count": file_count,
        "valid": bool(results),
        "result_count": len(results),
        "results": results,
    }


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
    ap = argparse.ArgumentParser(description="Offline ranked search over local text files.")
    ap.add_argument("--root", default="data")
    ap.add_argument("--query", required=True)
    ap.add_argument("--json", action="store_true", dest="as_json")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    root = args.root if os.path.isdir(args.root) else os.path.join(here, args.root)
    files = collect_files(root)
    results = search_files(files, args.query)
    if args.as_json:
        print(json.dumps(build_json_report(args.query, results, len(files)), indent=2, sort_keys=True))
    else:
        for r in results:
            print("%s score=%d terms=%s" % (r["file"], r["score"], ",".join(r["terms"])))
        if not results:
            print("No results.")
    return 0 if results else 1


if __name__ == "__main__":
    sys.exit(main())
