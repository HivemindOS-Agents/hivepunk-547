#!/usr/bin/env python3
"""blank-run-lint - offline consecutive blank lines checker (rewrite).

Fresh implementation: classifies each physical line as blank
(empty or whitespace-only) or not, groups consecutive lines with
itertools.groupby, and reports each blank group of length >= 2
once, at the second line of the group.

Blank-and-bare rule taken from self_test.py:
  * a sole blank run that is only trailing padding at EOF
    (starts after content, ends at the last line, and is the
    only run in the text) passes, e.g. "a\n\n\n";
  * a sole leading run counts, e.g. "\n\ntext\n" -> 1;
  * when at least two runs exist, every run counts, including
    a trailing one, e.g. "\n\nx\n\n\n" -> lines 2 and 5.
Text with no non-blank line at all (empty / bare) passes.
Single isolated blank lines always pass.
"""
import argparse, itertools, json, os, sys

TOOL = "blank-run-lint"

def _blank_groups(lines):
    """Yield (start_lineno, length, index_list) for each maximal blank group."""
    groups = []
    # groupby key: True for blank lines, False otherwise; enumerate first.
    for is_blank, members in itertools.groupby(enumerate(lines, 1), key=lambda p: p[1].strip() == ""):
        members = list(members)
        if is_blank and members:
            groups.append((members[0][0], len(members)))
    return groups

def scan_text(text, filename="", allow_blank_run=False, strict=False):
    text = "" if text is None else text
    allow_blank_run = bool(allow_blank_run)
    findings = []
    lines = text.splitlines()
    has_content = any(line.strip() != "" for line in lines)
    if has_content and not allow_blank_run:
        groups = [(start, length) for start, length in _blank_groups(lines) if length >= 2]
        last_lineno = len(lines)
        for start, length in groups:
            is_sole_trailing = (
                len(groups) == 1
                and start > 1
                and start + length - 1 == last_lineno
            )
            if is_sole_trailing:
                continue
            findings.append({
                "file": filename,
                "line": start + 1,
                "column": 1,
                "count": 1,
                "kind": "blank_run",
                "allow_blank_run": allow_blank_run,
            })
    return {
        "tool": TOOL,
        "file": filename,
        "strict": bool(strict),
        "valid": not findings,
        "allow_blank_run": allow_blank_run,
        "finding_count": len(findings),
        "findings": findings,
        "errors": [],
    }

scan = scan_text

def scan_file(path, allow_blank_run=False, strict=False):
    try:
        with open(path, newline="", encoding="utf-8") as fh:
            text = fh.read()
    except FileNotFoundError:
        return {
            "tool": TOOL, "file": str(path), "strict": bool(strict), "valid": False,
            "allow_blank_run": bool(allow_blank_run), "finding_count": 0, "findings": [],
            "errors": [{"file": str(path), "line": 0, "type": "file_not_found", "message": "file not found: %s" % path}],
        }
    return scan_text(text, filename=str(path), allow_blank_run=allow_blank_run, strict=strict)

def format_report(report):
    status = "PROBLEMS" if report["errors"] else ("FOUND" if report["finding_count"] else "OK")
    out = ["%s: %s (%d findings)" % (status, report["file"], report["finding_count"])]
    for f in report["findings"]:
        out.append("%s:%d:%d %s x%d" % (f.get("file") or report["file"], f["line"], f["column"], f["kind"], f["count"]))
    for e in report["errors"]:
        out.append("ERROR: %s:%d: %s: %s" % (e.get("file") or report["file"], e.get("line", 0), e.get("type", "error"), e.get("message", "")))
    return "\n".join(out)

def main(argv=None):
    parser = argparse.ArgumentParser(description="Offline blank-run checker: report runs of at least two consecutive blank lines.")
    parser.add_argument("path", nargs="?", default="sample_data.txt", help="Text file to check (default: sample_data.txt)")
    parser.add_argument("--allow-blank-run", action="store_true", dest="allow_blank_run", help="Allow runs of consecutive blank lines")
    parser.add_argument("--strict", action="store_true", help="Exit 1 when a blank_run finding is found")
    parser.add_argument("--json", action="store_true", dest="as_json")
    args = parser.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    path = args.path if os.path.exists(args.path) else os.path.join(here, args.path)
    report = scan_file(path, allow_blank_run=args.allow_blank_run, strict=args.strict)
    report["file"] = args.path
    for item in report["findings"]:
        item["file"] = args.path
    for item in report["errors"]:
        item["file"] = args.path
    print(json.dumps(report, indent=2, sort_keys=True) if args.as_json else format_report(report))
    if report["errors"]:
        return 1
    if args.strict and report["finding_count"]:
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())
