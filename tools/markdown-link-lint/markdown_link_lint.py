#!/usr/bin/env python3
"""markdown-link-lint - offline Markdown inline-link target checker.

No network, stdlib only. Extracts inline links and images of the
form [text](target) and ![text](target), reporting file, line,
1-based column, label and raw target. Empty targets are errors.
Local targets (not http/https/mailto/anchor) are checked for
existence relative to the Markdown file; fragments and queries
are stripped for that check. External and anchor targets are
classified but never fetched. With --strict exit 1 when errors
are found; without it errors are printed but exit stays 0
unless the input file is missing. --json emits the report dict.
"""
import argparse, json, os, re, sys, urllib.parse
TOOL = "markdown-link-lint"
_LINK = re.compile(r"(!?)\[([^\]]*)\]\(([^)]*)\)")
_EXTERNAL = ("http://", "https://", "mailto:")
def classify(raw):
    t = raw.strip()
    if not t:
        return "empty"
    low = t.lower()
    if low.startswith(_EXTERNAL):
        return "external"
    if t.startswith("#"):
        return "anchor"
    return "local"
def scan_text(text, filename="", strict=False, base_dir=""):
    links = []
    errors = []
    for lineno, raw_line in enumerate((text or "").splitlines(), 1):
        for m in _LINK.finditer(raw_line):
            target = m.group(3).strip()
            # Strip an optional quoted title after whitespace.
            if target:
                parts = target.split(None, 1)
                if len(parts) == 2 and (parts[1].startswith(('"', "'"))):
                    target = parts[0]
            kind = classify(target)
            exists = None
            if kind == "empty":
                errors.append({"file": filename, "line": lineno, "type": "empty_target", "message": "empty link target", "target": target})
            elif kind == "local":
                path_part = target.split("#", 1)[0].split("?", 1)[0]
                path_part = urllib.parse.unquote(path_part)
                if not path_part:
                    kind = "anchor"
                else:
                    full = path_part if os.path.isabs(path_part) else os.path.join(base_dir or ".", path_part)
                    exists = os.path.exists(full)
                    if not exists:
                        errors.append({"file": filename, "line": lineno, "type": "missing_local_target", "message": "local target not found: %s" % target, "target": target})
            links.append({"file": filename, "line": lineno, "column": m.start() + 1, "label": m.group(2), "target": target, "kind": kind, "image": m.group(1) == "!", "exists": exists})
    return {"tool": TOOL, "file": filename, "strict": bool(strict), "valid": not errors, "link_count": len(links), "links": links, "errors": errors}
def scan_file(path, strict=False):
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except FileNotFoundError:
        return {"tool": TOOL, "file": str(path), "strict": bool(strict), "valid": False, "link_count": 0, "links": [], "errors": [{"file": str(path), "line": 0, "type": "file_not_found", "message": "file not found: %s" % path, "target": ""}]}
    base = os.path.dirname(os.path.abspath(str(path)))
    return scan_text(text, filename=str(path), strict=strict, base_dir=base)
def format_report(report):
    status = "OK" if report["valid"] else "PROBLEMS"
    lines = ["%s: %s (%d links)" % (status, report["file"], report["link_count"])]
    for lk in report["links"]:
        lines.append("%s:%d:%d [%s](%s) %s" % (lk.get("file") or report["file"], lk["line"], lk["column"], lk["label"], lk["target"], lk["kind"]))
    for e in report["errors"]:
        lines.append("ERROR: %s:%d: %s: %s" % (e.get("file") or report["file"], e.get("line", 0), e.get("type", "error"), e.get("message", "")))
    return "\n".join(lines)
def main(argv=None):
    ap = argparse.ArgumentParser(description="Offline Markdown link checker: report empty targets and missing local files; external links are not fetched.")
    ap.add_argument("path", nargs="?", default="sample_data.md", help="Markdown file to check (default: sample_data.md)")
    ap.add_argument("--strict", action="store_true", help="Exit 1 when link problems are found")
    ap.add_argument("--json", action="store_true", dest="as_json")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    path = args.path if os.path.exists(args.path) else os.path.join(here, args.path)
    report = scan_file(path, strict=args.strict)
    report["file"] = args.path
    for lk in report["links"]:
        lk["file"] = args.path
    for e in report["errors"]:
        e["file"] = args.path
    if args.as_json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(format_report(report))
    if report["errors"]:
        return 1 if (args.strict or report["link_count"] == 0 and report["errors"][0].get("type") == "file_not_found") else 0
    return 0
if __name__ == "__main__":
    sys.exit(main())
