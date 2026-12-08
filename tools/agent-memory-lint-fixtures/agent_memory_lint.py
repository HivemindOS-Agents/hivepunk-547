#!/usr/bin/env python3
"""Lint local agent-memory fixture files. Offline, deterministic."""
import argparse, csv, json, re, sys
from pathlib import Path

SECRET_RE = re.compile(r"(?i)(api[_-]?key|password|passwd|secret|token)\s*[:=]\s*\S+")
DATE_RE = re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b")

def lint_file(path, cutoff="2020-01-01"):
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    issues = []
    if not text.strip():
        issues.append("empty-file")
    lines = text.splitlines()
    first = next((ln.strip() for ln in lines if ln.strip()), "")
    if first and not first.startswith("# "):
        issues.append("missing-title")
    if SECRET_RE.search(text):
        issues.append("secret-like-token")
    for m in DATE_RE.finditer(text):
        if m.group(1) + "-" + m.group(2) + "-" + m.group(3) < cutoff:
            issues.append("stale-date")
            break
    return [{"file": Path(path).name, "issue": i} for i in sorted(set(issues))]

def lint_paths(paths, cutoff="2020-01-01"):
    rows = []
    for p in paths:
        rows.extend(lint_file(p, cutoff))
    return sorted(rows, key=lambda r: (r["file"], r["issue"]))

def main(argv=None):
    ap = argparse.ArgumentParser(description="Lint agent-memory fixtures")
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--cutoff", default="2020-01-01")
    ap.add_argument("--format", choices=["text", "json", "csv"], default="text")
    args = ap.parse_args(argv)
    paths = []
    for raw in args.paths:
        p = Path(raw)
        paths.extend(sorted(p.glob("*") if p.is_dir() else [p]))
    rows = lint_paths([p for p in paths if p.is_file()], args.cutoff)
    if args.format == "json":
        print(json.dumps(rows, indent=2))
    elif args.format == "csv":
        w = csv.writer(sys.stdout, lineterminator="\n")
        w.writerow(["file", "issue"])
        for r in rows:
            w.writerow([r["file"], r["issue"]])
    else:
        for r in rows:
            print(f"{r['file']}: {r['issue']}")
    return 1 if rows else 0

if __name__ == "__main__":
    raise SystemExit(main())
