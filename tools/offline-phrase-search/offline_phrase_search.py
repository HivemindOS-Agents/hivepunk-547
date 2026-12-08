#!/usr/bin/env python3
"""offline-phrase-search - offline phrase search over local text files.

No network, stdlib only. See README.md. A query may contain quoted
phrases ("offset search") and bare terms; every phrase must occur
verbatim (case-insensitive) and every bare term must occur as a
token or token prefix. Each hit carries a snippet with a few chars
of context around the first phrase/term match. Emits JSON or CSV.
"""
import argparse, csv, io, json, os, re, sys

TOOL = "offline-phrase-search"
DATASET = "hivepunk-547-db38b7a4/offline-phrase-search-v1"
TEXT_SUFFIXES = (".md", ".txt")
TOKEN_RE = re.compile(r"[a-z0-9]+")
PHRASE_RE = re.compile(r'"([^"]+)"')


def tokenize(text):
    return TOKEN_RE.findall(text.lower())


def parse_query(query):
    phrases = [p.strip().lower() for p in PHRASE_RE.findall(query or "") if p.strip()]
    rest = PHRASE_RE.sub(" ", query or "")
    terms = tokenize(rest)
    return phrases, terms


def term_matches(tokens, term):
    return any(t == term or t.startswith(term) for t in tokens)


def make_snippet(text, phrases, terms, width=40):
    lower = text.lower()
    pos = -1
    needle = ""
    for p in phrases:
        pos = lower.find(p)
        if pos >= 0:
            needle = p
            break
    if pos < 0:
        for term in terms:
            m = re.search(r"[a-z0-9]*" + re.escape(term) + r"[a-z0-9]*", lower)
            if m:
                pos, needle = m.start(), m.group(0)
                break
    if pos < 0:
        return text[:width].replace("\n", " ")
    start = max(0, pos - width)
    end = min(len(text), pos + len(needle) + width)
    snippet = text[start:end].replace("\n", " ")
    return ("..." if start > 0 else "") + snippet + ("..." if end < len(text) else "")


def search_files(files, query):
    phrases, terms = parse_query(query)
    if not phrases and not terms:
        return []
    out = []
    for name in sorted(files):
        text = files[name]
        lower = text.lower()
        if any(p not in lower for p in phrases):
            continue
        toks = tokenize(text)
        if any(not term_matches(toks, t) for t in terms):
            continue
        score = sum(lower.count(p) for p in phrases) + sum(1 for t in terms for tok in toks if tok == t or tok.startswith(t))
        out.append({"file": name, "score": score, "phrases": phrases, "terms": sorted(set(terms)), "snippet": make_snippet(text, phrases, terms)})
    out.sort(key=lambda e: (-e["score"], e["file"]))
    return out


def build_json_report(query, results, file_count):
    phrases, terms = parse_query(query)
    return {"tool": TOOL, "dataset": DATASET, "format": "json-report", "query": query or "", "phrases": phrases, "terms": sorted(set(terms)), "file_count": file_count, "valid": bool(results), "result_count": len(results), "results": results}


def build_csv_report(results):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["file", "score", "phrases", "terms", "snippet"])
    for r in results:
        writer.writerow([r["file"], r["score"], " ".join(r["phrases"]), " ".join(r["terms"]), r["snippet"]])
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
            print("%s score=%d snippet=%s" % (r["file"], r["score"], r["snippet"]))
        if not results:
            print("No results.")
    return 0 if results else 1


if __name__ == "__main__":
    sys.exit(main())
