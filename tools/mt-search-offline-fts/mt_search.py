#!/usr/bin/env python3
"""mt-search-offline-fts v2 - offline ranked text search over local files.

No network, stdlib only. See README.md. Queries are AND over bare terms
and quoted phrases. A quoted phrase "a b" matches only when the tokens
are adjacent, in order, in the file's token stream. Score is the summed
occurrence count of bare terms plus the phrase occurrence counts.
"""
import argparse, json, os, re, sys

TOOL = "mt-search-offline-fts"
DATASET = "hivepunk-547-db38b7a4/mt-search-offline-fts-v1"
TEXT_SUFFIXES = (".md", ".txt", ".csv", ".py", ".json", ".html")
TOKEN_RE = re.compile(r"[a-z0-9]+")
PHRASE_RE = re.compile(r'"([^"]*)"')


def tokenize(text):
    return TOKEN_RE.findall(text.lower())


def parse_query(query):
    """Return (bare_terms, phrases); each phrase is a non-empty token list."""
    phrases = [tokenize(m) for m in PHRASE_RE.findall(query)]
    phrases = [p for p in phrases if p]
    rest = PHRASE_RE.sub(" ", query)
    return tokenize(rest), phrases


def count_phrase(tokens, phrase):
    n = len(phrase)
    if n == 0 or n > len(tokens):
        return 0
    return sum(1 for i in range(len(tokens) - n + 1) if tokens[i:i + n] == phrase)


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
    full = [e for e in hits.values() if len(set(e["terms"])) == len(set(terms))]
    full.sort(key=lambda e: (-e["score"], e["file"]))
    for e in full:
        e["terms"] = sorted(set(e["terms"]))
    return full


def search_phrases(files, bare, phrases):
    out = []
    for name, text in files.items():
        toks = tokenize(text)
        score = 0
        ok = True
        for term in set(bare):
            c = toks.count(term)
            if c == 0:
                ok = False
                break
        if not ok:
            continue
        score = sum(toks.count(t) for t in bare if True)
        for ph in phrases:
            c = count_phrase(toks, ph)
            if c == 0:
                ok = False
                break
            score += c
        if ok:
            labels = sorted(set(bare)) + sorted(set('"%s"' % " ".join(p) for p in phrases))
            out.append({"file": name, "score": score, "terms": labels})
    out.sort(key=lambda e: (-e["score"], e["file"]))
    return out


def search_files(files, query):
    bare, phrases = parse_query(query)
    if not phrases:
        return search_index(build_index(files), query)
    return search_phrases(files, bare, phrases)


def build_json_report(query, results, file_count):
    _bare, phrases = parse_query(query)
    return {
        "tool": TOOL,
        "dataset": DATASET,
        "format": "json-report",
        "query": query,
        "terms": tokenize(query),
        "phrases": [" ".join(p) for p in phrases],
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
