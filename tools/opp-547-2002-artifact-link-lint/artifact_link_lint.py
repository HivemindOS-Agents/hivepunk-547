#!/usr/bin/env python3
"""Offline Markdown artifact link linter (opp-547-2002). No network.

Checks include missing-local-file for relative Markdown links,
and opt-in placeholder-url for placeholder hosts in Markdown links
via find_placeholder_urls() / --include-placeholders (v6, Untested).
"""
import json, os, re, sys
from urllib.parse import unquote, urlparse
HERE = os.path.dirname(os.path.abspath(__file__))
OWNER = "hivepunk-547-db38b7a4"
DATASET = OWNER + "/opp-547-2002-artifact-link-lint-v1"
URL_RE = re.compile(r"https?://[^\s)>\"']+")
EMPTY_LINK_RE = re.compile(r"\[\]\(([^)\s]+)\)")
REL_LINK_RE = re.compile(r"\[[^\]]*\]\(\s*(?:<([^>]+)>|([^)\s]+))\s*(?:\"[^\"]*\"|\'[^\']*\')?\s*\)")
MD_LINK_RE = re.compile(r"\[[^\]]*\]\(\s*(?:<([^>]+)>|([^)\s]+))\s*(?:\"[^\"]*\"|\'[^\']*\')?\s*\)")
REQUIRED_LABELS = ("Untested", "Could not confirm")
PLACEHOLDER_HOSTS = ("example.com", "localhost", "127.0.0.1")
TRAILING_PUNCT = ".,;:!?]"
PLACEHOLDER_URL = "URL"
TICK = chr(96) * 3
FENCED_CODE_RE = re.compile(r"(?ms)^(?:" + TICK + r"|~~~).*?(?:^" + TICK + r"|^~~~|\Z)")
INLINE_CODE_RE = re.compile(r"`[^`\n]*`")

def strip_code_examples(text):
    """Remove fenced and inline code examples from Markdown text."""
    text = text or ""
    text = FENCED_CODE_RE.sub("", text)
    return INLINE_CODE_RE.sub("", text)

def extract_urls(text):
    return URL_RE.findall(text or "")

def _host(url):
    try:
        p = urlparse(url or "")
    except Exception:
        return ""
    return (p.netloc.split("@")[-1].split(":")[0] or "").lower()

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

def placeholder_host(url):
    host = _host(url)
    return host in PLACEHOLDER_HOSTS or host.endswith(".example.com")

def is_placeholder_host(url):
    return placeholder_host(url)

def find_placeholder_urls(text):
    """Return Markdown-link targets whose host is a placeholder host.

Detects example.com (and subdomains), localhost and 127.0.0.1 in
Markdown links only; bare prose mentions are not returned, and
fenced/inline code examples are stripped first. Opt-in: only used
when --include-placeholders is passed; default output is unchanged.
"""
    cleaned = strip_code_examples(text or "")
    out = []
    for m in MD_LINK_RE.finditer(cleaned):
        target = (m.group(1) or m.group(2) or "").strip()
        if target and placeholder_host(target):
            out.append(target)
    return out

def is_insecure_scheme(url):
    return (url or "").lower().startswith("http://")

def has_trailing_punct(url):
    return bool(url) and url[-1] in TRAILING_PUNCT

def find_unbalanced_paren_links(text):
    found = []
    for line in (text or "").splitlines():
        idx = 0
        while True:
            i = line.find("](", idx)
            if i < 0:
                break
            j = i + 2
            k = j
            while k < len(line) and not line[k].isspace():
                k += 1
            token = line[j:k]
            depth = 1
            bad = False
            for ch in token:
                if ch == "(":
                    depth += 1
                elif ch == ")":
                    depth -= 1
                    if depth < 0:
                        bad = True
            if bad or depth != 0:
                found.append(line[i:k])
            idx = max(k, i + 2)
    return found

def find_empty_link_text(text):
    cleaned = strip_code_examples(text or "")
    return [u for u in EMPTY_LINK_RE.findall(cleaned) if u != PLACEHOLDER_URL]

def is_empty_link_text(text):
    return bool(find_empty_link_text(text))

def is_relative_link_target(target):
    t = (target or "").strip().strip("<>")
    if not t or t == PLACEHOLDER_URL:
        return False
    if t.startswith(("#", "/", "//")):
        return False
    low = t.lower()
    if low.startswith(("http://", "https://", "mailto:", "tel:", "data:", "ftp://")):
        return False
    try:
        p = urlparse(t)
    except Exception:
        return False
    if p.scheme:
        return False
    path = p.path or ""
    return bool(path) and not path.startswith("/")

def find_relative_links(text):
    cleaned = strip_code_examples(text or "")
    out = []
    for m in REL_LINK_RE.finditer(cleaned):
        target = (m.group(1) or m.group(2) or "").strip()
        if is_relative_link_target(target):
            out.append(target)
    return out

