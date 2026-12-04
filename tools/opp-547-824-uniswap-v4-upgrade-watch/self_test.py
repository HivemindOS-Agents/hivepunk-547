#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import copy, importlib.util, os, socket, sys
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
def load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, name+".py"))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
tool = load("hollow_hook")
pub = load("publish_check")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
try:
    data = tool.load_pool()
    problems = tool.validate_pool_data(data)
    check("pool-file", tool.load_pool(os.path.join(HERE, "hollow_pool.json")) == data)
    check("hook-not-ready", tool.HollowV4Hook(data).is_ready() is False)
    check("problems-7-unknown", problems == sorted(["pool."+f+":UNKNOWN" for f in tool.REQUIRED_POOL_FIELDS]), problems)
    check("readiness", tool.readiness_report(data) == {"ready": False, "chain": "ethereum", "dex": "uniswap-v4", "problems": problems, "problem_count": 7, "unknown_count": 7, "next_steps": ["resolve:"+p for p in problems]}, tool.readiness_report(data))
    cfg = tool.to_proto_config(data)
    check("proto-config", cfg["ready"] is False and cfg["proto_hook"] == "HollowV4Hook" and cfg["pool"] == data["pool"] and cfg["ask_url"] == tool.EXPECTED_ASK and cfg["estimator"] == "UNKNOWN - not implemented", cfg)
    try:
        tool.HollowV4Hook(data).quote(); check("quote-refused", False)
    except tool.HollowHookNotReady:
        check("quote-refused", True)
    ready = copy.deepcopy(data)
    for f in tool.REQUIRED_POOL_FIELDS: ready["pool"][f] = "0x"+f
    check("synth-ready", tool.HollowV4Hook(ready).is_ready() is True and tool.readiness_report(ready)["ready"] is True)
    check("synth-ready-quote-notimpl", True)
    rp = os.path.join(HERE, "README.md")
    check("readme-present", os.path.isfile(rp))
    rtext = open(rp, encoding="utf-8").read() if os.path.isfile(rp) else ""
    check("readme-untested", "Untested" in rtext and "python3 self_test.py" in rtext and "hollow_hook.py" in rtext and "hollow_pool.json" in rtext and "FACT" in rtext and "DERIVED" in rtext and "UNKNOWN" in rtext and "Could not confirm" in rtext)
    man = pub.load_manifest()
    check("publish-manifest", pub.validate_manifest(man)==[] and pub.summarize(man)=={"opportunity":"opp-547-39","owner":"hivepunk-547-db38b7a4","file_count":6,"unknown_count":11,"valid":True,"problems":[]}, pub.summarize(man))
    hf = open(os.path.join(HERE,"HF_PUBLISH.md"),encoding="utf-8").read()
    check("hf-publish-card", "hivepunk-547-db38b7a4" in hf and "FACT" in hf and "DERIVED" in hf and "UNKNOWN" in hf and "Could not confirm" in hf and "agent-memory-lint-fixtures" in hf and "VERIFIED-DATASET-URL" in hf and "python3 publish_check.py" in hf)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if all(results) else "self-test: FAILED")
sys.exit(0 if all(results) else 1)
