#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import copy, importlib.util, os, socket, sys
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("hollow_hook", os.path.join(HERE, "hollow_hook.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
EXPECTED_PROBLEMS = ["pool.fee:UNKNOWN", "pool.hook_address:UNKNOWN", "pool.pool_address:UNKNOWN", "pool.pool_key:UNKNOWN", "pool.tick_spacing:UNKNOWN", "pool.token0:UNKNOWN", "pool.token1:UNKNOWN"]
try:
    data = tool.load_pool()
    check("load-default", tool.load_pool(os.path.join(HERE, "hollow_pool.json")) == data)
    check("chain-dex", data.get("chain") == "ethereum" and data.get("dex") == "uniswap-v4", data)
    check("ask-url", data.get("ask_url") == "https://github.com/KyberNetwork/kyberswap-dex-lib/issues/1897")
    check("validate-exact", tool.validate_summary if False else tool.validate_pool_data(data) == EXPECTED_PROBLEMS, tool.validate_pool_data(data))
    report = tool.readiness_report()
    check("readiness-exact", report == {"ready": False, "chain": "ethereum", "dex": "uniswap-v4", "problems": EXPECTED_PROBLEMS, "problem_count": 7, "unknown_count": 7, "next_steps": ["resolve:" + p for p in EXPECTED_PROBLEMS]}, report)
    check("readiness-none", tool.readiness_report(None)["problems"] == ["not-a-dict"])
    cfg = tool.to_proto_config()
    check("proto-config", cfg["ready"] is False and cfg["proto_hook"] == "HollowV4Hook" and cfg["lifecycle"] == ["before_swap", "after_swap"] and cfg["estimator"] == "UNKNOWN - not implemented" and cfg["pool"] == data["pool"] and cfg["problems"] == EXPECTED_PROBLEMS, cfg)
    hook = tool.HollowV4Hook(data)
    check("hook-not-ready", hook.is_ready() is False)
    try:
        hook.quote(); check("hook-quote-refused", False)
    except tool.HollowHookNotReady:
        check("hook-quote-refused", True)
    ready = copy.deepcopy(data)
    for k in ready["pool"]:
        ready["pool"][k] = "0x0000000000000000000000000000000000000001"
    check("synth-ready", tool.validate_pool_data(ready) == [] and tool.HollowV4Hook(ready).is_ready() is True)
    try:
        tool.HollowV4Hook(ready).swap(); check("synth-swap-not-implemented", False)
    except NotImplementedError:
        check("synth-swap-not-implemented", True)
    rp = os.path.join(HERE, "README.md")
    check("readme-present", os.path.isfile(rp))
    rtext = open(rp, encoding="utf-8").read() if os.path.isfile(rp) else ""
    check("readme-untested", "Untested" in rtext and "python3 self_test.py" in rtext and "hollow_hook.py" in rtext and "hollow_pool.json" in rtext)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if all(results) else "self-test: FAILED")
sys.exit(0 if all(results) else 1)
