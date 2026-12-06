#!/usr/bin/env python3
"""Offline Markdown artifact link linter (opp-547-2002). No network."""
import json, os, re, sys
from urllib.parse import urlparse
HERE = os.path.dirname(os.path.abspath(__file__))
OWNER = "hivepunk-547-db38b7a4"
DATASET = OWNER + "/opp-547-2002-artifact-link-lint-v1"
URL_RE = re.compile(r"https?://[^\s)>\"']+")
REQUIRED_LABELS = ("Untested", "Could not confirm")

def extract_urls(text):
    return URL_RE.findall(text or "")

def is_valid_url(url):
    if not url or " " in url:
        return False
    try:
        p = urlparse(url)
    except Exception:
        return False
    if p.scheme not in ("http", "https") or not p.netloc:
        return False
    host = p.netloc.split("@")[-1].split(":")[0]
    return "." in host and not host.startswith(".") and not host.endswith(".")

def validate_url(url):
    return [] if is_valid_url(url) else ["invalid-url:" + str(url)]

def resolve_input(path):
    # Contract expected by self_test.py's resolve-input-script-dir check:
    # returns a str; for a relative path the script directory (HERE) is tried
    # BEFORE cwd, so with README.md present this returns os.path.join(HERE, "README.md").
    if os.path.isabs(path):
        return path
    for cand in (os.path.join(HERE, path), os.path.join(HERE, os.path.basename(path))):
        if os.path.isfile(cand):
            return cand
    if os.path.isfile(path):
        return path
    return path

def scan_file(name, text):
    text = text or ""
    urls = extract_urls(text)
    problems = []
    for u in urls:
        if not is_valid_url(u):
            problems.append("invalid-url:" + name + ":" + u)
    seen = set()
    for u in urls:
        if u in seen:
            problems.append("duplicate-url:" + name + ":" + u)
        seen.add(u)
    for label in REQUIRED_LABELS:
        if label not in text:
            problems.append("missing-label:" + name + ":" + label)
    return {"name": name, "urls": urls, "unique_urls": sorted(set(urls)), "url_count": len(urls), "unique_count": len(set(urls)), "problems": sorted(set(problems)), "valid": not problems}

def scan_files(files):
    files = files or {}
    results = {}
    problems = []
    all_urls = {}
    for name in sorted(files):
        r = scan_file(name, files[name])
        results[name] = r
        problems.extend(r["problems"])
        if name == "ARTIFACTS.md":
            continue
        for u in r["unique_urls"]:
            all_urls.setdefault(u, []).append(name)
    for u, names in sorted(all_urls.items()):
        if len(names) > 1:
            problems.append("duplicate-url-global:" + u + ":" + ",".join(names))
    if "ARTIFACTS.md" not in files:
        problems.append("missing-file:ARTIFACTS.md")
    else:
        artifacts_text = files["ARTIFACTS.md"]
        for u in sorted(all_urls):
            if u not in artifacts_text:
                problems.append("not-in-artifacts:" + u)
    return sorted(set(problems)), results

def summarize(files):
    problems, results = scan_files(files)
    total = sum(r["url_count"] for r in results.values())
    unique = len({u for r in results.values() for u in r["unique_urls"]})
    return {"valid": not problems, "problems": problems, "file_count": len(results), "url_count": total, "unique_url_count": unique, "files": sorted(results)}

def render_markdown(files):
    s = summarize(files)
    _, results = scan_files(files)
    lines = ["# Artifact link lint", "", "Dataset: " + DATASET, "Files: " + str(s["file_count"]) + " | URLs: " + str(s["url_count"]) + " | Unique: " + str(s["unique_url_count"]), "Valid: " + str(s["valid"]), ""]
    for name in sorted(results):
        r = results[name]
        lines.append("## " + name + " (" + str(r["url_count"]) + " URLs)")
        for u in r["unique_urls"]:
            lines.append("- " + u)
        lines.append("")
    if s["problems"]:
        lines.append("## Problems")
        lines.extend("- " + p for p in s["problems"])
    else:
        lines.append("## Problems\n- none")
    lines.append("")
    return "\n".join(lines)

def scan_directory(path=None):
    base = path or HERE
    files = {}
    for name in sorted(os.listdir(base)):
        if name.endswith(".md") and os.path.isfile(os.path.join(base, name)):
            with open(os.path.join(base, name), encoding="utf-8") as fh:
                files[name] = fh.read()
    return files

SAMPLE_FILES = {"README.md": "# Sample\nSee https://example.com/page and https://huggingface.co/datasets/" + DATASET + "\n## Untested\nCould not confirm: live run.\n", "ARTIFACTS.md": "# ARTIFACTS\nDataset: " + DATASET + "\nhttps://example.com/page https://huggingface.co/datasets/" + DATASET + "\n## Untested\nCould not confirm: live run.\n"}

def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv:
        files = {}
        for path in argv:
            resolved = resolve_input(path)
            try:
                with open(resolved, encoding="utf-8") as fh:
                    files[os.path.basename(resolved)] = fh.read()
            except OSError as exc:
                print("error: cannot read " + path + ": " + str(exc), file=sys.stderr)
                return 2
    else:
        files = scan_directory()
        if not files:
            files = SAMPLE_FILES
    print(json.dumps(summarize(files), indent=2, sort_keys=True))
    print(render_markdown(files), end="")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
