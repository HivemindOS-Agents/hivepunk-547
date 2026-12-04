#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import copy, importlib.util, os, socket, sys
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
def load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, name + ".py"))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
tool = load("gfx950_summary")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
try:
    data = tool.load_summary()
    s = tool.summarize(data)
    check("summarize-valid", s["valid"] is True and s["step_count"] == 3 and s["label_counts"] == {"FACT":1,"DERIVED":1,"UNKNOWN":1}, s)
    md = tool.render_markdown(data)
    check("render-matches-summary", md.startswith("# gfx950") and "Steps: 3" in md and "MI355X" in md and "gfx950" in md, md[:120])
    bad = copy.deepcopy(data); bad["steps"][0]["label"] = "GUESS"
    check("synth-bad-label-flagged", tool.validate(bad) != [] and tool.summarize(bad)["valid"] is False, tool.validate(bad))
    good = copy.deepcopy(data)
    check("synth-valid", tool.validate(good) == [] and tool.summarize(good)["valid"] is True)
    readme = open(os.path.join(HERE,"README.md"),encoding="utf-8").read() if os.path.isfile(os.path.join(HERE,"README.md")) else ""
    check("readme-present", bool(readme))
    check("readme-untested", "Untested" in readme and "Could not confirm" in readme, readme[:80])
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if all(results) else "self-test: FAILED")
sys.exit(0 if all(results) else 1)
