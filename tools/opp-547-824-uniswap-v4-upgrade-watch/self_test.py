#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import copy, hashlib, importlib.util, json, os, socket, sys
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
def load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, name + ".py"))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
tool = load("hollow_hook")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
try:
    data = tool.load_pool()
    check("pool-opportunity", data.get("opportunity") == "opp-547-39", data)
    check("pool-chain-dex", (data.get("chain"), data.get("dex")) == ("ethereum", "uniswap-v4"), data)
    check("pool-ask", data.get("ask_url") == "https://github.com/KyberNetwork/kyberswap-dex-lib/issues/1897", data)
    check("pool-required-fields", list(tool.REQUIRED_POOL_FIELDS) == ["pool_address", "hook_address", "token0", "token1", "fee", "tick_spacing", "pool_key"], tool.REQUIRED_POOL_FIELDS)
    problems = tool.validate_pool_data(data)
    check("validate-problem-count", problems == sorted("pool." + f + ":UNKNOWN" for f in tool.REQUIRED_POOL_FIELDS), problems)
    r = tool.readiness_report(data)
    check("readiness-not-ready", r["ready"] is False and r["problem_count"] == 7 and r["unknown_count"] == 7 and r["chain"] == "ethereum" and r["dex"] == "uniswap-v4", r)
    check("blocking-fields", tool.blocking_fields(data) == list(tool.REQUIRED_POOL_FIELDS), tool.blocking_fields(data))
    check("gate-block", tool.gate_decision(data) == {"decision": "block", "ready": False, "problems": problems}, tool.gate_decision(data))
    cfg = tool.to_proto_config(data)
    check("proto-config", cfg["proto_hook"] == "HollowV4Hook" and cfg["ready"] is False and cfg["lifecycle"] == ["before_swap", "after_swap"] and cfg["estimator"] == "UNKNOWN - not implemented" and cfg["problems"] == problems, cfg)
    canonical = json.dumps(data, sort_keys=True, separators=(",", ":"))
    expected_fp = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    check("fingerprint", tool.fingerprint(data) == expected_fp and len(expected_fp) == 64, tool.fingerprint(data))
    md = tool.markdown_summary(data)
    check("markdown", md.startswith("# Hollow Uniswap v4 hook draft") and "Ready: False" in md and "pool_address" in md and expected_fp in md, md)
    hook = tool.HollowV4Hook(data)
    check("hook-not-ready", hook.is_ready() is False)
    try:
        hook.quote(); check("hook-quote-blocked", False, "no raise")
    except tool.HollowHookNotReady:
        check("hook-quote-blocked", True)
    bad = copy.deepcopy(data); bad["chain"] = "base"
    check("synth-bad-chain-flagged", "chain:base" in tool.validate_pool_data(bad), tool.validate_pool_data(bad))
    ready = copy.deepcopy(data)
    ready["pool"] = {"pool_address": "0x" + "1" * 40, "hook_address": "0x" + "2" * 40, "token0": "0x" + "3" * 40, "token1": "0x" + "4" * 40, "fee": 3000, "tick_spacing": 60, "pool_key": "synthetic-test-only"}
    check("synth-ready-valid", tool.validate_pool_data(ready) == [], tool.validate_pool_data(ready))
    check("synth-ready-gate", tool.gate_decision(ready)["decision"] == "allow" and tool.blocking_fields(ready) == [], tool.gate_decision(ready))
    check("synth-ready-hook", tool.HollowV4Hook(ready).is_ready() is True)
    try:
        tool.HollowV4Hook(ready).quote(); check("synth-ready-quote-notimplemented", False, "no raise")
    except NotImplementedError:
        check("synth-ready-quote-notimplemented", True)
    readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read() if os.path.isfile(os.path.join(HERE, "README.md")) else ""
    check("readme-present", bool(readme))
    check("readme-untested", "Untested" in readme and "Could not confirm" in readme, readme[:80])
    check("readme-ask", "https://github.com/KyberNetwork/kyberswap-dex-lib/issues/1897" in readme)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if all(results) else "self-test: FAILED")
sys.exit(0 if all(results) else 1)
