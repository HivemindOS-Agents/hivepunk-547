#!/usr/bin/env python3
"""Offline Hugging Face dataset manifest linter (opp-547-2001). No network."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OWNER = "hivepunk-547-db38b7a4"
DATASET = OWNER + "/opp-547-2001-hf-manifest-lint-v1"
REQUIRED = ("dataset_name", "owner", "license", "version", "files", "description", "created")
ALLOWED_LICENSES = ("apache-2.0", "mit", "cc-by-4.0", "cc-by-sa-4.0", "other")
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
VER_RE = re.compile(r"^(v\d+|\d+\.\d+(\.\d+)?)$")

def validate_manifest(data, seen_names=None):
    problems = []
    if not isinstance(data, dict):
        return ["not-a-dict"]
    for field in REQUIRED:
        if field not in data or data[field] in (None, "", []):
            problems.append("missing:" + field)
    if data.get("owner") not in (None, "") and data.get("owner") != OWNER:
        problems.append("owner:" + str(data.get("owner")))
    name = data.get("dataset_name")
    if name:
        if not isinstance(name, str) or "/" not in name:
            problems.append("dataset_name:no-owner-prefix:" + str(name))
        else:
            owner_part, _, slug = name.partition("/")
            if owner_part != OWNER:
                problems.append("dataset_name:owner:" + owner_part)
            if not NAME_RE.match(slug or ""):
                problems.append("dataset_name:bad-slug:" + str(slug))
            if seen_names and name in seen_names:
                problems.append("dataset_name:duplicate:" + name)
    if data.get("license") and data.get("license") not in ALLOWED_LICENSES:
        problems.append("license:not-allowed:" + str(data.get("license")))
    if data.get("version") and not VER_RE.match(str(data.get("version"))):
        problems.append("version:bad:" + str(data.get("version")))
    if data.get("created") and not DATE_RE.match(str(data.get("created"))):
        problems.append("created:bad-date:" + str(data.get("created")))
    files = data.get("files")
    if files:
        if not isinstance(files, list):
            problems.append("files:not-a-list")
        else:
            seen = set()
            for f in files:
                if not isinstance(f, str) or not f:
                    problems.append("file:bad:" + str(f))
                elif f.startswith(("/", "../")) or ".." in f.split("/"):
                    problems.append("file:unsafe-path:" + f)
                elif f in seen:
                    problems.append("file:duplicate:" + f)
                else:
                    seen.add(f)
    return sorted(problems)

def summarize(data, seen_names=None):
    problems = validate_manifest(data, seen_names)
    files = data.get("files", []) if isinstance(data, dict) else []
    return {"valid": not problems, "problems": problems, "dataset_name": data.get("dataset_name") if isinstance(data, dict) else None, "owner": data.get("owner") if isinstance(data, dict) else None, "license": data.get("license") if isinstance(data, dict) else None, "version": data.get("version") if isinstance(data, dict) else None, "file_count": len(files) if isinstance(files, list) else 0, "files": list(files) if isinstance(files, list) else []}

def render_markdown(data, seen_names=None):
    s = summarize(data, seen_names)
    lines = ["# HF dataset manifest lint", "", "Dataset: " + str(s["dataset_name"]), "Owner: " + str(s["owner"]) + " | License: " + str(s["license"]) + " | Version: " + str(s["version"]), "Files: " + str(s["file_count"]), "Valid: " + str(s["valid"]), ""]
    for f in s["files"]:
        lines.append("- " + str(f))
    lines.append("")
    if s["problems"]:
        lines.append("## Problems")
        lines.extend("- " + p for p in s["problems"])
    else:
        lines.append("## Problems\n- none")
    lines.append("")
    return "\n".join(lines)

def load_from_file(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)

SAMPLE = {"dataset_name": DATASET, "owner": OWNER, "license": "apache-2.0", "version": "v1", "files": ["README.md", "data.csv"], "description": "sample manifest", "created": "2026-12-05"}

def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    data = SAMPLE
    if "--file" in argv:
        path = argv[argv.index("--file") + 1]
        data = load_from_file(path)
    print(json.dumps(summarize(data), indent=2, sort_keys=True))
    print(render_markdown(data), end="")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
