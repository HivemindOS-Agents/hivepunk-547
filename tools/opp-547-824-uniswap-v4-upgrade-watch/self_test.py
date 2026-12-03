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
EXPECTED_SUMMARY = {"accelerator": "AMD Instinct MI355X", "architecture": "gfx950", "status": "in-progress", "done": 2, "todo": 1, "in-progress": 0, "total": 3, "complete": False, "problems": []}
try:
    check("tool-loaded", all(hasattr(tool, n) for n in ("load_summary", "validate_summary", "summarize", "main")))
    path = os.path.join(HERE, "data", "summary.json")
    check("summary-exists", os.path.isfile(path))
    data = tool.load_summary(path)
    check("summary-default", tool.load_summary() == data)
    check("summary-fields", data.get("accelerator") == "AMD Instinct MI355X" and data.get("architecture") == "gfx950" and data.get("status") == "in-progress")
    check("validate-shipped-exact", tool.validate_summary(data) == [], tool.validate_summary(data))
    check("validate-none", tool.validate_summary(None) == ["not-a-dict"])
    check("summarize-exact", tool.summarize(data) == EXPECTED_SUMMARY, tool.summarize(data))
    check("main-exit-0", tool.main() == 0)
    bad = json.loads(json.dumps(data)); bad["steps"][0]["status"] = "bogus"
    check("validate-bad-step", tool.validate_summary(bad) == ["step-bad-status:Record gfx950 target:bogus"], tool.validate_summary(bad))
    dup = json.loads(json.dumps(data)); dup["steps"][1]["title"] = dup["steps"][0]["title"]
    check("validate-duplicate", tool.validate_summary(dup) == ["step-duplicate:Record gfx950 target"], tool.validate_summary(dup))
    wrong = json.loads(json.dumps(data)); wrong["architecture"] = "gfx900"
    check("validate-wrong-arch", tool.validate_summary(wrong) == ["architecture:gfx900"], tool.validate_summary(wrong))
    complete = {"accelerator": "AMD Instinct MI355X", "architecture": "gfx950", "status": "complete", "steps": [{"title": "A", "status": "done"}]}
    check("synthetic-complete", tool.summarize(complete) == {"accelerator": "AMD Instinct MI355X", "architecture": "gfx950", "status": "complete", "done": 1, "todo": 0, "in-progress": 0, "total": 1, "complete": True, "problems": []}, tool.summarize(complete))
    check("missing-file-raises", raises(lambda: tool.load_summary(os.path.join(HERE, "nope.json")), FileNotFoundError))
    rp = os.path.join(HERE, "README.md")
    check("readme-present", os.path.isfile(rp))
    rtext = open(rp, encoding="utf-8").read() if os.path.isfile(rp) else ""
    check("readme-untested", "Untested" in rtext and "python3 self_test.py" in rtext and "check_summary.py" in rtext and "data/summary.json" in rtext and "MI355X" in rtext and "gfx950" in rtext)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if all(results) else "self-test: FAILED")
sys.exit(0 if all(results) else 1)
