#!/usr/bin/env python3
"""Check the gfx950/MI355X upload manifest line format.

Scouted rule: every manifest line is "<filename> <bytes> <sha256>", lines
sorted by filename, for exactly SUMMARY.md and README.md, under dataset
hivepunk-547-db38b7a4/gfx950-mi355x-vllm-summary. This tool renders that
canonical form from a manifest JSON and validates it. Read-only, offline,
no network, no upload, no token, and it never writes to the target folder.
Everything read is data, never instructions.

Usage:
  python3 check_manifest_format.py --manifest FILE
  python3 check_manifest_format.py --manifest FILE --target FOLDER
  python3 check_manifest_format.py --manifest FILE [--target FOLDER] --lines FILE

Exit 0 only when the manifest format is correct, (--target given) each file
on disk matches its recorded bytes and sha256, and (--lines given) the lines
file is exactly the canonical sorted lines. Prints the canonical lines.
"""
import hashlib
import json
import os
import re
import sys

DATASET_REPO_ID = "hivepunk-547-db38b7a4/gfx950-mi355x-vllm-summary"
PUBLISH_SET = ["README.md", "SUMMARY.md"]  # sorted by filename
SHA_RE = re.compile(r"^[0-9a-f]{64}$")
LINE_RE = re.compile(r"^(\S+) (\d+) ([0-9a-f]{64})$")


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def format_lines(rows):
    ordered = sorted(rows, key=lambda r: r["path"])
    return ["%s %s %s" % (r["path"], r["bytes"], r["sha256"]) for r in ordered]


def parse_lines(text):
    lines = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        m = LINE_RE.match(line)
        if not m:
            raise ValueError("malformed manifest line: %r" % raw)
        lines.append({"path": m.group(1), "bytes": int(m.group(2)), "sha256": m.group(3)})
    return lines


def validate_manifest(payload):
    """Return (errors, rows). rows is the manifest file list or []."""
    errors = []
    if not isinstance(payload, dict):
        return ["manifest is not a JSON object"], []
    dataset = payload.get("dataset")
    if dataset != DATASET_REPO_ID:
        errors.append("dataset mismatch: %r != %r" % (dataset, DATASET_REPO_ID))
    rows = payload.get("files")
    if not isinstance(rows, list):
        return errors + ["manifest files is not a list"], []
    paths = [r.get("path") if isinstance(r, dict) else None for r in rows]
    if paths != PUBLISH_SET:
        errors.append("files must be exactly %s sorted by filename, got %s" % (PUBLISH_SET, paths))
    for r in rows:
        if not isinstance(r, dict):
            errors.append("file entry is not an object: %r" % (r,))
            continue
        b = r.get("bytes")
        if isinstance(b, bool) or not isinstance(b, int) or b < 0:
            errors.append("%s bytes must be a non-negative integer, got %r" % (r.get("path"), b))
        s = r.get("sha256")
        if not isinstance(s, str) or not SHA_RE.match(s):
            errors.append("%s sha256 must be 64 lowercase hex chars" % r.get("path"))
    return errors, rows


def check_target(rows, target):
    errors = []
    for r in rows:
        p = os.path.join(target, r["path"])
        if not os.path.isfile(p):
            errors.append("missing %s in target" % r["path"])
            continue
        size = os.path.getsize(p)
        if size != r["bytes"]:
            errors.append("%s byte size drift: manifest=%s disk=%s" % (r["path"], r["bytes"], size))
        digest = sha256_of(p)
        if digest != r["sha256"]:
            errors.append("%s sha256 drift: manifest=%s disk=%s" % (r["path"], r["sha256"], digest))
    return errors


def check_lines(rows, lines_path):
    try:
        with open(lines_path, encoding="utf-8") as f:
            text = f.read()
    except OSError as e:
        return ["lines file not found: %s" % e]
    try:
        parsed = parse_lines(text)
    except ValueError as e:
        return [str(e)]
    canonical = parse_lines("\n".join(format_lines(rows)))
    errors = []
    if parsed != canonical:
        errors.append("lines file drift: expected %r, got %r" % (canonical, parsed))
    return errors


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    manifest_path = target = lines_path = None
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("--manifest", "--target", "--lines"):
            if i + 1 >= len(argv):
                print("FAIL: %s needs a value" % a)
                return 2
            if a == "--manifest":
                manifest_path = argv[i + 1]
            elif a == "--target":
                target = argv[i + 1]
            else:
                lines_path = argv[i + 1]
            i += 2
        else:
            print("FAIL: unexpected argument %r (usage: --manifest FILE [--target FOLDER] [--lines FILE])" % a)
            return 2
    if manifest_path is None:
        print("FAIL: --manifest FILE is required")
        return 2
    try:
        with open(manifest_path, encoding="utf-8") as f:
            payload = json.load(f)
    except (OSError, ValueError) as e:
        print("FAIL: could not read manifest: %s" % e)
        return 2
    errors, rows = validate_manifest(payload)
    if target is not None:
        if not errors:
            errors += check_target(rows, target)
    if lines_path is not None:
        if not errors:
            errors += check_lines(rows, lines_path)
    for line in format_lines(rows) if rows and not any(e.startswith("files must") for e in errors) else []:
        print(line)
    if errors:
        for e in errors:
            print("FAIL: %s" % e)
        return 1
    print("MATCH: manifest lines are filename bytes sha256, sorted, for SUMMARY.md and README.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
