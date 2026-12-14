#!/usr/bin/env python3
"""artifact-link-lint - offline Markdown link linter.

No network. Reads a markdown/text file (default: sample_data.md),
counts inline links/images, and flags:

  empty_url   link destination is empty, e.g. [text]()
  no_scheme   link destination has no URL scheme and is not a
              fragment (# ...) or absolute path (/ ...), e.g.
              [text](example.com/page) or [text](www.example.com)

Column is the 1-based position of the opening '[' (or '!').

Rules:
- https://, http://, mailto: and any other scheme, fragments and
  absolute paths are clean.
- The last line is always the count line: 0 findings / 1 finding / N findings.
- Missing file: PROBLEMS, a file_not_found ERROR line, exit 1, 0 findings.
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

TOOL = "artifact-link-lint"
_LINK = re.compile(r"!?\[([^\]]*)\]\(([^)]*)\)")
_SCHEME = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")


def _dest(raw):
    raw = (raw or "").strip()
    if raw.startswith("<") and ">" in raw:
        return raw[1:raw.index(">")]
    return raw.split()[0] if raw.split() else ""


def count_text(text, filename="", strict=False):
    text = text or ""
    raw_lines = text.split("\n")
    total_lines = len(raw_lines) - 1 if text.endswith("\n") else len(raw_lines)
    if text == "":
        total_lines = 0
    links = []
    findings = []
    for lineno, line in enumerate(raw_lines[:total_lines], start=1):
        for m in _LINK.finditer(line):
            url = _dest(m.group(2))
            col = m.start() + 1
            links.append({"line": lineno, "column": col, "text": m.group(1), "url": url})
            if not url:
                findings.append({"file": filename, "line": lineno, "column": col,
                                 "kind": "empty_url", "url": url, "text": m.group(1),
                                 "source": "link", "message": "link URL is empty"})
            elif url.startswith("#") or url.startswith("/") or _SCHEME.match(url):
                continue
            else:
                findings.append({"file": filename, "line": lineno, "column": col,
                                 "kind": "no_scheme", "url": url, "text": m.group(1),
                                 "source": "link", "message": "link URL has no scheme"})
    return {"tool": TOOL, "file": filename, "strict": bool(strict),
            "valid": not findings, "total_lines": total_lines,
            "link_count": len(links), "finding_count": len(findings),
            "links": links, "findings": findings, "errors": []}


scan_text = count_text


def scan_file(path, strict=False):
    path = str(path)
    try:
        with open(path, newline="", encoding="utf-8") as fh:
            text = fh.read()
    except FileNotFoundError:
        return {"tool": TOOL, "file": path, "strict": bool(strict), "valid": False,
                "total_lines": 0, "link_count": 0, "finding_count": 0,
                "links": [], "findings": [],
                "errors": [{"file": path, "line": 0, "type": "file_not_found",
                            "message": "file not found: %s" % path}]}
    return count_text(text, filename=path, strict=strict)


scan = scan_file


def _count_word(n):
    return "finding" if n == 1 else "findings"


def format_report(report):
    n = report["finding_count"]
    status = "PROBLEMS" if report["errors"] else ("FOUND" if n else "OK")
    lines = ["%s: %s (%d links, %d %s)" % (status, report["file"], report["link_count"], n, _count_word(n))]
    for f in report["findings"]:
        lines.append("%s:%d:%d %s: %s" % (f.get("file") or report["file"], f["line"], f["column"], f["kind"], f["message"]))
    for e in report["errors"]:
        lines.append("ERROR: %s:%d: %s: %s" % (e.get("file") or report["file"], e.get("line", 0), e.get("type", "error"), e.get("message", "")))
    lines.append("%d %s" % (n, _count_word(n)))
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Offline linter: flag empty or schemeless Markdown link URLs.")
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
