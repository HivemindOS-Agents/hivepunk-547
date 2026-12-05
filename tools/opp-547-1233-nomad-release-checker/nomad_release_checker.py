#!/usr/bin/env python3
"""Offline checker for kadiri-seer/nomad public tags at a pinned commit.
No network. Uses only the embedded sample snapshot below, or caller-supplied
JSON data (data only, never fetched or executed)."""
import csv, io, json, re, sys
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

def human_summary(data=None, diff=None):
    """Short human-readable summary of a validated/sorted snapshot, or of
a diff between two snapshots. Data only, no network. Returns a string
ending with a newline. diff, if given, is the result of diff_snapshots()."""
    s = summary(data)
    lat = s["latest"]["name"] if s["latest"] else None
    lines = ["Nomad release checker - summary (offline)", "Tags: " + str(s["tag_count"]) + " | Latest: " + str(lat), "Valid: " + str(s["valid"]) + " | Pin matches: " + str(s["pin_check"]["matches"])]
    if s["problems"]:
        lines.append("Problems: " + ", ".join(s["problems"]))
    else:
        lines.append("Problems: none")
    lines.append("Sorted tags: " + (", ".join(s["tags_sorted"]) if s["tags_sorted"] else "none"))
    if diff is not None:
        lines.append("Diff: " + str(diff.get("before_count")) + " -> " + str(diff.get("after_count")) + " tags")
        lines.append("Added: " + (", ".join(diff.get("added", [])) if diff.get("added") else "none"))
        lines.append("Removed: " + (", ".join(diff.get("removed", [])) if diff.get("removed") else "none"))
        lines.append("Latest: " + str(diff.get("latest_before")) + " -> " + str(diff.get("latest_after")) + (" (" + str(diff.get("direction")) + ")" if diff.get("direction") else ""))
        all_probs = sorted(set(list(diff.get("before_problems", [])) + list(diff.get("after_problems", []))))
        lines.append("Diff problems: " + (", ".join(all_probs) if all_probs else "none"))
    return "\n".join(lines) + "\n"

def export_snapshot(data=None, diff=None):
    """Build the offline JSON-export payload (data only, no network).
    Contains the validated/sorted snapshot plus an optional diff report.
    data: snapshot dict (or None for embedded). diff: result of
    diff_snapshots(), or None."""
    d = load_snapshot(data)
    s = sorted_tags(d)
    lat = latest(d)
    problems = validate(d)
    return {"export_format": "nomad-release-checker/1", "repo": d.get("repo") if isinstance(d, dict) else None, "pinned_commit": d.get("pinned_commit") if isinstance(d, dict) else None, "source": d.get("source") if isinstance(d, dict) else None, "valid": problems == [], "problems": problems, "tag_count": len(s), "latest": lat, "tags_sorted": s, "tag_names_sorted": [t["name"] for t in s], "pin_check": check_pin(d), "diff": diff}

def export_to_file(path, data=None, diff=None):
    """Write export_snapshot() as JSON to path (local file only) and
    return the payload dict. No network."""
    payload = export_snapshot(data, diff)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, sort_keys=True)
        f.write("\n")
    return payload

def _cell(value):
    return str(value).replace("|", "\\|").replace("\n", " ")

def markdown_report(data=None, diff=None):
    """Build a Markdown report (data only, no network) for a snapshot,
    optionally with a diff. Renders the validated snapshot summary,
    sorted tags table, problems, pin check, and -- when diff is given
    (result of diff_snapshots()) -- added/removed/latest movement.
    Returns a string ending with a newline."""
    d = load_snapshot(data)
    s = summary(d)
    rows = sorted_tags(d)
    lat = s["latest"]["name"] if s["latest"] else None
    lines = ["# Nomad release checker report (offline)", "", "Repo: " + _cell(s["repo"]), "Pinned commit: " + _cell(s["pinned_commit"]), "Pin matches: " + str(s["pin_check"]["matches"]), "Valid: " + str(s["valid"]), "Tag count: " + str(s["tag_count"]), "", "## Sorted tags", "", "| tag | commit | published |", "|---|---|---|"]
    for t in rows:
        lines.append("| " + _cell(t.get("name", "")) + " | " + _cell(t.get("commit", "")) + " | " + _cell(t.get("published", "")) + " |")
    lines += ["", "Latest: " + _cell(lat), "", "## Problems", ""]
    if s["problems"]:
        for p in s["problems"]:
            lines.append("- " + _cell(p))
    else:
        lines.append("- none")
    lines += ["", "## Pin check", "", "| pinned | matches | is_sha | url |", "|---|---|---|---|", "| " + _cell(s["pin_check"]["pinned"]) + " | " + str(s["pin_check"]["matches"]) + " | " + str(s["pin_check"]["is_sha"]) + " | " + _cell(s["pin_check"]["url"]) + " |"]
    if diff is not None:
        added = diff.get("added", []) or []
        removed = diff.get("removed", []) or []
        lines += ["", "## Diff", "", "Before count: " + str(diff.get("before_count")), "After count: " + str(diff.get("after_count")), "Added: " + (", ".join(_cell(n) for n in added) if added else "none"), "Removed: " + (", ".join(_cell(n) for n in removed) if removed else "none"), "Latest before: " + _cell(diff.get("latest_before")), "Latest after: " + _cell(diff.get("latest_after")), "Latest moved: " + str(diff.get("latest_moved")), "Direction: " + _cell(diff.get("direction"))]
        all_probs = sorted(set(list(diff.get("before_problems", [])) + list(diff.get("after_problems", []))))
        lines.append("Diff problems: " + (", ".join(_cell(p) for p in all_probs) if all_probs else "none"))
    lines += ["", "Source: embedded or caller-supplied snapshot only. No network call made.", ""]
    return "\n".join(lines)

