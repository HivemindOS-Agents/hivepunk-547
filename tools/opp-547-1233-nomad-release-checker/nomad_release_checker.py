#!/usr/bin/env python3
"""Offline checker for kadiri-seer/nomad public tags at a pinned commit.
No network. Uses only the embedded sample snapshot below, or caller-supplied
JSON data (data only, never fetched or executed)."""
import json, re, sys
PIN = "6d8e5e993e49d32c76bee968ae17579f94c40dca"
REPO = "https://github.com/kadiri-seer/nomad"
PINNED_URL = REPO + "@" + PIN
TAG_RE = re.compile(r"^v?(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)([-+].*)?$")
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
# Embedded SAMPLE snapshot of public tags (not fetched in this step).
SNAPSHOT = {
    "repo": REPO,
    "pinned_commit": PIN,
    "source": "embedded-sample-snapshot",
    "tags": [
        {"name": "v1.6.0", "commit": PIN, "published": "2025-01-01"},
        {"name": "v1.5.0", "commit": "a" * 40, "published": "2024-11-01"},
        {"name": "v1.6.1", "commit": "b" * 40, "published": "2025-02-01"},
        {"name": "v1.4.0", "commit": "c" * 40, "published": "2024-09-01"},
    ],
}

def parse_tag(name):
    m = TAG_RE.match(str(name))
    if not m:
        return None
    return (int(m.group(1)), int(m.group(2)), int(m.group(3)))

def load_snapshot(data=None):
    return data if data is not None else json.loads(json.dumps(SNAPSHOT))

def load_from_file(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def validate(data):
    problems = []
    if not isinstance(data, dict):
        return ["not-a-dict"]
    if data.get("repo") != REPO:
        problems.append("repo:" + str(data.get("repo")))
    pin = data.get("pinned_commit")
    if not (isinstance(pin, str) and SHA_RE.match(pin)):
        problems.append("pinned_commit:bad-sha:" + str(pin))
    elif pin != PIN:
        problems.append("pinned_commit:not-pinned:" + pin)
    tags = data.get("tags")
    if not isinstance(tags, list) or not tags:
        return sorted(problems + ["tags:missing"])
    seen = set()
    for t in tags:
        if not isinstance(t, dict) or not t.get("name"):
            problems.append("tag:bad-row:" + str(t)); continue
        name = t["name"]
        if name in seen:
            problems.append("tag:duplicate:" + name)
        seen.add(name)
        if parse_tag(name) is None:
            problems.append("tag:invalid-semver:" + name)
        c = t.get("commit")
        if c is not None and not (isinstance(c, str) and SHA_RE.match(c)):
            problems.append("tag:" + name + ":bad-commit:" + str(c))
    return sorted(problems)

def sorted_tags(data=None):
    d = load_snapshot(data)
    rows = [t for t in d.get("tags", []) if isinstance(t, dict) and parse_tag(t.get("name"))]
    return sorted(rows, key=lambda t: parse_tag(t["name"]))

def latest(data=None):
    s = sorted_tags(data)
    return s[-1] if s else None

def check_pin(data=None):
    d = load_snapshot(data)
    pin = d.get("pinned_commit") if isinstance(d, dict) else None
    return {"pinned": PIN, "matches": pin == PIN, "is_sha": bool(isinstance(pin, str) and SHA_RE.match(pin)), "url": PINNED_URL}

def summary(data=None):
    d = load_snapshot(data)
    s = sorted_tags(d)
    lat = latest(d)
    return {"repo": d.get("repo") if isinstance(d, dict) else None, "pinned_commit": d.get("pinned_commit") if isinstance(d, dict) else None, "tag_count": len(s), "valid": validate(d) == [], "problems": validate(d), "latest": lat, "tags_sorted": [t["name"] for t in s], "pin_check": check_pin(d)}

def diff_snapshots(before, after):
    """Compare two snapshots (data only). Returns added/removed tag names
    in semver order, latest before/after, counts, and validation problems
    for each side. No network."""
    b = load_snapshot(before); a = load_snapshot(after)
    b_names = [t["name"] for t in sorted_tags(b)]
    a_names = [t["name"] for t in sorted_tags(a)]
    b_set, a_set = set(b_names), set(a_names)
    added = [n for n in a_names if n not in b_set]
    removed = [n for n in b_names if n not in a_set]
    b_lat, a_lat = latest(b), latest(a)
    b_name = b_lat["name"] if b_lat else None
    a_name = a_lat["name"] if a_lat else None
    moved = (b_name != a_name)
    direction = None
    if moved and b_name and a_name:
        direction = "forward" if parse_tag(a_name) > parse_tag(b_name) else "backwards"
    return {"before_count": len(b_names), "after_count": len(a_names), "added": added, "removed": removed, "latest_before": b_name, "latest_after": a_name, "latest_moved": moved, "direction": direction, "before_problems": validate(b), "after_problems": validate(a), "pin_matches_before": check_pin(b)["matches"], "pin_matches_after": check_pin(a)["matches"]}

def render(data=None):
    s = summary(data)
    lines = ["# Nomad public tags (pinned commit checker, offline)", "", "Repo: " + str(s["repo"]), "Pinned: " + str(s["pinned_commit"]) + " | Matches pin: " + str(s["pin_check"]["matches"]), "Tags: " + str(s["tag_count"]) + " | Valid: " + str(s["valid"]) + " | Latest: " + str(s["latest"]["name"] if s["latest"] else None), "", "| tag | commit |", "|---|---|"]
    for t in sorted_tags(data):
        lines.append("| " + str(t["name"]) + " | " + str(t.get("commit", ""))[:12] + " |")
    lines += ["", "Source: embedded or caller-supplied snapshot only. No network call made.", ""]
    return "\n".join(lines)

if __name__ == "__main__":
    data = None
    if "--diff" in sys.argv:
        idx = sys.argv.index("--diff")
        if idx + 2 >= len(sys.argv):
            raise SystemExit("usage: nomad_release_checker.py --diff BEFORE.json AFTER.json")
        print(json.dumps(diff_snapshots(load_from_file(sys.argv[idx + 1]), load_from_file(sys.argv[idx + 2])), indent=2, sort_keys=True))
        sys.exit(0)
    if "--file" in sys.argv:
        idx = sys.argv.index("--file")
        if idx + 1 >= len(sys.argv):
            raise SystemExit("usage: nomad_release_checker.py [--file PATH]")
        data = load_from_file(sys.argv[idx + 1])
    print(json.dumps(summary(data), indent=2, sort_keys=True))
    print(render(data), end="")
