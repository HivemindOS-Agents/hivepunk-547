#!/usr/bin/env python3
"""Offline Markdown artifact link linter. No network. Stdlib only."""
import json, os, re, sys
from urllib.parse import urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
OWNER = "hivepunk-547-db38b7a4"
DATASET = OWNER + "/opp-547-2002-artifact-link-lint-v1"
URL = "https://docs.python.org/3/library/os.html"
HFURL = "https://huggingface.co/datasets/" + DATASET
TAIL = "\n## Untested\nCould not confirm: x.\n"
SAMPLE_FILES = {"README.md": "# T\n" + URL + " " + HFURL + TAIL, "ARTIFACTS.md": "# ARTIFACTS\n" + URL + " " + HFURL + TAIL}
URL_RE = re.compile(r"https?://[^\s)>\"'\]]+")
LINK_RE = re.compile(r"\[([^\]]*)\]\(\s*(?:<([^>]+)>|([^)\s]+))")
PLACEHOLDER_HOSTS = ("example.com", "localhost", "127.0.0.1")

def strip_code(text):
    text = re.sub(r"^(?:```|~~~)[\s\S]*?(?:^(?:```|~~~)|$)", "", text, flags=re.M)
    return re.sub(r"`[^`\n]*`", "", text)

def extract_urls(text):
    return URL_RE.findall(strip_code(text or ""))

def is_valid_url(u):
    try:
        p = urlparse(u)
    except Exception:
        return False
    if p.scheme not in ("http", "https") or not p.hostname:
        return False
    return "." in p.hostname or p.hostname == "localhost"

def host_of(u):
    try:
        return (urlparse(u).hostname or "").lower()
    except Exception:
        return ""

def is_placeholder_host(u):
    h = host_of(u)
    return h in PLACEHOLDER_HOSTS or h.endswith(".example.com")

def find_placeholder_urls(text):
    out = []
    for m in LINK_RE.finditer(strip_code(text or "")):
        t = m.group(2) or m.group(3)
        if t and is_placeholder_host(t):
            out.append(t)
    return out

def find_empty_link_text(text):
    return [m.group(1) for m in re.finditer(r"\[\]\(([^)\s]+)\)", strip_code(text or ""))]

def markdown_link_targets(text):
    return [(m.group(2) or m.group(3)) for m in LINK_RE.finditer(strip_code(text or "")) if (m.group(2) or m.group(3))]

def scan_file(name, text, include_placeholders=False, known_files=None, file_dir=None):
    text = text or ""
    problems, urls = [], extract_urls(text)
    seen = set()
    for u in urls:
        if not is_valid_url(u):
            problems.append("invalid-url:%s:%s" % (name, u))
        if u.startswith("http://"):
            problems.append("insecure-scheme:%s:%s" % (name, u))
        if u and u[-1] in ".,;:!?":
            problems.append("trailing-punct:%s:%s" % (name, u))
        if is_placeholder_host(u):
            problems.append("placeholder-host:%s:%s" % (name, u))
        if u in seen:
            problems.append("duplicate-url:%s:%s" % (name, u))
        seen.add(u)
    for u in find_empty_link_text(text):
        problems.append("empty-link-text:%s:%s" % (name, u))
    if include_placeholders:
        for u in find_placeholder_urls(text):
            problems.append("placeholder-url:%s:%s" % (name, u))
    for target in markdown_link_targets(text):
        if target.startswith(("#", "http://", "https://", "mailto:")):
            continue
        path = target.split("#", 1)[0]
        if not path:
            continue
        exists = False
        if known_files is not None:
            exists = path in known_files or os.path.basename(path) in known_files or path in (known_files or {})
            # known_files may be dict name->text or set of names; also check joined with file dir name
            if not exists and file_dir:
                exists = os.path.isfile(os.path.join(file_dir, path))
        elif file_dir:
            exists = os.path.isfile(os.path.join(file_dir, path))
        if known_files is not None and not exists:
            problems.append("missing-local-file:%s:%s" % (name, path))
        elif known_files is None and file_dir and not exists:
            problems.append("missing-local-file:%s:%s" % (name, path))
    for label in ("Untested", "Could not confirm"):
        if label not in text:
            problems.append("missing-label:%s:%s" % (name, label))
    return {"file": name, "problems": sorted(problems), "urls": list(urls), "url_count": len(urls)}