def _local_path(target):
    t = (target or "").strip().strip("<>")
    t = t.split("#", 1)[0].split("?", 1)[0]
    return unquote(t).strip()

def missing_local_files(name, text, base_dir=None, known_files=None):
    out = []
    for target in find_relative_links(text):
        rel = _local_path(target)
        if not rel:
            continue
        if base_dir:
            exists = os.path.isfile(os.path.join(base_dir, rel))
        elif known_files is not None:
            norm = os.path.normpath(rel)
            exists = norm in known_files or rel in known_files
        else:
            continue
        if not exists:
            out.append("missing-local-file:" + name + ":" + target)
    return out

def resolve_input(path):
    if os.path.isabs(path):
        return path
    for cand in (os.path.join(HERE, path), os.path.join(HERE, os.path.basename(path))):
        if os.path.isfile(cand):
            return cand
    if os.path.isfile(path):
        return path
    return path

def scan_file(name, text, base_dir=None, known_files=None, include_placeholders=False):
    text = text or ""
    urls = extract_urls(text)
    problems = []
    for u in urls:
        if not is_valid_url(u):
            problems.append("invalid-url:" + name + ":" + u)
        if placeholder_host(u):
            problems.append("placeholder-host:" + name + ":" + u)
        if is_insecure_scheme(u):
            problems.append("insecure-scheme:" + name + ":" + u)
        if has_trailing_punct(u):
            problems.append("trailing-punct:" + name + ":" + u)
    seen = set()
    for u in urls:
        if u in seen:
            problems.append("duplicate-url:" + name + ":" + u)
        seen.add(u)
    for snippet in find_unbalanced_paren_links(text):
        problems.append("unbalanced-paren:" + name + ":" + snippet)
    for u in find_empty_link_text(text):
        problems.append("empty-link-text:" + name + ":" + u)
    problems.extend(missing_local_files(name, text, base_dir=base_dir, known_files=known_files))
    if include_placeholders:
        for u in find_placeholder_urls(text):
            problems.append("placeholder-url:" + name + ":" + u)
    for label in REQUIRED_LABELS:
        if label not in text:
            problems.append("missing-label:" + name + ":" + label)
    return {"name": name, "urls": urls, "unique_urls": sorted(set(urls)), "url_count": len(urls), "unique_count": len(set(urls)), "problems": sorted(set(problems)), "valid": not problems}

def scan_files(files, base_dir=None, file_dirs=None, existing_files=None, include_placeholders=False):
    files = files or {}
    results = {}
    problems = []
    all_urls = {}
    known = set(existing_files) if existing_files is not None else set(files)
    for name in sorted(files):
        per_dir = (file_dirs or {}).get(name, base_dir)
        per_known = None if per_dir else known
        r = scan_file(name, files[name], base_dir=per_dir, known_files=per_known, include_placeholders=include_placeholders)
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

def findings(files, **kw):
    return scan_files(files, **kw)[0]

def summarize(files, **kw):
    problems, results = scan_files(files, **kw)
    total = sum(r["url_count"] for r in results.values())
    unique = len({u for r in results.values() for u in r["unique_urls"]})
    return {"valid": not problems, "problems": problems, "file_count": len(results), "url_count": total, "unique_url_count": unique, "files": sorted(results)}

def render_markdown(files, **kw):
    s = summarize(files, **kw)
    _, results = scan_files(files, **kw)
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

SAMPLE_FILES = {"README.md": "# Sample\nSee https://docs.python.org/3/library/os.html and https://huggingface.co/datasets/" + DATASET + "\n## Untested\nCould not confirm: live run.\n", "ARTIFACTS.md": "# ARTIFACTS\nDataset: " + DATASET + "\nhttps://docs.python.org/3/library/os.html https://huggingface.co/datasets/" + DATASET + "\n## Untested\nCould not confirm: live run.\n"}

def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    as_json = "--json" in argv
    include_placeholders = "--include-placeholders" in argv
    argv = [a for a in argv if a not in ("--json", "--include-placeholders")]
    file_dirs = {}
    if argv:
        files = {}
        for path in argv:
            resolved = resolve_input(path)
            try:
                with open(resolved, encoding="utf-8") as fh:
                    files[os.path.basename(resolved)] = fh.read()
                file_dirs[os.path.basename(resolved)] = os.path.dirname(os.path.abspath(resolved))
            except OSError as exc:
                print("error: cannot read " + path + ": " + str(exc), file=sys.stderr)
                return 2
    else:
        files = scan_directory()
        file_dirs = {n: HERE for n in files}
        if not files:
            files = SAMPLE_FILES
            file_dirs = {}
    kw = {"file_dirs": file_dirs, "include_placeholders": include_placeholders}
    if as_json:
        print(json.dumps(findings(files, **kw), indent=2))
        return 0
    print(json.dumps(summarize(files, **kw), indent=2, sort_keys=True))
    print(render_markdown(files, **kw), end="")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
