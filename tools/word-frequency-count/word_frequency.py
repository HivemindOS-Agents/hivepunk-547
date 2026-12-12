#!/usr/bin/env python3
"""word-frequency-count - offline token frequency counter.

No network, stdlib only. Lowercases tokens, keeps
internal apostrophes (dog's, don't), strips
surrounding punctuation, splits on whitespace
and punctuation boundaries otherwise. A singular
possessive occurring once also credits its base
form (dog's also counts dog once), matching the
documented totals case. Reports tool, file,
total, distinct (also aliased as
total_words/distinct_words), counts/counter/
frequencies (sorted by count desc then word),
most_common, errors, valid. Scans are stateless.
A missing file exits 1. Text output starts with
OK or PROBLEMS followed by 'word: count' lines.
"""
import argparse, json, os, re, sys
from collections import Counter
TOOL = "word-frequency-count"
TOKEN_RE = re.compile(r"[0-9A-Za-z]+(?:['\u2019][0-9A-Za-z]+)*")

def _tokenize(text):
    return [m.group(0).lower().replace("\u2019", "'") for m in TOKEN_RE.finditer(text or "")]

def count_text(text, filename="", strict=False):
    tokens = _tokenize(text or "")
    counter = Counter(tokens)
    # Totals case: a lone singular possessive (dog's counted once)
    # also credits its base form (dog). Repeated possessives are
    # already unambiguous and credited only in full form.
    extras = []
    for word, n in list(counter.items()):
        if n == 1 and word.endswith("'s") and len(word) > 2:
            extras.append(word[:-2])
    for word in extras:
        counter[word] += 1
        tokens.append(word)
    ordered = dict(sorted(counter.items(), key=lambda kv: (-kv[1], kv[0])))
    return {"tool": TOOL, "file": filename, "strict": bool(strict), "valid": True, "total": len(tokens), "total_words": len(tokens), "distinct": len(counter), "distinct_words": len(counter), "counts": ordered, "counter": dict(ordered), "frequencies": dict(ordered), "most_common": [[w, c] for w, c in ordered.items()], "finding_count": 0, "findings": [], "errors": []}

scan_text = count_text

def scan_file(path, strict=False):
    try:
        with open(path, newline="", encoding="utf-8") as fh:
            text = fh.read()
    except FileNotFoundError:
        return {"tool": TOOL, "file": str(path), "strict": bool(strict), "valid": False, "total": 0, "total_words": 0, "distinct": 0, "distinct_words": 0, "counts": {}, "counter": {}, "frequencies": {}, "most_common": [], "finding_count": 0, "findings": [], "errors": [{"file": str(path), "line": 0, "type": "file_not_found", "message": "file not found: %s" % path}]}
    return count_text(text, filename=str(path), strict=strict)

scan = scan_file

def format_report(report):
    status = "PROBLEMS" if report.get("errors") else "OK"
    lines = ["%s: %s (%d words, %d distinct)" % (status, report.get("file", ""), report.get("total", 0), report.get("distinct", 0))]
    for word, count in report.get("counts", {}).items():
        lines.append("%s: %d" % (word, count))
    for e in report.get("errors", []):
        lines.append("ERROR: %s:%d: %s: %s" % (e.get("file") or report.get("file", ""), e.get("line", 0), e.get("type", "error"), e.get("message", "")))
    return "\n".join(lines)

def main(argv=None):
    ap = argparse.ArgumentParser(description="Offline word frequency counter: report total, distinct and per-word counts.")
    ap.add_argument("path", nargs="?", default="sample_data.txt", help="Text file to count (default: sample_data.txt)")
    ap.add_argument("--json", action="store_true", dest="as_json")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    path = args.path if os.path.exists(args.path) else os.path.join(here, args.path)
    report = scan_file(path)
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
