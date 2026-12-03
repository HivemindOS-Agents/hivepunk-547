#!/usr/bin/env python3
"""Self-test: run alone in this folder, no args, no network.
Imports hollow_hook.py (the tool's own code), runs it on
hollow_pool.json and on synthetic in-memory samples, compares
outputs exactly. Exits 0 only when every check passes."""
import importlib.util, json, os, socket, sys
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("hollow_hook", os.path.join(HERE, "hollow_hook.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ")+name+((" "+str(detail)) if detail and not ok else "")); results.append(bool(ok))
try:
    check("tool-module-loaded", hasattr(tool, "HollowV4Hook") and hasattr(tool, "to_proto_config") and hasattr(tool, "load_pool") and hasattr(tool, "validate_pool_data") and hasattr(tool, "readiness_report"))
    path = os.path.join(HERE, "hollow_pool.json")
    check("pool-exists", os.path.isfile(path))
    data = tool.load_pool(path)
    check("pool-opportunity", data.get("opportunity") == "opp-547-39")
    check("pool-chain", data.get("chain") == "ethereum")
    check("pool-dex", data.get("dex") == "uniswap-v4")
    check("pool-ask", data.get("ask_url") == "https://github.com/KyberNetwork/kyberswap-dex-lib/issues/1897")
    hook = tool.HollowV4Hook(data)
    check("not-ready-unknown-pool", hook.is_ready() is False)
    problems = tool.validate_pool_data(data)
    check("validate-unknown-count", problems == sorted("pool." + k + ":UNKNOWN" for k in tool.REQUIRED_POOL_FIELDS), problems)
    check("validate-non-dict", tool.validate_pool_data(None) == ["not-a-dict"])
    bad_chain = json.loads(json.dumps(data)); bad_chain["chain"] = "base"
    check("validate-bad-chain", "chain:base" in tool.validate_pool_data(bad_chain))
    try:
        hook.quote(); check("quote-refused-when-not-ready", False)
    except tool.HollowHookNotReady:
        check("quote-refused-when-not-ready", True)
    cfg = tool.to_proto_config(data)
    check("proto-config-target", cfg.get("integration_target") == "kyberswap-dex-lib" and cfg.get("proto_hook") == "HollowV4Hook")
    check("proto-config-not-ready", cfg.get("ready") is False and cfg.get("lifecycle") == ["before_swap", "after_swap"])
    check("proto-config-problems", cfg.get("problems") == problems)
    check("proto-config-json-roundtrip", json.loads(json.dumps(cfg)) == cfg)
    check("proto-config-preserves-unknown", all(str(v).startswith("UNKNOWN") for v in cfg["pool"].values()))
    report = tool.readiness_report(data)
    check("report-not-ready", report == {"ready": False, "chain": "ethereum", "dex": "uniswap-v4", "problems": problems, "problem_count": 7, "unknown_count": 7, "next_steps": ["resolve:" + p for p in problems]}, report)
    check("report-json-roundtrip", json.loads(json.dumps(report)) == report)
    check("report-non-dict", tool.readiness_report(None) == {"ready": False, "chain": None, "dex": None, "problems": ["not-a-dict"], "problem_count": 1, "unknown_count": 0, "next_steps": ["resolve:not-a-dict"]})
    ready_data = json.loads(json.dumps(data)); ready_data["pool"] = {k: "0x0000000000000000000000000000000000000000" for k in data["pool"]}
    ready_hook = tool.HollowV4Hook(ready_data)
    check("validate-ready-empty", tool.validate_pool_data(ready_data) == [])
    check("ready-when-known", ready_hook.is_ready() is True)
    check("ready-config", tool.to_proto_config(ready_data).get("ready") is True)
    check("report-ready", tool.readiness_report(ready_data) == {"ready": True, "chain": "ethereum", "dex": "uniswap-v4", "problems": [], "problem_count": 0, "unknown_count": 0, "next_steps": []})
    try:
        ready_hook.quote(); check("ready-quote-not-implemented", False)
    except NotImplementedError:
        check("ready-quote-not-implemented", True)
    check("readme-present", os.path.isfile(os.path.join(HERE, "README.md")))
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if all(results) else "self-test: FAILED")
sys.exit(0 if all(results) else 1)
