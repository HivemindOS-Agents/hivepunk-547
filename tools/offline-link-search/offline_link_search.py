#!/usr/bin/env python3
"""offline-link-search - offline Markdown URL search over local text.

No network, stdlib only. See README.md. Extracts Markdown links
and images ([text](url), ![alt](url)) and bare http(s) URLs from
local .md/.txt files. Markdown destinations are masked before
bare-URL scanning so they are not counted twice. Each row is
classified as external/email/anchor/absolute-path/relative/empty;
empty URLs and http(s) URLs without a host are invalid. Rows are
sorted by (file, line, url, kind). Optional --query keeps URLs
containing the substring (case-insensitive). Emits JSON or CSV.
"""
import argparse, csv, io, json, os, re, sys
from urllib.parse import urlparse

TOOL = "offline-link-search"
DATASET = "hivepunk-547-db38b7a4/offline-link-search-v1"
TEXT_SUFFIXES = (".md", ".txt")
MD_LINK_RE = re.compile(r"(!?)\[([^\]]*)\]\(([^)\s]*)\)")
BARE_RE = re.compile(r"https?://[^\s)>\]]+")


def classify(url):
    if not url:
        return "empty"
    if url.startswith(("http://", "https://")):
        return "external"
    if url.startswith("mailto:"):
        return "email"
    if url.startswith("#"):
        return "anchor"
    if url.startswith("/"):
        return "absolute-path"
    return "relative"


def is_valid(url):
    if not url:
        return False
    if url.startswith(("http://", "https://")):
        return bool(urlparse(url).netloc)
    return True


def extract_links(text, filename="input.md"):
    out = []
    for lineno, line in enumerate(text.splitlines(), 1):
        masked = list(line)
        for m in MD_LINK_RE.finditer(line):
            kind = "image" if m.group(1) else "link"
            url = m.group(3).strip()
            out.append({"file": filename, "line": lineno, "kind": kind, "text": m.group(2), "url": url, "category": classify(url), "valid": is_valid(url)})
            for i in range(m.start(), m.end()):
                masked[i] = " "
        for m in BARE_RE.finditer("".join(masked)):
            url = m.group(0).rstrip(".")
            out.append({"file": filename, "line": lineno, "kind": "bare", "text": "", "url": url, "category": classify(url), "valid": is_valid(url)})
    out.sort(key=lambda r: (r["file"], r["line"], r["url"], r["kind"]))
    return out


def build_index(files):
    rows = []
    for name in sorted(files):
        rows.extend(extract_links(files[name], name))
    rows.sort(key=lambda r: (r["file"], r["line"], r["url"], r["kind"]))
    return rows


def search_rows(rows, query=""):
    q = (query or "").strip().lower()
    if not q:
        return list(rows)
    return [r for r in rows if q in r["url"].lower()]


def format_row(r):
    return "%s:%d %s %s category=%s valid=%s" % (r["file"], r["line"], r["kind"], r["url"], r["category"], "true" if r["valid"] else "false")


def build_json_report(rows, query, file_count):
    return {"tool": TOOL, "dataset": DATASET, "format": "json-report", "query": query or "", "file_count": file_count, "valid": bool(rows) and all(r["valid"] for r in rows), "link_count": len(rows), "links": rows}


def build_csv_report(rows):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["file", "line", "kind", "text", "url", "category", "valid"])
    for r in rows:
        writer.writerow([r["file"], r["line"], r["kind"], r["text"], r["url"], r["category"], str(r["valid"]).lower()])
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
    ap = argparse.ArgumentParser(description="Offline Markdown URL search over local text files.")
    ap.add_argument("--root", default="data")
    ap.add_argument("--query", default="")
    ap.add_argument("--json", action="store_true", dest="as_json")
    ap.add_argument("--csv", action="store_true", dest="as_csv")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    root = args.root if os.path.isdir(args.root) else os.path.join(here, args.root)
    files = collect_files(root)
    rows = search_rows(build_index(files), args.query)
    if args.as_csv:
        print(build_csv_report(rows), end="")
    elif args.as_json:
        print(json.dumps(build_json_report(rows, args.query, len(files)), indent=2, sort_keys=True))
    else:
        for r in rows:
            print(format_row(r))
        if not rows:
            print("No links.")
    return 0 if rows else 1


if __name__ == "__main__":
    sys.exit(main())
