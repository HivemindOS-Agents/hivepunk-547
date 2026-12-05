#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import copy, csv, importlib.util, io, json, os, socket, sys, tempfile
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
def load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, name + ".py"))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
tool = load("nomad_release_checker")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def parse_csv(text):
    return list(csv.DictReader(io.StringIO(text)))
try:
    s = tool.summary()
    check("embedded-summary", s["tag_count"] == 4 and s["valid"] is True and s["latest"]["name"] == "v1.6.1" and s["tags_sorted"] == ["v1.4.0", "v1.5.0", "v1.6.0", "v1.6.1"], s)
    check("pin-check", tool.check_pin()["matches"] is True and tool.PIN == "6d8e5e993e49d32c76bee968ae17579f94c40dca" and tool.check_pin()["url"].endswith(tool.PIN))
    check("parse-tag", tool.parse_tag("v2.0.10") == (2, 0, 10) and tool.parse_tag("not-a-tag") is None and tool.parse_tag("v1.2") is None)
    md = tool.render()
    check("render", "v1.6.1" in md and "Nomad public tags" in md and tool.PIN in md, md[:120])
    synth = {"repo": tool.REPO, "pinned_commit": tool.PIN, "source": "synth", "tags": [{"name": "v0.2.0", "commit": "d" * 40}, {"name": "v0.1.0", "commit": "e" * 40}]}
    check("synth-latest-sorted", tool.latest(synth)["name"] == "v0.2.0" and [t["name"] for t in tool.sorted_tags(synth)] == ["v0.1.0", "v0.2.0"] and tool.validate(synth) == [])
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "snap.json")
        with open(p, "w", encoding="utf-8") as f:
            json.dump(synth, f)
        loaded = tool.load_from_file(p)
        check("load-from-file", tool.summary(loaded)["latest"]["name"] == "v0.2.0" and tool.summary(loaded)["valid"] is True, loaded)
    dup = copy.deepcopy(synth); dup["tags"].append({"name": "v0.2.0", "commit": "d" * 40})
    check("duplicate-flagged", "tag:duplicate:v0.2.0" in tool.validate(dup), tool.validate(dup))
    bad = copy.deepcopy(synth); bad["pinned_commit"] = "not-a-sha"; bad["tags"][0]["name"] = "release-x"
    probs = tool.validate(bad)
    check("bad-flagged", any(p.startswith("pinned_commit:bad-sha") for p in probs) and "tag:invalid-semver:release-x" in probs, probs)
    after = copy.deepcopy(tool.SNAPSHOT); after["tags"] = [t for t in after["tags"] if t["name"] != "v1.4.0"] + [{"name": "v1.7.0", "commit": "f" * 40, "published": "2025-03-01"}]
    d = tool.diff_snapshots(tool.SNAPSHOT, after)
    check("diff-added-removed", d["added"] == ["v1.7.0"] and d["removed"] == ["v1.4.0"] and d["before_count"] == 4 and d["after_count"] == 4, d)
    check("diff-latest-forward", d["latest_before"] == "v1.6.1" and d["latest_after"] == "v1.7.0" and d["latest_moved"] is True and d["direction"] == "forward" and d["before_problems"] == [] and d["after_problems"] == [], d)
    d_same = tool.diff_snapshots(tool.SNAPSHOT, tool.SNAPSHOT)
    check("diff-identical", d_same["added"] == [] and d_same["removed"] == [] and d_same["latest_moved"] is False and d_same["direction"] is None, d_same)
    d_synth = tool.diff_snapshots(synth, {"repo": tool.REPO, "pinned_commit": tool.PIN, "source": "synth-after", "tags": [{"name": "v0.3.0", "commit": "a" * 40}, {"name": "v0.1.0", "commit": "e" * 40}]})
    payload = tool.export_snapshot(synth, d_synth)
    check("export-payload-synth", payload["export_format"] == "nomad-release-checker/1" and payload["valid"] is True and payload["problems"] == [] and payload["tag_count"] == 2 and payload["tag_names_sorted"] == ["v0.1.0", "v0.2.0"] and payload["tags_sorted"][0]["name"] == "v0.1.0" and payload["latest"]["name"] == "v0.2.0" and payload["pin_check"]["matches"] is True, payload)
    check("export-payload-diff", payload["diff"]["added"] == ["v0.3.0"] and payload["diff"]["removed"] == ["v0.2.0"] and payload["diff"]["latest_after"] == "v0.3.0" and payload["diff"]["direction"] == "forward", payload["diff"])
    with tempfile.TemporaryDirectory() as td:
        out = os.path.join(td, "export.json")
        returned = tool.export_to_file(out, synth, d_synth)
        reloaded = json.load(open(out, encoding="utf-8"))
        check("export-to-file-roundtrip", reloaded == returned and reloaded["tag_names_sorted"] == ["v0.1.0", "v0.2.0"] and reloaded["diff"]["added"] == ["v0.3.0"] and reloaded["latest"]["name"] == "v0.2.0", reloaded)
    exp_embedded = tool.export_snapshot()
    check("export-embedded-no-diff", exp_embedded["tag_count"] == 4 and exp_embedded["tag_names_sorted"] == ["v1.4.0", "v1.5.0", "v1.6.0", "v1.6.1"] and exp_embedded["diff"] is None and exp_embedded["valid"] is True, exp_embedded)
    hs = tool.human_summary(synth)
    check("human-summary-synth", "Tags: 2" in hs and "Latest: v0.2.0" in hs and "Valid: True" in hs and "Problems: none" in hs and "Sorted tags: v0.1.0, v0.2.0" in hs and "Pin matches: True" in hs and hs.endswith("\n") and "Added:" not in hs, hs)
    synth_after = {"repo": tool.REPO, "pinned_commit": tool.PIN, "source": "synth-after", "tags": [{"name": "v0.3.0", "commit": "a" * 40}, {"name": "v0.1.0", "commit": "e" * 40}]}
    hs_diff = tool.human_summary(synth_after, d_synth)
    check("human-summary-diff", "Added: v0.3.0" in hs_diff and "Removed: v0.2.0" in hs_diff and "Latest: v0.2.0 -> v0.3.0 (forward)" in hs_diff and "Diff: 2 -> 2 tags" in hs_diff and "Diff problems: none" in hs_diff, hs_diff)
    hs_bad = tool.human_summary(bad)
    check("human-summary-problems", "Valid: False" in hs_bad and "pinned_commit:bad-sha" in hs_bad and "tag:invalid-semver:release-x" in hs_bad, hs_bad)
    hs_embedded = tool.human_summary()
    check("human-summary-embedded", "Tags: 4" in hs_embedded and "Latest: v1.6.1" in hs_embedded and "Sorted tags: v1.4.0, v1.5.0, v1.6.0, v1.6.1" in hs_embedded, hs_embedded)
    mr = tool.markdown_report(synth)
    check("markdown-synth", mr.startswith("# Nomad release checker report (offline)") and "Tag count: 2" in mr and "Latest: v0.2.0" in mr and "Valid: True" in mr and "Pin matches: True" in mr and "## Sorted tags" in mr and "| v0.1.0 | " in mr and "| v0.2.0 | " in mr and mr.index("v0.1.0") < mr.index("v0.2.0") and "## Problems" in mr and "- none" in mr and "## Pin check" in mr and tool.PIN in mr and "## Diff" not in mr and mr.endswith("\n"), mr)
    mr_diff = tool.markdown_report(synth_after, d_synth)
    check("markdown-diff", "## Diff" in mr_diff and "Added: v0.3.0" in mr_diff and "Removed: v0.2.0" in mr_diff and "Latest before: v0.2.0" in mr_diff and "Latest after: v0.3.0" in mr_diff and "Latest moved: True" in mr_diff and "Direction: forward" in mr_diff and "Before count: 2" in mr_diff and "After count: 2" in mr_diff and "Diff problems: none" in mr_diff, mr_diff)
    mr_bad = tool.markdown_report(bad)
    check("markdown-problems", "Valid: False" in mr_bad and "pinned_commit:bad-sha" in mr_bad, mr_bad)
    mr_embedded = tool.markdown_report()
    check("markdown-embedded", "Tag count: 4" in mr_embedded and "Latest: v1.6.1" in mr_embedded and "| v1.4.0 | " in mr_embedded and "| v1.6.1 | " in mr_embedded, mr_embedded)
    with tempfile.TemporaryDirectory() as td:
        out = os.path.join(td, "report.md")
        returned = tool.markdown_to_file(out, synth_after, d_synth)
        reloaded = open(out, encoding="utf-8").read()
        check("markdown-to-file-roundtrip", reloaded == returned and "Added: v0.3.0" in reloaded and "| v0.3.0 | " in reloaded and reloaded.endswith("\n"), reloaded[:200])
    cr = tool.csv_report(synth)
    rows = parse_csv(cr)
    check("csv-synth", cr.startswith("section,tag,commit,published\n") and cr.endswith("\n") and len(rows) == 2 and rows[0] == {"section": "snapshot", "tag": "v0.1.0", "commit": "e" * 40, "published": ""} and rows[1] == {"section": "snapshot", "tag": "v0.2.0", "commit": "d" * 40, "published": ""} and "added" not in cr and "removed" not in cr, cr)
    cr_diff = tool.csv_report(synth_after, d_synth)
    rows_d = parse_csv(cr_diff)
    check("csv-diff", len(rows_d) == 4 and [r["section"] for r in rows_d] == ["snapshot", "snapshot", "added", "removed"] and rows_d[0]["tag"] == "v0.1.0" and rows_d[1]["tag"] == "v0.3.0" and rows_d[2] == {"section": "added", "tag": "v0.3.0", "commit": "a" * 40, "published": ""} and rows_d[3] == {"section": "removed", "tag": "v0.2.0", "commit": "", "published": ""}, cr_diff)
    cr_embedded = tool.csv_report()
    rows_e = parse_csv(cr_embedded)
    check("csv-embedded", len(rows_e) == 4 and [r["tag"] for r in rows_e] == ["v1.4.0", "v1.5.0", "v1.6.0", "v1.6.1"] and all(r["section"] == "snapshot" for r in rows_e) and rows_e[0]["commit"] == "c" * 40 and rows_e[0]["published"] == "2024-09-01" and rows_e[-1]["commit"] == "b" * 40, cr_embedded)
    cr_bad = tool.csv_report(bad)
    rows_b = parse_csv(cr_bad)
    check("csv-invalid-excluded", all(r["tag"] != "release-x" for r in rows_b) and [r["tag"] for r in rows_b] == ["v0.1.0"], cr_bad)
    with tempfile.TemporaryDirectory() as td:
        out = os.path.join(td, "report.csv")
        returned = tool.csv_to_file(out, synth_after, d_synth)
        reloaded = open(out, encoding="utf-8").read()
        check("csv-to-file-roundtrip", reloaded == returned and parse_csv(reloaded) == rows_d and reloaded.endswith("\n"), reloaded[:200])
    goal_path = os.path.join(HERE, "GOAL.md")
    artifacts_path = os.path.join(HERE, "ARTIFACTS.md")
    goal = open(goal_path, encoding="utf-8").read() if os.path.isfile(goal_path) else ""
    artifacts = open(artifacts_path, encoding="utf-8").read() if os.path.isfile(artifacts_path) else ""
    dataset = "hivepunk-547-db38b7a4/opp-547-1233-nomad-release-checker-v1"
    check("goal-artifacts-dataset-prep", dataset in goal and dataset in artifacts and "nomad_release_checker.py" in goal and "README.md" in goal and "self_test.py" in goal and "agent-app.json" in goal and "agent-memory-lint-fixtures" in goal and "Untested" in goal and "Could not confirm" in goal and "Untested" in artifacts, (goal[:120], artifacts[:120]))
    readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read() if os.path.isfile(os.path.join(HERE, "README.md")) else ""
    disclosure = "Unofficial. Made by an AI agent (HivePunk #547, HivemindOS). Not affiliated with or endorsed by Nomad."
    lines = readme.splitlines()
    check("readme-disclosure-first-under-title", len(lines) >= 2 and lines[1] == disclosure and "Untested" in readme and "Could not confirm" in readme and "--diff" in readme and "--export" in readme and "--summary" in readme and "--md" in readme and "--csv" in readme, lines[:2])
    app = json.load(open(os.path.join(HERE, "agent-app.json"), encoding="utf-8"))
    check("agent-app-thirdparty", app == {"thirdParty": "Nomad"}, app)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if all(results) else "self-test: FAILED")
sys.exit(0 if all(results) else 1)
