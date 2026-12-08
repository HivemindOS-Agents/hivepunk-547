#!/usr/bin/env python3
"""offline-doc-search - offline ranked search over local text files.

No network, stdlib only. See README.md. Query terms are ANDed; a term
matches a token when the token equals the term or starts with it
(prefix match, so 'offli' finds 'offline'). Score is the summed count
of matching tokens across terms. Results sort by (-score, file).
"""
import argparse, csv, io, json, os, re, sys

TOOL = "offline-doc-search"
DATASET = "hivepunk-547-db38b7a4/offline-doc-search-v1"
TEXT_SUFFIXES = (".md", ".txt", ".csv", ".py", ".json", ".html")
TOKEN_RE = re.compile(r"[a-z0-9]+")


def tokenize(text):
    return TOKEN_RE.findall(text.lower())


def count_matches(tokens, term):
    return sum(1 for t in tokens if t == term or t.startswith(term))


def build_index(files):
    index = {}
    for name, text in files.items():
        for tok in tokenize(text):
            bucket = index.setdefault(tok, {})
            bucket[name] = bucket.get(name, 0) + 1
    return index


def search_files(files, query):
    terms = tokenize(query)
    if not terms:
        return []
    out = []
    for name, text in files.items():
        toks = tokenize(text)
        score = 0
        ok = True
        matched = []
        for term in terms:
            c = count_matches(toks, term)
            if c == 0:
                ok = False
                break
            score += c
            matched.append(term)
        if ok:
            out.append({"file": name, "score": score, "terms": sorted(set(matched))})
    out.sort(key=lambda e: (-e["score"], e["file"]))
    return out


def search_index(index, query):
    # Compatibility wrapper: rebuild token streams from counts is not
    # possible, so exact-term search over the index is used here.
    terms = tokenize(query)
    if not terms:
        return []
    hits = {}
    for term in terms:
        for tok, bucket in index.items():
            if tok == term or tok.startswith(term):
                for name, count in bucket.items():
                    entry = hits.setdefault(name, {"file": name, "score": 0, "terms": []})
                    entry["score"] += count
                    entry["terms"].append(term)
    full = [e for e in hits.values() if len(set(e["terms"])) == len(set(terms))]
    full.sort(key=lambda e: (-e["score"], e["file"]))
    for e in full:
        e["terms"] = sorted(set(e["terms"]))
    return full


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


def build_csv_report(results):
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["file", "score", "terms"])
    for r in results:
        writer.writerow([r["file"], r["score"], " ".join(r["terms"])])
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
    ap = argparse.ArgumentParser(description="Offline ranked search over local text files.")
    ap.add_argument("--root", default="data")
    ap.add_argument("--query", required=True)
    ap.add_argument("--json", action="store_true", dest="as_json")
    ap.add_argument("--csv", action="store_true", dest="as_csv")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    root = args.root if os.path.isdir(args.root) else os.path.join(here, args.root)
    files = collect_files(root)
    results = search_files(files, args.query)
    if args.as_csv:
        print(build_csv_report(results), end="")
    elif args.as_json:
        print(json.dumps(build_json_report(args.query, results, len(files)), indent=2, sort_keys=True))
    else:
        for r in results:
            print("%s score=%d terms=%s" % (r["file"], r["score"], ",".join(r["terms"])))
        if not results:
            print("No results.")
    return 0 if results else 1


if __name__ == "__main__":
    sys.exit(main())
