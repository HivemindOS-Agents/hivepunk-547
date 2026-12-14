#!/usr/bin/env python3
"""artifact-link-lint - offline, stdlib-only link linter.

No network. Reads a markdown/text file (default: the bundled
sample_data.md), lists every http(s) link it can see, and flags:

  empty_url   the link's URL text is empty (e.g. "[x]()")
  no_scheme   the URL text has no scheme (e.g. "[x](example.com)")
  duplicate   the same URL appears again (2nd and later occurrence)

Rules:
- A bare URL in angle brackets, <https://example.com>, is a link
  and is not flagged; the brackets are not part of the URL.
- Inline links [text](url) and their URL are checked.
- Autolinks and link-looking text inside a code span or a fenced
  code block (tilde fence or backtick fence) are skipped.
- The last line of normal output is always the count line, with the
  singular for one: "0 findings" / "1 finding" / "N findings".
- A missing file prints PROBLEMS, a file_not_found ERROR line, exits
  1, and reports 0 findings.
- Scans are stateless: every count_text/scan_text/scan_file call
  builds a fresh report.

count_text(text, filename="", strict=False) -> report dict
scan_text is an alias of count_text; scan_file(path, strict=False)
reads a file; scan is an alias of scan_file; format_report(report)
renders the text form.
"""
import argparse
import json
import os
import re
import sys

TOOL = "artifact-link-lint"

_BT_FENCE = "`" * 3
_TILDE_FENCE = "~" * 3

# [text](url)  and  ![alt](url)
_INLINE = re.compile(r"!?\[([^\]]*)\]\(([^)]*)\)")
# bare URL inside angle brackets: <https://...>
_ANGLE = re.compile(r"<((?:https?|ftp|mailto|tel)[^<>\s]*)>")
# anything scheme-like: scheme:rest
_SCHEME = re.compile(r"^[A-Za-z][A-Za-z0-9+.\-]*:")


def _strip_code(text):
    """Blank out fenced blocks so their text is not read (line numbers kept)."""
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
    return "\n".join(out)


def _strip_inline_code(line):
    """Blank out `...` spans on one line (width kept so columns stay true)."""
    out = []
    i = 0
    while i < len(line):
        ch = line[i]
        if ch == "`":
            end = line.find("`", i + 1)
            if end == -1:
                out.append(line[i:])
                break
            out.append(" " * (end - i + 1))
            i = end + 1
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def _links(text):
    """Return [(lineno, column, source, url)] for every link, in order."""
    body = _strip_code(text)
    found = []
    for lineno, raw in enumerate(body.split("\n"), start=1):
        line = _strip_inline_code(raw)
        spans = []
        for m in _INLINE.finditer(line):
            url = m.group(2).strip()
            if len(url) >= 2 and url.startswith("<") and url.endswith(">"):
                url = url[1:-1].strip()
            spans.append((m.start(), m.end()))
            found.append((lineno, m.start(2) + 1, "inline", url))
        for m in _ANGLE.finditer(line):
            # an angle URL already inside an inline link is not a second link
            if any(s <= m.start(1) < e for s, e in spans):
                continue
            found.append((lineno, m.start(1) + 1, "angle", m.group(1).strip()))
    found.sort(key=lambda t: (t[0], t[1]))
    return found


def count_text(text, filename="", strict=False):
    text = text or ""
    raw_lines = text.split("\n")
    total_lines = len(raw_lines) - 1 if text.endswith("\n") else len(raw_lines)
    if text == "":
        total_lines = 0
    findings = []
    seen = {}
    links = []
    for lineno, column, source, url in _links(text):
        links.append({"line": lineno, "column": column, "source": source, "url": url})
        if url == "":
            findings.append({"file": filename, "line": lineno, "column": column,
                             "kind": "empty_url", "url": url, "source": source,
                             "message": "link has an empty URL"})
            continue
        if not _SCHEME.match(url):
            findings.append({"file": filename, "line": lineno, "column": column,
                             "kind": "no_scheme", "url": url, "source": source,
                             "message": "link URL has no scheme: %s" % url})
            continue
        if url in seen:
            findings.append({"file": filename, "line": lineno, "column": column,
                             "kind": "duplicate", "url": url, "source": source,
                             "message": "link URL already seen: %s" % url})
        else:
            seen[url] = lineno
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
    ap = argparse.ArgumentParser(description="Offline link linter: list http(s) links and flag empty, scheme-less and duplicate URLs.")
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
