#!/usr/bin/env python3
"""duplicate-heading-lint - offline Markdown heading linter.

No network. Reads a markdown/text file (default: the bundled
sample_data.md), counts ATX headings (# ...), and flags:

  duplicate_heading  same heading text seen again (case-insensitive,
                     surrounding/extra internal whitespace collapsed);
                     2nd and later occurrence only
  empty_heading      a heading marker with no text, e.g. "##"

Rules:
- Only ATX headings at line start: 1-6 '#' followed by whitespace
  plus text, or '#' markers alone on the line.
- Heading text inside a fenced code block (tilde or backtick fence)
  is skipped.
- The last line is always the count line, singular for one:
  "0 findings" / "1 finding" / "N findings".
- Missing file: PROBLEMS, a file_not_found ERROR line, exit 1,
  0 findings.
- Stateless: every call builds a fresh report.

count_text(text, filename="", strict=False) -> report dict
scan_text is an alias; scan_file(path, strict=False) reads a file;
scan is an alias of scan_file; format_report(report) renders text.
"""
import argparse
import json
import os
import re
import sys

TOOL = "duplicate-heading-lint"
_BT_FENCE = "`" * 3
_TILDE_FENCE = "~" * 3
_HEADING = re.compile(r"^(#{1,6})(?:[ \t]+(.*))?[ \t]*$")


def _body_lines(text):
    lines = (text or "").split("\n")
    out = []
    fence = None
    for line in lines:
        stripped = line.strip()
        marker = None
        if stripped.startswith(_BT_FENCE):
            marker = _BT_FENCE
        elif stripped.startswith(_TILDE_FENCE):
            marker = _TILDE_FENCE
        if fence is None and marker:
            fence = marker
            out.append("")
            continue
        if fence is not None:
            if marker == fence:
                fence = None
            out.append("")
            continue
        out.append(line)
    return out


def _normalise(text):
    return " ".join((text or "").split()).lower()


def count_text(text, filename="", strict=False):
    text = text or ""
    raw_lines = text.split("\n")
    total_lines = len(raw_lines) - 1 if text.endswith("\n") else len(raw_lines)
    if text == "":
        total_lines = 0
    findings = []
    headings = []
    seen = {}
    for lineno, line in enumerate(_body_lines(text), start=1):
        m = _HEADING.match(line)
        if not m:
            continue
        level = len(m.group(1))
        raw_text = (m.group(2) or "").strip()
        # strip optional closing hashes: "## Title ##"
        raw_text = re.sub(r"[ \t]+#+[ \t]*$", "", raw_text).strip()
        key = _normalise(raw_text)
        headings.append({"line": lineno, "column": 1, "level": level, "text": raw_text})
        if not raw_text:
            findings.append({"file": filename, "line": lineno, "column": 1,
                             "kind": "empty_heading", "url": "", "text": "",
                             "level": level, "source": "heading",
                             "message": "heading has no text"})
            continue
        if key in seen:
            findings.append({"file": filename, "line": lineno, "column": 1,
                             "kind": "duplicate_heading", "url": "", "text": raw_text,
                             "level": level, "source": "heading",
                             "message": "heading text already seen: %s" % raw_text})
        else:
            seen[key] = lineno
    return {"tool": TOOL, "file": filename, "strict": bool(strict),
            "valid": not findings, "total_lines": total_lines,
            "heading_count": len(headings), "link_count": len(headings),
            "finding_count": len(findings),
            "headings": headings, "links": headings,
            "findings": findings, "errors": []}


scan_text = count_text


def scan_file(path, strict=False):
    path = str(path)
    try:
        with open(path, newline="", encoding="utf-8") as fh:
            text = fh.read()
    except FileNotFoundError:
        return {"tool": TOOL, "file": path, "strict": bool(strict), "valid": False,
                "total_lines": 0, "heading_count": 0, "link_count": 0, "finding_count": 0,
                "headings": [], "links": [], "findings": [],
                "errors": [{"file": path, "line": 0, "type": "file_not_found",
                            "message": "file not found: %s" % path}]}
    return count_text(text, filename=path, strict=strict)


scan = scan_file


def _count_word(n):
    return "finding" if n == 1 else "findings"


def format_report(report):
    n = report["finding_count"]
    status = "PROBLEMS" if report["errors"] else ("FOUND" if n else "OK")
    lines = ["%s: %s (%d headings, %d %s)" % (status, report["file"], report["heading_count"], n, _count_word(n))]
    for f in report["findings"]:
        lines.append("%s:%d:%d %s: %s" % (f.get("file") or report["file"], f["line"], f["column"], f["kind"], f["message"]))
    for e in report["errors"]:
        lines.append("ERROR: %s:%d: %s: %s" % (e.get("file") or report["file"], e.get("line", 0), e.get("type", "error"), e.get("message", "")))
    lines.append("%d %s" % (n, _count_word(n)))
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Offline linter: flag duplicate and empty Markdown headings.")
    ap.add_argument("path", nargs="?", default="sample_data.md", help="Markdown/text file to check (default: sample_data.md)")
    ap.add_argument("--strict", action="store_true", help="Exit 1 when any finding is present")
    ap.add_argument("--json", action="store_true", dest="as_json")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    path = args.path if os.path.exists(args.path) else os.path.join(here, args.path)
    report = scan_file(path, strict=args.strict)
    report["file"] = args.path
    for f in report["findings"]:
        f["file"] = args.path
    for e in report["errors"]:
        e["file"] = args.path
    if args.as_json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(format_report(report))
    if report["errors"]:
        return 1
    if args.strict and report["finding_count"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
