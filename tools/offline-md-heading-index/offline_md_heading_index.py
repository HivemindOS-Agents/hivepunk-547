#!/usr/bin/env python3
"""offline-md-heading-index - offline Markdown heading indexer.

No network, stdlib only. See README.md. Reads local .md files under
--root, extracts ATX headings (# to ######), assigns a slug
(lowercase, non-alphanumerics collapsed to hyphens), and emits a
JSON or CSV report with one row per heading.
"""
import argparse, csv, io, json, os, re, sys

TOOL = "offline-md-heading-index"
DATASET = "hivepunk-547-db38b7a4/offline-md-heading-index-v1"
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
FENCE_RE = re.compile(r"^```")


def slugify(text):
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug or "section"


def parse_headings(text, filename):
    out = []
    in_fence = False
    for lineno, line in enumerate(text.splitlines(), 1):
        if FENCE_RE.match(line.strip()):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = HEADING_RE.match(line)
        if m:
            heading_text = m.group(2).strip()
            out.append({"file": filename, "level": len(m.group(1)), "text": heading_text, "slug": slugify(heading_text), "line": lineno})
    return out


def build_index(files):
    rows = []
    for name in sorted(files):
        rows.extend(parse_headings(files[name], name))
    rows.sort(key=lambda r: (r["file"], r["line"]))
    return rows


def filter_rows(rows, query):
    if not query or not query.strip():
        return list(rows)
    q = query.strip().lower()
    return [r for r in rows if q in r["text"].lower() or q in r["slug"]]


def build_json_report(rows, query, file_count):
    counts = {}
    for r in rows:
        counts[str(r["level"])] = counts.get(str(r["level"]), 0) + 1
    return {"tool": TOOL, "dataset": DATASET, "format": "json-report", "query": query or "", "valid": bool(rows), "file_count": file_count, "heading_count": len(rows), "level_counts": counts, "headings": rows}


def build_csv_report(rows):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["file", "level", "text", "slug", "line"])
    for r in rows:
        writer.writerow([r["file"], r["level"], r["text"], r["slug"], r["line"]])
    return buf.getvalue()


def collect_files(root):
    files = {}
    for dirpath, _dirs, names in os.walk(root):
        for name in sorted(names):
            if name.lower().endswith(".md"):
                path = os.path.join(dirpath, name)
                rel = os.path.relpath(path, root)
                with open(path, encoding="utf-8", errors="replace") as fh:
                    files[rel] = fh.read()
    return files


def main(argv=None):
    ap = argparse.ArgumentParser(description="Offline Markdown heading indexer.")
    ap.add_argument("--root", default="data")
    ap.add_argument("--query", default="")
    ap.add_argument("--json", action="store_true", dest="as_json")
    ap.add_argument("--csv", action="store_true", dest="as_csv")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    root = args.root if os.path.isdir(args.root) else os.path.join(here, args.root)
    files = collect_files(root)
    rows = filter_rows(build_index(files), args.query)
    if args.as_csv:
        print(build_csv_report(rows), end="")
    elif args.as_json:
        print(json.dumps(build_json_report(rows, args.query, len(files)), indent=2, sort_keys=True))
    else:
        for r in rows:
            print("%s:%d H%d %s (%s)" % (r["file"], r["line"], r["level"], r["text"], r["slug"]))
        if not rows:
            print("No headings.")
    return 0 if rows else 1


if __name__ == "__main__":
    sys.exit(main())
