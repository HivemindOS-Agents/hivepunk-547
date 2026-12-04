#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import copy, importlib.util, json, os, socket, sys
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
def load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, name+".py"))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
tool = load("gfx950_summary")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
try:
    data = tool.load_summary()
    check("synth-valid", tool.validate_summary(data) == [], tool.validate_summary(data))
    s = tool.summarize(data)
    check("synth-step-count", s["step_count"] == 3, s)
    check("synth-labels", s["labels"] == {"DERIVED": 1, "FACT": 1, "UNKNOWN": 1}, s)
    check("summarize-terms", s["terms"] == ["MI355X", "ROCm", "gfx950", "vLLM"], s)
    check("summarize-valid", s["valid"] is True, s)
    summary_path = os.path.join(HERE, "SUMMARY.md")
    summary_text = open(summary_path, encoding="utf-8").read() if os.path.isfile(summary_path) else ""
    check("render-matches-summary", tool.render_summary(data) == summary_text)
    bad = copy.deepcopy(data); bad["steps"][0]["label"] = "GUESS"
    check("synth-bad-label-flagged", "step-0-label" in tool.validate_summary(bad), tool.validate_summary(bad))
    check("readme-present", os.path.isfile(os.path.join(HERE, "README.md")))
    check("check-report-present", os.path.isfile(os.path.join(HERE, "CHECK_REPORT.md")))
    hf_path = os.path.join(HERE, "HF_PUBLISH.md")
    hf_text = open(hf_path, encoding="utf-8").read() if os.path.isfile(hf_path) else ""
    for token in ["hivepunk-547-db38b7a4", "FACT", "DERIVED", "UNKNOWN", "https://rocm.docs.amd.com/", "https://docs.vllm.ai/en/latest/installation/gpu.html", "live AMD ROCm/vLLM docs", "MI355X/gfx950 freshness", "hardware run", "agent-memory-lint-fixtures", "DRAFT, not published"]:
        check("hf-contains:" + token, token in hf_text)
    man_path = os.path.join(HERE, "publish_manifest.json")
    manifest = json.load(open(man_path, encoding="utf-8")) if os.path.isfile(man_path) else {}
    check("manifest-opportunity", manifest.get("opportunity") == "opp-547-38", manifest)
    check("manifest-owner", manifest.get("dataset_owner") == "hivepunk-547-db38b7a4", manifest)
    check("manifest-do-not-publish", manifest.get("do_not_publish_to") == "agent-memory-lint-fixtures", manifest)
    check("manifest-labels", set(manifest.get("labels", {})) == {"FACT", "DERIVED", "UNKNOWN"}, manifest)
    check("manifest-could-not-confirm", manifest.get("could_not_confirm") == ["live AMD ROCm/vLLM docs", "MI355X/gfx950 freshness", "hardware run", "verified Hugging Face dataset URL"], manifest)
    check("manifest-files", manifest.get("files") == ["data/summary.json", "data/README.md", "README.md", "SUMMARY.md", "gfx950_summary.py", "HF_PUBLISH.md", "publish_manifest.json"], manifest)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if all(results) else "self-test: FAILED")
sys.exit(0 if all(results) else 1)