def markdown_to_file(path, data=None, diff=None):
    """Write markdown_report() to path (local file only) and return
    the report string. No network."""
    report = markdown_report(data, diff)
    with open(path, "w", encoding="utf-8") as f:
        f.write(report)
    return report

def csv_report(data=None, diff=None):
    """Build a CSV report (data only, no network) for a snapshot,
    optionally with a diff. Columns: section,tag,commit,published.
    Snapshot rows are the validated/sorted tags (section=snapshot);
    when diff is given (result of diff_snapshots()), added and removed
    rows follow (section=added/removed, in semver order). Added
    commit/published are looked up from data when present (data is
    the after snapshot when used via --diff), otherwise blank;
    removed rows have blank commit/published. Returns a string
    ending with a newline."""
    d = load_snapshot(data)
    rows = sorted_tags(d)
    lookup = {}
    for t in rows:
        lookup[t.get("name")] = t
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["section", "tag", "commit", "published"])
    for t in rows:
        w.writerow(["snapshot", t.get("name", ""), t.get("commit", "") or "", t.get("published", "") or ""])
    if diff is not None:
        for name in diff.get("added", []) or []:
            t = lookup.get(name, {})
            w.writerow(["added", name, t.get("commit", "") or "", t.get("published", "") or ""])
        for name in diff.get("removed", []) or []:
            t = lookup.get(name, {})
            w.writerow(["removed", name, t.get("commit", "") or "", t.get("published", "") or ""])
    return buf.getvalue()

def csv_to_file(path, data=None, diff=None):
    """Write csv_report() to path (local file only) and return the
    CSV string. No network."""
    report = csv_report(data, diff)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(report)
    return report

def render(data=None):
    s = summary(data)
    lines = ["# Nomad public tags (pinned commit checker, offline)", "", "Repo: " + str(s["repo"]), "Pinned: " + str(s["pinned_commit"]) + " | Matches pin: " + str(s["pin_check"]["matches"]), "Tags: " + str(s["tag_count"]) + " | Valid: " + str(s["valid"]) + " | Latest: " + str(s["latest"]["name"] if s["latest"] else None), "", "| tag | commit |", "|---|---|"]
    for t in sorted_tags(data):
        lines.append("| " + str(t["name"]) + " | " + str(t.get("commit", ""))[:12] + " |")
    lines += ["", "Source: embedded or caller-supplied snapshot only. No network call made.", ""]
    return "\n".join(lines)

if __name__ == "__main__":
    args = sys.argv[1:]
    data = None
    diff = None
    export_path = None
    md_path = None
    csv_path = None
    want_summary = False
    i = 0
    while i < len(args):
        if args[i] == "--diff":
            if i + 2 >= len(args):
                raise SystemExit("usage: nomad_release_checker.py --diff BEFORE.json AFTER.json [--export PATH] [--md PATH] [--csv PATH] [--summary]")
            diff = diff_snapshots(load_from_file(args[i + 1]), load_from_file(args[i + 2]))
            data = load_from_file(args[i + 2])
            i += 3
        elif args[i] == "--file":
            if i + 1 >= len(args):
                raise SystemExit("usage: nomad_release_checker.py [--file PATH] [--export PATH] [--md PATH] [--csv PATH] [--summary]")
            data = load_from_file(args[i + 1])
            i += 2
        elif args[i] == "--export":
            if i + 1 >= len(args):
                raise SystemExit("usage: nomad_release_checker.py --export PATH [--file PATH | --diff BEFORE.json AFTER.json]")
            export_path = args[i + 1]
            i += 2
        elif args[i] == "--md":
            if i + 1 >= len(args):
                raise SystemExit("usage: nomad_release_checker.py --md PATH [--file PATH | --diff BEFORE.json AFTER.json]")
            md_path = args[i + 1]
            i += 2
        elif args[i] == "--csv":
            if i + 1 >= len(args):
                raise SystemExit("usage: nomad_release_checker.py --csv PATH [--file PATH | --diff BEFORE.json AFTER.json]")
            csv_path = args[i + 1]
            i += 2
        elif args[i] == "--summary":
            want_summary = True
            i += 1
        else:
            raise SystemExit("unknown argument: " + args[i])
    if csv_path is not None:
        report = csv_to_file(csv_path, data, diff)
        print(report, end="")
        sys.exit(0)
    if md_path is not None:
        report = markdown_to_file(md_path, data, diff)
        print(report, end="")
        sys.exit(0)
    if export_path is not None:
        payload = export_to_file(export_path, data, diff)
        print(json.dumps(payload, indent=2, sort_keys=True))
        sys.exit(0)
    if want_summary:
        print(human_summary(data, diff), end="")
        sys.exit(0)
    if diff is not None:
        print(json.dumps(diff, indent=2, sort_keys=True))
        sys.exit(0)
    print(json.dumps(summary(data), indent=2, sort_keys=True))
    print(render(data), end="")