def scan_files(files, include_placeholders=False, file_dirs=None):
    files = files or {}
    file_dirs = file_dirs or {}
    known = set(files.keys())
    details, problems = [], []
    for name in sorted(files):
        d = scan_file(name, files[name], include_placeholders=include_placeholders, known_files=known, file_dir=file_dirs.get(name))
        details.append(d)
        problems.extend(d["problems"])
    if "ARTIFACTS.md" not in files:
        problems.append("missing-file:ARTIFACTS.md")
    else:
        art_urls = set(extract_urls(files.get("ARTIFACTS.md", "")))
        for name in sorted(files):
            if name == "ARTIFACTS.md":
                continue
            for u in extract_urls(files[name]):
                if u not in art_urls:
                    problems.append("not-in-artifacts:%s:%s" % (name, u))
    # duplicate-url-global: same url in >1 file and not covered by ARTIFACTS.md
    from collections import defaultdict
    where = defaultdict(set)
    for name in sorted(files):
        for u in extract_urls(files[name]):
            where[u].add(name)
    art_urls = set(extract_urls(files.get("ARTIFACTS.md", ""))) if "ARTIFACTS.md" in files else set()
    for u, names in where.items():
        if len(names) > 1 and u not in art_urls:
            for name in sorted(names)[1:]:
                problems.append("duplicate-url-global:%s:%s" % (name, u))
    problems = sorted(set(problems))
    return problems, {"files": details}

def findings(files, include_placeholders=False, file_dirs=None):
    return scan_files(files, include_placeholders=include_placeholders, file_dirs=file_dirs)[0]

def summarize(files, include_placeholders=False, file_dirs=None):
    problems, details = scan_files(files, include_placeholders=include_placeholders, file_dirs=file_dirs)
    return {"valid": not problems, "problem_count": len(problems), "problems": problems, "file_count": len(files or {}), "files": sorted((files or {}).keys()), "include_placeholders": bool(include_placeholders)}

def render_markdown(files, include_placeholders=False, file_dirs=None):
    s = summarize(files, include_placeholders=include_placeholders, file_dirs=file_dirs)
    lines = ["# artifact-link-lint", "", "Dataset: " + DATASET, "Valid: " + str(s["valid"]), "Problem count: " + str(s["problem_count"]), ""]
    if s["problems"]:
        lines.append("## Problems")
        lines.extend("- " + p for p in s["problems"])
    else:
        lines.append("## Problems\n- none")
    lines += ["", "## Untested", "Could not confirm: a fresh run outside the runner.", ""]
    return "\n".join(lines)

def build_json_report(files, include_placeholders=False, file_dirs=None):
    """Offline JSON report (a dict, not the --json list) for existing findings.
    Deterministic: sorted checks/files, no timestamp, no network."""
    files = files or {}
    problems, details = scan_files(files, include_placeholders=include_placeholders, file_dirs=file_dirs)
    check_counts = {}
    for p in problems:
        check = p.split(":", 1)[0]
        check_counts[check] = check_counts.get(check, 0) + 1
    return {"tool": "artifact-link-lint", "dataset": DATASET, "format": "json-report", "version": "v7", "valid": not problems, "problem_count": len(problems), "check_counts": dict(sorted(check_counts.items())), "include_placeholders": bool(include_placeholders), "problems": problems, "files": [{"file": d["file"], "url_count": d["url_count"], "problem_count": len(d["problems"]), "problems": d["problems"]} for d in details["files"]]}

def load_files(paths):
    files, file_dirs = {}, {}
    for p in paths:
        cand = p
        if not os.path.isabs(cand) and not os.path.isfile(cand):
            alt = os.path.join(HERE, cand)
            if os.path.isfile(alt):
                cand = alt
        name = os.path.basename(cand)
        try:
            with open(cand, encoding="utf-8") as fh:
                files[name] = fh.read()
            file_dirs[name] = os.path.dirname(os.path.abspath(cand))
        except OSError:
            files[name] = ""
            file_dirs[name] = os.path.dirname(os.path.abspath(cand))
    return files, file_dirs

def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    json_mode = "--json" in argv
    report_mode = "--json-report" in argv or "--report-json" in argv
    inc = "--include-placeholders" in argv
    paths = [a for a in argv if not a.startswith("--")]
    if paths:
        files, file_dirs = load_files(paths)
    else:
        files, file_dirs = {}, {}
        for name in ("README.md", "ARTIFACTS.md"):
            p = os.path.join(HERE, name)
            if os.path.isfile(p):
                with open(p, encoding="utf-8") as fh:
                    files[name] = fh.read()
                file_dirs[name] = HERE
        if not files:
            files = dict(SAMPLE_FILES)
    if report_mode:
        print(json.dumps(build_json_report(files, include_placeholders=inc, file_dirs=file_dirs), indent=2, sort_keys=True))
    elif json_mode:
        print(json.dumps(findings(files, include_placeholders=inc, file_dirs=file_dirs)))
    else:
        print(json.dumps(summarize(files, include_placeholders=inc, file_dirs=file_dirs), indent=2, sort_keys=True))
        print(render_markdown(files, include_placeholders=inc, file_dirs=file_dirs), end="")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
