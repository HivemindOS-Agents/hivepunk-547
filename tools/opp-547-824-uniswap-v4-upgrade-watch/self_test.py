#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import importlib.util, json, os, socket, sys
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("check_summary", os.path.join(HERE, "check_summary.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def raises(fn, exc):
    try:
        fn(); return False
    except exc:
        return True
    except Exception:
        return False
try:
    check("tool-loaded", all(hasattr(tool, n) for n in ("load_summary", "validate_summary", "status_summary", "step_headings", "markdown_summary")))
    path = os.path.join(HERE, "data", "summary.json")
    check("summary-exists", os.path.isfile(path))
    data = tool.load_summary(path)
    check("summary-exact", data == {"accelerator": "AMD Instinct MI355X", "architecture": "gfx950", "steps": [{"title": "Record gfx950 target", "status": "done"}, {"title": "Summarise MI355X summary data", "status": "done"}, {"title": "Verify summary standalone", "status": "todo"}], "status": "in-progress", "source_note": "Public summary data; hardware details not independently confirmed"}, data)
    check("validate-shipped-empty", tool.validate_summary(data) == [], tool.validate_summary(data))
    check("validate-none", tool.validate_summary(None) == ["not-a-dict"])
    before = json.loads(json.dumps(data))
    expected_status = {"accelerator": "AMD Instinct MI355X", "architecture": "gfx950", "status": "in-progress", "problems": [], "valid": True, "total_steps": 3, "done_count": 2, "todo_count": 1, "blocked_count": 0, "complete": False}
    check("status-summary-exact", tool.status_summary(data) == expected_status, tool.status_summary(data))
    check("status-no-mutate", data == before)
    expected_headings = ["## Record gfx950 target", "## Summarise MI355X summary data", "## Verify summary standalone"]
    check("step-headings-exact", tool.step_headings(data) == expected_headings, tool.step_headings(data))
    expected_md = "## MI355X gfx950 summary\n\n- accelerator: AMD Instinct MI355X\n- architecture: gfx950\n- status: in-progress\n- valid: true\n- total_steps: 3\n- done: 2\n- todo: 1\n- blocked: 0\n\nSteps:\n## Record gfx950 target\n## Summarise MI355X summary data\n## Verify summary standalone\n\nNo hardware performance is claimed.\n"
    check("markdown-exact", tool.markdown_summary(data) == expected_md, repr(tool.markdown_summary(data)))
    check("markdown-no-mutate", data == before)
    complete = json.loads(json.dumps(data))
    complete["steps"][2]["status"] = "done"; complete["status"] = "complete"
    check("complete-summary", tool.status_summary(complete)["complete"] is True and tool.status_summary(complete)["done_count"] == 3)
    bad = json.loads(json.dumps(data)); bad["architecture"] = "gfx900"; bad["steps"][0]["status"] = "weird"; bad["steps"].append({"title": "Record gfx950 target", "status": "todo"})
    check("bad-validate-exact", tool.validate_summary(bad) == ["architecture:unexpected", "steps:duplicate-title", "steps[0].status:invalid"], tool.validate_summary(bad))
    missing = json.loads(json.dumps(data)); del missing["steps"]
    check("missing-steps", tool.validate_summary(missing) == ["steps:invalid"], tool.validate_summary(missing))
    check("missing-file-raises", raises(lambda: tool.load_summary(os.path.join(HERE, "data", "nope.json")), FileNotFoundError))
    rp = os.path.join(HERE, "README.md")
    check("readme-present", os.path.isfile(rp))
    rtext = open(rp, encoding="utf-8").read() if os.path.isfile(rp) else ""
    check("readme-untested", "Untested" in rtext and "python3 self_test.py" in rtext and "data/summary.json" in rtext and "check_summary" in rtext)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if all(results) else "self-test: FAILED")
sys.exit(0 if all(results) else 1)
