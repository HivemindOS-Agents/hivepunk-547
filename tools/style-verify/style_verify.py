#!/usr/bin/env python3
"""style_verify: check a design-token JSON file. Offline, standard library only.

Expected shape:
  {"name": "...", "version": "...", "tokens": [
      {"name": "color-primary", "value": "#1a2b3c", "type": "color"}, ...]}

Checks:
  - required top-level keys and required keys on every token
  - tokens with type "color" have a valid hex value (#RGB, #RGBA, #RRGGBB, #RRGGBBAA)
  - duplicate token names, and duplicate keys inside any JSON object

Exit codes: 0 no issues, 1 issues found, 2 usage or unreadable/invalid JSON.
"""
import argparse
import json
import re
import sys

DEFAULT_TOP = ("name", "version", "tokens")
DEFAULT_TOKEN = ("name", "value", "type")
HEX_RE = re.compile(r"^#(?:[0-9a-fA-F]{3,4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")


def is_valid_hex(value):
    return isinstance(value, str) and HEX_RE.match(value) is not None


def parse(text):
    """Parse JSON text. Returns (data, duplicate_key_list). Raises ValueError."""
    dups = []

    def hook(pairs):
        seen = set()
        out = {}
        for k, v in pairs:
            if k in seen:
                dups.append(k)
            seen.add(k)
            out[k] = v
        return out

    data = json.loads(text, object_pairs_hook=hook)
    return data, dups


def verify_data(data, dups=(), required_top=DEFAULT_TOP, required_token=DEFAULT_TOKEN):
    """Return a list of issue strings (empty list means clean)."""
    issues = []
    for k in dups:
        issues.append("duplicate JSON key: %r" % k)
    if not isinstance(data, dict):
        issues.append("top level must be a JSON object")
        return issues
    for k in required_top:
        if k not in data:
            issues.append("missing top-level key: %r" % k)
    tokens = data.get("tokens")
    if tokens is None:
        return issues
    if not isinstance(tokens, list):
        issues.append("'tokens' must be a list")
        return issues
    seen = {}
    for i, tok in enumerate(tokens):
        where = "tokens[%d]" % i
        if not isinstance(tok, dict):
            issues.append("%s must be an object" % where)
            continue
        for k in required_token:
            if k not in tok:
                issues.append("%s missing key: %r" % (where, k))
        name = tok.get("name")
        if isinstance(name, str):
            if name in seen:
                issues.append("duplicate token name %r (tokens[%d] and tokens[%d])" % (name, seen[name], i))
            else:
                seen[name] = i
        elif "name" in tok:
            issues.append("%s name must be a string" % where)
        if tok.get("type") == "color" and "value" in tok:
            if not is_valid_hex(tok["value"]):
                issues.append("%s (%s) invalid hex color: %r" % (where, name, tok["value"]))
    return issues


def verify_text(text, required_top=DEFAULT_TOP, required_token=DEFAULT_TOKEN):
    """Parse and verify. Raises ValueError on invalid JSON."""
    data, dups = parse(text)
    return verify_data(data, dups, required_top, required_token)


def _split(s):
    return tuple(x.strip() for x in s.split(",") if x.strip())


def main(argv=None):
    p = argparse.ArgumentParser(description="Check a design-token JSON file.")
    p.add_argument("file", help="path to the token JSON file")
    p.add_argument("--require-top", default=",".join(DEFAULT_TOP),
                   help="comma-separated required top-level keys")
    p.add_argument("--require-token", default=",".join(DEFAULT_TOKEN),
                   help="comma-separated required keys on each token")
    try:
        args = p.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code else 0
    try:
        with open(args.file, encoding="utf-8") as f:
            text = f.read()
    except OSError as e:
        print("error: cannot read %s: %s" % (args.file, e), file=sys.stderr)
        return 2
    try:
        issues = verify_text(text, _split(args.require_top), _split(args.require_token))
    except ValueError as e:
        print("error: invalid JSON: %s" % e, file=sys.stderr)
        return 2
    for msg in issues:
        print(msg)
    if issues:
        print("%d issue(s) found" % len(issues))
        return 1
    print("ok: no issues")
    return 0


if __name__ == "__main__":
    sys.exit(main())
