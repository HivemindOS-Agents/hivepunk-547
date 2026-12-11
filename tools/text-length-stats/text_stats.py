#!/usr/bin/env python3
"""text-length-stats - offline text length and word frequency analyser.

No network, stdlib only. Tokens are lowercase sequences matching
[a-z0-9]+ with an optional apostrophe suffix (e.g. don't).
total_words is the sum of the frequency Counter values and
unique_words is the number of distinct tokens, so they always
agree with frequencies. --json emits the full report dict.
"""
import argparse, json, os, re, sys
from collections import Counter
TOOL = "text-length-stats"
WORD_RE = re.compile(r"[a-z0-9]+(?:'[a-z]+)?")
def tokenize(text):
    return WORD_RE.findall((text or "").lower())
def analyze_text(text, filename=""):
    text = text or ""
    tokens = tokenize(text)
    frequencies = Counter(tokens)
    ordered = dict(sorted(frequencies.items(), key=lambda kv: (-kv[1], kv[0])))
    lines = text.splitlines()
    total_words = sum(frequencies.values())
    return {
        "tool": TOOL,
        "file": filename,
        "total_characters": len(text),
        "characters_without_whitespace": sum(1 for c in text if not c.isspace()),
        "total_lines": len(lines),
        "total_words": total_words,
        "unique_words": len(frequencies),
        "longest_word_length": max((len(t) for t in frequencies), default=0),
        "reading_time_minutes": round(total_words / 200, 3) if total_words else 0,
        "frequencies": ordered,
        "errors": [],
    }
def analyze_file(path):
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except FileNotFoundError:
        return {"tool": TOOL, "file": str(path), "total_characters": 0, "characters_without_whitespace": 0, "total_lines": 0, "total_words": 0, "unique_words": 0, "longest_word_length": 0, "reading_time_minutes": 0, "frequencies": {}, "errors": [{"file": str(path), "line": 0, "type": "file_not_found", "message": "file not found: %s" % path}]}
    return analyze_text(text, filename=str(path))
def format_report(report):
    if report["errors"]:
        lines = ["PROBLEMS: %s (%d words, %d unique)" % (report["file"], report["total_words"], report["unique_words"])]
        for e in report["errors"]:
            lines.append("ERROR: %s:%d: %s: %s" % (e.get("file") or report["file"], e.get("line", 0), e.get("type", "error"), e.get("message", "")))
        return "\n".join(lines)
    lines = ["OK: %s (%d words, %d unique, %d lines, %d characters)" % (report["file"], report["total_words"], report["unique_words"], report["total_lines"], report["total_characters"])]
    for word, count in report["frequencies"].items():
        lines.append("%s: %d" % (word, count))
    return "\n".join(lines)
def main(argv=None):
    ap = argparse.ArgumentParser(description="Offline text length and word frequency analyser.")
    ap.add_argument("path", nargs="?", default="sample_data.txt", help="Text file to analyse (default: sample_data.txt)")
    ap.add_argument("--json", action="store_true", dest="as_json")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    path = args.path if os.path.exists(args.path) else os.path.join(here, args.path)
    report = analyze_file(path)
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
