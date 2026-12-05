#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import importlib.util, json, os, socket, subprocess, sys, tempfile
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
def load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, name + ".py"))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
tool = load("hf_manifest_lint")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def read(name):
    p = os.path.join(HERE, name)
    return open(p, encoding="utf-8").read() if os.path.isfile(p) else ""
GOOD = {"dataset_name": tool.DATASET, "owner": tool.OWNER, "license": "apache-2.0", "version": "v1", "files": ["README.md", "data.csv"], "description": "d", "created": "2026-12-05"}
try:
    check("sample-valid", tool.validate_manifest(tool.SAMPLE) == [] and tool.summarize(tool.SAMPLE)["valid"] is True and tool.summarize(tool.SAMPLE)["file_count"] == 2, tool.summarize(tool.SAMPLE))
    check("good-valid", tool.validate_manifest(GOOD) == [])
    bad = {"dataset_name": "other/bad", "owner": "someone-else", "license": "gpl-x", "version": "latest", "files": ["a.csv", "a.csv", "../evil", "/abs"], "description": "", "created": "05-12-2026"}
    probs = tool.validate_manifest(bad)
    check("bad-flagged", "owner:someone-else" in probs and "license:not-allowed:gpl-x" in probs and "version:bad:latest" in probs and "file:duplicate:a.csv" in probs and "file:unsafe-path:../evil" in probs and "file:unsafe-path:/abs" in probs and "created:bad-date:05-12-2026" in probs and "missing:description" in probs and "dataset_name:owner:other" in probs, probs)
    check("duplicate-name", "dataset_name:duplicate:" + tool.DATASET in tool.validate_manifest(GOOD, seen_names={tool.DATASET}), tool.validate_manifest(GOOD, seen_names={tool.DATASET}))
    check("missing-fields", "missing:license" in tool.validate_manifest({"dataset_name": tool.DATASET}) and "not-a-dict" in tool.validate_manifest([1]), tool.validate_manifest({"dataset_name": tool.DATASET}))
    md = tool.render_markdown(GOOD)
    check("render-markdown", md.startswith("# HF dataset manifest lint") and tool.DATASET in md and "- README.md" in md and "Valid: True" in md and "- none" in md, md[:120])
    md_bad = tool.render_markdown(bad)
    check("render-problems", "Valid: False" in md_bad and "## Problems" in md_bad and "file:duplicate:a.csv" in md_bad, md_bad[:120])
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "m.json")
        with open(p, "w", encoding="utf-8") as fh:
            json.dump(GOOD, fh)
        check("load-from-file", tool.load_from_file(p) == GOOD)
        out = subprocess.run([sys.executable, os.path.join(HERE, "hf_manifest_lint.py"), "--file", p], capture_output=True, text=True, timeout=30)
        check("cli-file", out.returncode == 0 and tool.DATASET in out.stdout and '"valid": true' in out.stdout, (out.returncode, out.stdout[:120], out.stderr[:120]))
    out2 = subprocess.run([sys.executable, os.path.join(HERE, "hf_manifest_lint.py")], capture_output=True, text=True, timeout=30)
    check("cli-sample", out2.returncode == 0 and tool.DATASET in out2.stdout, (out2.returncode, out2.stdout[:120]))
    readme = read("README.md")
    check("readme-usage-untested", "python3 hf_manifest_lint.py" in readme and "python3 self_test.py" in readme and "Untested" in readme and "Could not confirm" in readme and "agent-memory-lint-fixtures" in readme, readme[:100])
    goal = read("GOAL.md")
    check("goal-artifacts-dataset", tool.DATASET in goal and "hf_manifest_lint.py" in goal and "README.md" in goal and "self_test.py" in goal and "GOAL.md" in goal and "ARTIFACTS.md" in goal and "agent-memory-lint-fixtures" in goal and "Untested" in goal and "Could not confirm" in goal and goal.startswith("# GOAL") and "# ARTIFACTS" in goal, goal[:120])
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if all(results) else "self-test: FAILED")
sys.exit(0 if all(results) else 1)
