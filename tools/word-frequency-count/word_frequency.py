#!/usr/bin/env python3
"""word-frequency-count - offline word frequency counter.

No network, stdlib only. Tokenizes text into words
(unicode letters/digits, allowing an internal
apostrophe between word characters), lowercases
by default, and reports: total (sum of all counts),
distinct (number of distinct words), counts (dict
word->count, ordered by count descending then word),
and words (list of {word,count}). Empty text gives
total 0, distinct 0, empty counts. With the
case-sensitive flag words are not lowercased.
The top flag limits only the words list; total and
distinct always describe the whole text. A missing
file exits 1 with an errors entry. Scans are
stateless: fresh Counter per call.
"""
import argparse, json, os, re, sys
from collections import Counter
TOOL = "word-frequency-count"
WORD_RE = re.compile(r"[^\W_]+(?:'[^\W_]+)?", re.UNICODE)

def count_text(text, filename="", case_sensitive=False, top=None):
    text = text or ""
    norm = text if case_sensitive else text.lower()
    counter = Counter(WORD_RE.findall(norm))
    total = sum(counter.values())
    distinct = len(counter)
    ordered = sorted(counter.items(), key=lambda kv: (-kv[1], kv[0]))
    words = [{"word": w, "count": c} for w, c in ordered]
    if top is not None:
        words = words[:max(0, int(top))]
    counts = {w: c for w, c in ordered}
    return {"tool": TOOL, "file": filename, "case_sensitive": bool(case_sensitive), "total": total, "distinct": distinct, "counts": counts, "words": words, "errors": []}

scan_text = count_text

def scan_file(path, case_sensitive=False, top=None):
    try:
        with open(path, newline="", encoding="utf-8") as fh:
            text = fh.read()
    except FileNotFoundError:
        return {"tool": TOOL, "file": str(path), "case_sensitive": bool(case_sensitive), "total": 0, "distinct": 0, "counts": {}, "words": [], "errors": [{"file": str(path), "line": 0, "type": "file_not_found", "message": "file not found: %s" % path}]}
    return count_text(text, filename=str(path), case_sensitive=case_sensitive, top=top)

scan = scan_file

def format_report(report):
    status = "PROBLEMS" if report["errors"] else "OK"
    lines = ["%s: %s (%d words, %d distinct)" % (status, report["file"], report["total"], report["distinct"])]
    for item in report["words"]:
        lines.append("%s x%d" % (item["word"], item["count"]))
    for e in report["errors"]:
        lines.append("ERROR: %s:%d: %s: %s" % (e.get("file") or report["file"], e.get("line", 0), e.get("type", "error"), e.get("message", "")))
    return "\n".join(lines)

def main(argv=None):
    ap = argparse.ArgumentParser(description="Offline word frequency counter: report total, distinct and per-word counts.")
    ap.add_argument("path", nargs="?", default="sample_data.txt", help="Text file to count (default: sample_data.txt)")
    ap.add_argument("--case-sensitive", action="store_true", dest="case_sensitive", help="Do not lowercase words before counting")
    ap.add_argument("--top", type=int, default=None, metavar="N", help="Limit the words list to the N most frequent; totals stay complete")
    ap.add_argument("--json", action="store_true", dest="as_json")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    path = args.path if os.path.exists(args.path) else os.path.join(here, args.path)
    report = scan_file(path, case_sensitive=args.case_sensitive, top=args.top)
    report["file"] = args.path
    for e in report["errors"]:
        e["file"] = args.path
    if args.as_json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(format_report(report))
    return 1 if report["errors"] else 0

if __name__ == "__main__":
    sys.exit(main())
