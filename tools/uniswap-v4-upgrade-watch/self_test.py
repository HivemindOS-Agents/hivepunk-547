#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import hashlib, importlib.util, json, os, socket, sys
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("hollow_hook", os.path.join(HERE, "hollow_hook.py"))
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
ADDR0 = "0x" + "11" * 20
ADDR1 = "0x" + "22" * 20
ADDR2 = "0x" + "33" * 20
KNOWN_POOL = {"pool_address": ADDR0, "hook_address": ADDR1, "token0": ADDR1, "token1": ADDR2, "fee": 3000, "tick_spacing": 60, "pool_key": "test-pool-key"}
KNOWN = {"chain": "ethereum", "dex": "uniswap-v4", "ask_url": tool.EXPECTED_ASK, "integration_target": "kyberswap-dex-lib", "pool": dict(KNOWN_POOL)}
SHIPPED_PROBLEMS = ["pool.fee:UNKNOWN", "pool.hook_address:UNKNOWN", "pool.pool_address:UNKNOWN", "pool.pool_key:UNKNOWN", "pool.tick_spacing:UNKNOWN", "pool.token0:UNKNOWN", "pool.token1:UNKNOWN"]
EXPECTED_MARKDOWN = "# Hollow Uniswap v4 hook\n\n- chain: ethereum\n- dex: uniswap-v4\n- ready: false\n- decision: block\n- problems: 7\n- coverage: 0/7\n\nBlocking fields:\n- pool_address\n- hook_address\n- token0\n- token1\n- fee\n- tick_spacing\n- pool_key\n\nNext: source:pool.fee:UNKNOWN\nNo quote or swap claimed.\n"
try:
    names = ("load_pool","validate_pool_data","readiness_report","to_proto_config","describe_lifecycle","integration_checklist","gate_decision","source_plan","fill_template","merge_fetched_pool","export_summary","field_status","coverage_report","fingerprint","markdown_summary","next_action","blocking_fields","HollowV4Hook","HollowHookNotReady")
    check("tool-loaded", all(hasattr(tool, n) for n in names))
    path = os.path.join(HERE, "hollow_pool.json")
    check("pool-exists", os.path.isfile(path))
    data = tool.load_pool(path)
    check("pool-default", tool.load_pool() == data)
    check("pool-chain-dex", data.get("chain") == "ethereum" and data.get("dex") == "uniswap-v4" and data.get("ask_url") == tool.EXPECTED_ASK)
    check("validate-shipped-exact", tool.validate_pool_data(data) == SHIPPED_PROBLEMS, tool.validate_pool_data(data))
    check("validate-none", tool.validate_pool_data(None) == ["not-a-dict"])
    check("validate-known-exact", tool.validate_pool_data(KNOWN) == [], tool.validate_pool_data(KNOWN))
    check("readiness-shipped", tool.readiness_report(data)["ready"] is False and tool.readiness_report(data)["problem_count"] == 7 and tool.readiness_report(data)["unknown_count"] == 7 and tool.readiness_report(data)["next_steps"] == ["resolve:"+p for p in SHIPPED_PROBLEMS])
    check("readiness-known", tool.readiness_report(KNOWN) == {"ready": True, "chain": "ethereum", "dex": "uniswap-v4", "problems": [], "problem_count": 0, "unknown_count": 0, "next_steps": []})
    hook = tool.HollowV4Hook(data)
    check("hook-not-ready", hook.is_ready() is False and raises(lambda: hook.quote(), tool.HollowHookNotReady) and raises(lambda: hook.swap(), tool.HollowHookNotReady) and raises(lambda: hook.before_swap(), tool.HollowHookNotReady))
    hook2 = tool.HollowV4Hook(KNOWN)
    check("hook-ready-stub", hook2.is_ready() is True and raises(lambda: hook2.quote(), NotImplementedError))
    cfg = tool.to_proto_config(data)
    check("proto-config-shipped", cfg["ready"] is False and cfg["pool"]["fee"] == "UNKNOWN - not fetched" and cfg["problems"] == SHIPPED_PROBLEMS and cfg["lifecycle"] == ["before_swap", "after_swap"])
    check("lifecycle", tool.describe_lifecycle(data) == [{"step": s, "ready": False, "status": "blocked"} for s in ("before_swap","after_swap","quote","swap")])
    check("checklist", tool.integration_checklist(KNOWN) == ["implement-estimator", "integrate-kyberswap-dex-lib"] and tool.integration_checklist(data)[0] == "resolve:pool.fee:UNKNOWN")
    check("gate", tool.gate_decision(data) == {"decision": "block", "ready": False, "problems": SHIPPED_PROBLEMS} and tool.gate_decision(KNOWN)["decision"] == "allow")
    sp = tool.source_plan(data)
    check("source-plan", len(sp) == 7 and sp[0] == {"field": "pool_address", "action": "fetch:pool_address-from-ask", "source": tool.EXPECTED_ASK, "status": "unknown"})
    check("fill-template", tool.fill_template()["pool"] == {f: "UNKNOWN - not fetched" for f in tool.REQUIRED_POOL_FIELDS})
    before = json.loads(json.dumps(data))
    merged = tool.merge_fetched_pool(data, KNOWN_POOL)
    check("merge-known", tool.validate_pool_data(merged) == [] and data == before and merged["pool"] == KNOWN_POOL)
    check("merge-unknown-key", raises(lambda: tool.merge_fetched_pool(data, {"nope": 1}), ValueError))
    exp = tool.export_summary(data)
    check("export", exp["ready"] is False and exp["decision"] == "block" and exp["problem_count"] == 7 and exp["blocked_steps"] == ["before_swap","after_swap","quote","swap"] and exp["pool_fields"] == data["pool"] and len(exp["source_items"]) == 7)
    check("field-status", tool.field_status(data) == {f: "unknown" for f in tool.REQUIRED_POOL_FIELDS} and tool.field_status(KNOWN) == {f: "known" for f in tool.REQUIRED_POOL_FIELDS})
    check("coverage", tool.coverage_report(data) == {"known": 0, "unknown": 7, "missing": 0, "invalid": 0, "known_ratio": 0.0, "total": 7} and tool.coverage_report(KNOWN)["known_ratio"] == 1.0)
    canon = json.dumps(data["pool"], sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    check("fingerprint", tool.fingerprint(data) == hashlib.sha256(canon.encode("utf-8")).hexdigest() and len(tool.fingerprint(data)) == 64)
    check("markdown-exact", tool.markdown_summary(data) == EXPECTED_MARKDOWN, repr(tool.markdown_summary(data)))
    check("next-action", tool.next_action(data) == "source:pool.fee:UNKNOWN" and tool.next_action(KNOWN) == "implement-estimator")
    check("blocking-fields", tool.blocking_fields(data) == list(tool.REQUIRED_POOL_FIELDS) and tool.blocking_fields(KNOWN) == [])
    bad = json.loads(json.dumps(KNOWN)); bad["pool"]["fee"] = -1; bad["pool"]["pool_address"] = "bad"; bad["pool"]["token1"] = bad["pool"]["token0"]
    check("bad-validate", "pool.fee:INVALID" in tool.validate_pool_data(bad) and "pool.pool_address:INVALID" in tool.validate_pool_data(bad) and "pool.token1:INVALID" in tool.validate_pool_data(bad))
    check("bad-next-action", tool.next_action(bad) == "source:" + tool.validate_pool_data(bad)[0])
    check("bad-blocking-fields", set(tool.blocking_fields(bad)) == {"fee", "pool_address", "token1"})
    missing = {"chain": "ethereum", "dex": "uniswap-v4", "ask_url": tool.EXPECTED_ASK, "pool": {}}
    check("missing-status-coverage", tool.field_status(missing) == {f: "missing" for f in tool.REQUIRED_POOL_FIELDS} and tool.coverage_report(missing)["missing"] == 7)
    check("missing-blocking-fields", tool.blocking_fields(missing) == list(tool.REQUIRED_POOL_FIELDS))
    check("missing-file-raises", raises(lambda: tool.load_pool(os.path.join(HERE, "nope.json")), FileNotFoundError))
    rp = os.path.join(HERE, "README.md")
    check("readme-present", os.path.isfile(rp))
    rtext = open(rp, encoding="utf-8").read() if os.path.isfile(rp) else ""
    check("readme-untested", "Untested" in rtext and "python3 self_test.py" in rtext and "hollow_hook.py" in rtext and "hollow_pool.json" in rtext and "blocking_fields" in rtext)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if all(results) else "self-test: FAILED")
sys.exit(0 if all(results) else 1)
