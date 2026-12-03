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
EXPECTED_DATA = {"accelerator": "AMD Instinct MI355X", "architecture": "gfx950", "status": "in-progress", "source_note": "Public summary data; hardware details not independently confirmed", "steps": [{"title": "Record gfx950 target", "status": "done"}, {"title": "Summarise MI355X summary data", "status": "done"}, {"title": "Verify summary standalone", "status": "todo"}]}
EXPECTED_SUMMARY = {"accelerator": "AMD Instinct MI355X", "architecture": "gfx950", "status": "in-progress", "problems": [], "valid": True, "total_steps": 3, "done_count": 2, "todo_count": 1, "blocked_count": 0, "complete": False}
EXPECTED_HEADINGS = ["## Record gfx950 target", "## Summarise MI355X summary data", "## Verify summary standalone"]
EXPECTED_MARKDOWN = "## MI355X gfx950 summary\n\n- accelerator: AMD Instinct MI355X\n- architecture: gfx950\n- status: in-progress\n- valid: true\n- total_steps: 3\n- done: 2\n- todo: 1\n- blocked: 0\n\nSteps:\n## Record gfx950 target\n## Summarise MI355X summary data\n## Verify summary standalone\n\nNo hardware performance is claimed.\n"
try:
    check("tool-loaded", all(hasattr(tool, n) for n in ("load_summary", "validate_summary", "status_summary", "step_headings", "markdown_summary")))
    path = os.path.join(HERE, "data", "summary.json")
    check("summary-exists", os.path.isfile(path))
    data = tool.load_summary(path)
    check("summary-exact", data == EXPECTED_DATA, data)
    check("summary-default-path", tool.load_summary() == EXPECTED_DATA)
    check("validate-shipped-exact", tool.validate_summary(data) == [], tool.validate_summary(data))
    check("validate-none", tool.validate_summary(None) == ["not-a-dict"])
    before = json.loads(json.dumps(data))
    check("status-summary-exact", tool.status_summary(data) == EXPECTED_SUMMARY, tool.status_summary(data))
    check("status-summary-default", tool.status_summary() == EXPECTED_SUMMARY)
    check("headings-exact", tool.step_headings(data) == EXPECTED_HEADINGS, tool.step_headings(data))
    check("markdown-exact", tool.markdown_summary(data) == EXPECTED_MARKDOWN, repr(tool.markdown_summary(data)))
    check("markdown-default", tool.markdown_summary() == EXPECTED_MARKDOWN)
    check("no-mutate", data == before)
    check("validate-bad-accelerator", "accelerator:unexpected" in tool.validate_summary({"accelerator": "x", "architecture": "gfx950", "status": "in-progress", "steps": [{"title": "A", "status": "done"}]}))
    check("validate-bad-arch-status", tool.validate_summary({"accelerator": "AMD Instinct MI355X", "architecture": "gfx940", "status": "bogus", "steps": []}) == ["architecture:unexpected", "status:invalid", "steps:invalid"])
    check("validate-bad-step", "steps[0].status:invalid" in tool.validate_summary({"accelerator": "AMD Instinct MI355X", "architecture": "gfx950", "status": "in-progress", "steps": [{"title": "A", "status": "weird"}]}))
    check("validate-duplicate", "steps:duplicate-title" in tool.validate_summary({"accelerator": "AMD Instinct MI355X", "architecture": "gfx950", "status": "in-progress", "steps": [{"title": "A", "status": "done"}, {"title": "A", "status": "todo"}]}))
    done_only = {"accelerator": "AMD Instinct MI355X", "architecture": "gfx950", "status": "complete", "steps": [{"title": "Only", "status": "done"}]}
    check("synthetic-complete", tool.status_summary(done_only)["complete"] is True and tool.status_summary(done_only)["done_count"] == 1)
    check("missing-file-raises", raises(lambda: tool.load_summary(os.path.join(HERE, "nope.json")), FileNotFoundError))
    rp = os.path.join(HERE, "README.md")
    check("readme-present", os.path.isfile(rp))
    rtext = open(rp, encoding="utf-8").read() if os.path.isfile(rp) else ""
    check("readme-untested", "Untested" in rtext and "python3 self_test.py" in rtext and "check_summary.py" in rtext and "data/summary.json" in rtext and "gfx950" in rtext)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if all(results) else "self-test: FAILED")
sys.exit(0 if all(results) else 1)
