#!/usr/bin/env python3
"""artifact-link-lint (opp-547-2002) - offline Markdown artifact link linter.

No network, stdlib only. See README.md. v8 adds the insecure-http check.
"""
import argparse, json, os, re, sys

DATASET = "hivepunk-547-db38b7a4/opp-547-2002-artifact-link-lint-v1"
TOOL = "artifact-link-lint"
SAMPLE_FILES = {"README.md": "# Sample\nhttps://docs.python.org/3/library/os.html\n## Untested\nCould not confirm: sample.\n"}
ARTIFACT_NAMES = ("ARTIFACTS.md",)
REQUIRED_LABELS = ("Untested", "Could not confirm")
PLACEHOLDER_HOSTS = ("example.com", "localhost", "127.0.0.1")

URL_RE = re.compile(r"https?://[^\s\)\]<>\"']+")
MD_LINK_RE = re.compile(r"\[([^\]]*)\]\(([^)\s]+)\)")
CODE_FENCE_RE = re.compile(r"```.*?```", re.S)


def strip_code(text):
    return CODE_FENCE_RE.sub(" ", text)


def extract_urls(text):
    return URL_RE.findall(strip_code(text))


def link_targets(text):
    return [m.group(2) for m in MD_LINK_RE.finditer(strip_code(text))]


def is_valid_url(url):
    if not url.startswith(("http://", "https://")):
        return False
    host = url.split("://", 1)[1].split("/", 1)[0].split("?", 1)[0].split(":", 1)[0]
    return "." in host or host in ("localhost", "127.0.0.1")


def is_placeholder_host(url):
    host = url.split("://", 1)[1].split("/", 1)[0].split("?", 1)[0].split(":", 1)[0].lower()
    return host in PLACEHOLDER_HOSTS or host.endswith(".example.com")


def is_insecure_http(url):
    return url.startswith("http://")


def find_empty_link_text(text):
    return [m.group(2) for m in MD_LINK_RE.finditer(strip_code(text)) if not m.group(1).strip()]


def find_placeholder_urls(text):
    return [t for t in link_targets(text) if t.startswith(("http://", "https://")) and is_placeholder_host(t)]


def scan_file(name, text, include_placeholders=False, file_dirs=None):
    body = strip_code(text)
    problems = []
    seen = {}
    for url in URL_RE.findall(body):
        if not is_valid_url(url):
            problems.append("invalid-url:%s:%s" % (name, url))
        if url.endswith((".", ",", ";", ":")):
            problems.append("trailing-punct:%s:%s" % (name, url))
        if is_insecure_http(url) and is_valid_url(url):
            problems.append("insecure-http:%s:%s" % (name, url))
        seen[url] = seen.get(url, 0) + 1
    for url, n in seen.items():
        if n > 1:
            problems.append("duplicate-url:%s:%s" % (name, url))
    for t in link_targets(text):
        if t.startswith(("http://", "https://")):
            if not is_valid_url(t):
                problems.append("invalid-url:%s:%s" % (name, t))
            if is_insecure_http(t) and is_valid_url(t):
                problems.append("insecure-http:%s:%s" % (name, t))
        elif not t.startswith("#"):
            base = (file_dirs or {}).get(name, "")
            if not os.path.isfile(os.path.join(base, t.split("#", 1)[0])):
                problems.append("missing-local-file:%s:%s" % (name, t))
    for url in find_empty_link_text(text):
        problems.append("empty-link-text:%s:%s" % (name, url))
    for label in REQUIRED_LABELS:
        if label not in text:
            problems.append("missing-label:%s:%s" % (name, label))
    if include_placeholders:
        for url in find_placeholder_urls(text):
            problems.append("placeholder-url:%s:%s" % (name, url))
    return {"file": name, "url_count": len(URL_RE.findall(body)), "problems": sorted(set(problems))}


def scan_files(files, include_placeholders=False, file_dirs=None):
    per = [scan_file(n, t, include_placeholders=include_placeholders, file_dirs=file_dirs) for n, t in sorted(files.items())]
    problems = sorted({p for f in per for p in f["problems"]})
    return problems, per


def findings(files, include_placeholders=False, file_dirs=None):
    return scan_files(files, include_placeholders=include_placeholders, file_dirs=file_dirs)[0]


def summarize(files, file_dirs=None):
    return findings(files, file_dirs=file_dirs)


def render_markdown(files, file_dirs=None):
    probs = findings(files, file_dirs=file_dirs)
    if not probs:
        return "No problems found.\n"
    return "\n".join(probs) + "\n"


def build_json_report(files, include_placeholders=False, file_dirs=None):
    problems, per = scan_files(files, include_placeholders=include_placeholders, file_dirs=file_dirs)
    counts = {}
    for p in problems:
        prefix = p.split(":", 1)[0]
        counts[prefix] = counts.get(prefix, 0) + 1
    return {
        "tool": TOOL,
        "dataset": DATASET,
        "format": "json-report",
        "valid": not problems,
        "problem_count": len(problems),
        "check_counts": counts,
        "problems": problems,
        "files": per,
        "include_placeholders": bool(include_placeholders),
    }


def default_files(script_dir):
    out = {}
    for name in ("README.md", "ARTIFACTS.md"):
        p = os.path.join(script_dir, name)
        if os.path.isfile(p):
            out[name] = open(p, encoding="utf-8").read()
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description="Offline Markdown artifact link linter.")
    ap.add_argument("files", nargs="*")
    ap.add_argument("--json", action="store_true", dest="as_json")
    ap.add_argument("--json-report", action="store_true", dest="as_report")
    ap.add_argument("--include-placeholders", action="store_true")
    args = ap.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    if args.files:
        files, dirs = {}, {}
        for f in args.files:
            p = f if os.path.isfile(f) else os.path.join(here, f)
            name = os.path.basename(f)
            files[name] = open(p, encoding="utf-8").read()
            dirs[name] = os.path.dirname(os.path.abspath(p))
    else:
        files, dirs = default_files(here), {n: here for n in default_files(here)}
    if args.as_report:
        print(json.dumps(build_json_report(files, include_placeholders=args.include_placeholders, file_dirs=dirs), indent=2, sort_keys=True))
    elif args.as_json:
        print(json.dumps(findings(files, include_placeholders=args.include_placeholders, file_dirs=dirs), indent=2))
    else:
        print(render_markdown(files, file_dirs=dirs), end="")
    return 0 if not findings(files, include_placeholders=args.include_placeholders, file_dirs=dirs) else 1


if __name__ == "__main__":
    sys.exit(main())
