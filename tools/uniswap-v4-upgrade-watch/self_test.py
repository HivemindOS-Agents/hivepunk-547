#!/usr/bin/env python3
"""Self-test: run alone in this folder, no args, no network.
Imports hollow_hook.py (the tool's own code), runs it on
hollow_pool.json plus synthetic pools, compares outputs exactly.
Exits 0 only when every check passes."""
import importlib.util, json, os, socket, sys
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("hollow_hook", os.path.join(HERE, "hollow_hook.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ")+name+((" "+str(detail)) if detail and not ok else "")); results.append(bool(ok))
def raises(fn, exc):
    try:
        fn(); return False
    except exc:
        return True
    except Exception:
        return False
try:
    check("tool-module-loaded", hasattr(tool, "load_pool") and hasattr(tool, "validate_pool_data") and hasattr(tool, "readiness_report") and hasattr(tool, "to_proto_config") and hasattr(tool, "describe_lifecycle") and hasattr(tool, "integration_checklist") and hasattr(tool, "gate_decision") and hasattr(tool, "source_plan") and hasattr(tool, "fill_template") and hasattr(tool, "merge_fetched_pool") and hasattr(tool, "export_summary") and hasattr(tool, "field_status") and hasattr(tool, "coverage_report") and hasattr(tool, "HollowV4Hook"))
    path = os.path.join(HERE, "hollow_pool.json")
    check("pool-exists", os.path.isfile(path))
    data = tool.load_pool(path)
    check("pool-chain-dex-ask", data.get("opportunity") == "opp-547-39" and data.get("chain") == "ethereum" and data.get("dex") == "uniswap-v4" and data.get("ask_url") == "https://github.com/KyberNetwork/kyberswap-dex-lib/issues/1897", data)
    expected_problems = ["pool.fee:UNKNOWN", "pool.hook_address:UNKNOWN", "pool.pool_address:UNKNOWN", "pool.pool_key:UNKNOWN", "pool.tick_spacing:UNKNOWN", "pool.token0:UNKNOWN", "pool.token1:UNKNOWN"]
    check("validate-exact", tool.validate_pool_data(data) == expected_problems, tool.validate_pool_data(data))
    check("validate-none", tool.validate_pool_data(None) == ["not-a-dict"])
    hook = tool.HollowV4Hook(data)
    check("hook-not-ready", hook.is_ready() is False)
    check("quote-refused", raises(lambda: hook.quote(), tool.HollowHookNotReady))
    check("swap-refused", raises(lambda: hook.swap(), tool.HollowHookNotReady))
    check("before-swap-refused", raises(lambda: hook.before_swap(), tool.HollowHookNotReady))
    report = tool.readiness_report(data)
    expected_report = {"ready": False, "chain": "ethereum", "dex": "uniswap-v4", "problems": expected_problems, "problem_count": 7, "unknown_count": 7, "next_steps": ["resolve:" + p for p in expected_problems]}
    check("readiness-exact", report == expected_report, report)
    check("readiness-json", json.loads(json.dumps(report)) == report)
    life = tool.describe_lifecycle(data)
    check("lifecycle-blocked", life == {"ready": False, "chain": "ethereum", "dex": "uniswap-v4", "problems": expected_problems, "steps": [{"step": s, "status": "blocked:pool.fee:UNKNOWN", "estimator": "UNKNOWN - not fetched"} for s in ("before_swap", "quote", "swap", "after_swap")]}, life)
    checklist = tool.integration_checklist(data)
    check("checklist-exact", checklist == [{"problem": p, "action": "source:" + p, "blocks": ["before_swap", "quote", "swap", "after_swap"]} for p in expected_problems], checklist)
    check("checklist-json", json.loads(json.dumps(checklist)) == checklist)
    gate = tool.gate_decision(data)
    check("gate-block-exact", gate == {"decision": "block", "ready": False, "chain": "ethereum", "dex": "uniswap-v4", "problems": expected_problems, "blocked_steps": ["before_swap", "quote", "swap", "after_swap"]}, gate)
    plan = tool.source_plan(data)
    expected_plan = {"ready": False, "chain": "ethereum", "dex": "uniswap-v4", "ask_url": "https://github.com/KyberNetwork/kyberswap-dex-lib/issues/1897", "items": [{"field": p.split(":",1)[0], "problem": p, "action": "fetch:" + p.split(":",1)[0] + "-from-ask", "source": "https://github.com/KyberNetwork/kyberswap-dex-lib/issues/1897"} for p in expected_problems], "item_count": 7}
    check("source-plan-exact", plan == expected_plan, plan)
    check("source-plan-fields", [i["field"] for i in plan["items"]] == ["pool.fee", "pool.hook_address", "pool.pool_address", "pool.pool_key", "pool.tick_spacing", "pool.token0", "pool.token1"], plan)
    check("source-plan-json", json.loads(json.dumps(plan)) == plan)
    template = tool.fill_template(data)
    expected_template = {"chain": "ethereum", "dex": "uniswap-v4", "ask_url": "https://github.com/KyberNetwork/kyberswap-dex-lib/issues/1897", "pool": {f: "UNKNOWN - not fetched" for f in ("pool_address", "hook_address", "token0", "token1", "fee", "tick_spacing", "pool_key")}}
    check("fill-template-exact", template == expected_template, template)
    check("fill-template-json", json.loads(json.dumps(template)) == template)
    summary = tool.export_summary(data)
    expected_summary = {"chain": "ethereum", "dex": "uniswap-v4", "ask_url": "https://github.com/KyberNetwork/kyberswap-dex-lib/issues/1897", "ready": False, "decision": "block", "problems": expected_problems, "problem_count": 7, "unknown_count": 7, "blocked_steps": ["before_swap", "quote", "swap", "after_swap"], "source_items": 7, "pool_fields": {f: "UNKNOWN - not fetched" for f in ("pool_address", "hook_address", "token0", "token1", "fee", "tick_spacing", "pool_key")}}
    check("export-summary-exact", summary == expected_summary, summary)
    check("export-summary-json", json.loads(json.dumps(summary)) == summary)
    fields_req = ("pool_address", "hook_address", "token0", "token1", "fee", "tick_spacing", "pool_key")
    fstatus = tool.field_status(data)
    check("field-status-exact", fstatus == [{"field": f, "status": "unknown"} for f in fields_req], fstatus)
    check("field-status-json", json.loads(json.dumps(fstatus)) == fstatus)
    cov = tool.coverage_report(data)
    check("coverage-exact", cov == {"ready": False, "chain": "ethereum", "dex": "uniswap-v4", "total": 7, "known_count": 0, "unknown_count": 7, "missing_count": 0, "invalid_count": 0, "coverage_ratio": 0.0, "fields": [{"field": f, "status": "unknown"} for f in fields_req]}, cov)
    check("coverage-json", json.loads(json.dumps(cov)) == cov)
    cfg = tool.to_proto_config(data)
    check("proto-config-target", cfg.get("chain") == "ethereum" and cfg.get("dex") == "uniswap-v4" and cfg.get("proto_hook") == "HollowV4Hook" and cfg.get("ready") is False and cfg.get("lifecycle") == ["before_swap", "after_swap"] and cfg.get("estimator") == "UNKNOWN - not implemented" and cfg.get("problems") == expected_problems, cfg)
    check("proto-config-pool-verbatim", cfg.get("pool") == data.get("pool"))
    check("proto-config-json-roundtrip", json.loads(json.dumps(cfg)) == cfg)
    synth_pool = {"pool_address": "0x1111111111111111111111111111111111111111", "hook_address": "0x2222222222222222222222222222222222222222", "token0": "0x3333333333333333333333333333333333333333", "token1": "0x4444444444444444444444444444444444444444", "fee": 3000, "tick_spacing": 60, "pool_key": "synthetic-key"}
    before = json.loads(json.dumps(data))
    merged = tool.merge_fetched_pool(data, synth_pool)
    check("merge-original-unchanged", data == before, data)
    check("merge-pool-exact", merged.get("pool") == synth_pool, merged)
    check("merge-valid", tool.validate_pool_data(merged) == [], tool.validate_pool_data(merged))
    check("merge-ready", tool.HollowV4Hook(merged).is_ready() is True)
    check("merge-gate-allow", tool.gate_decision(merged)["decision"] == "allow")
    check("merge-json", json.loads(json.dumps(merged)) == merged)
    check("merge-unknown-field-refused", raises(lambda: tool.merge_fetched_pool(data, {"bogus": 1}), ValueError))
    check("merge-non-dict-refused", raises(lambda: tool.merge_fetched_pool(data, [1]), ValueError))
    synth = json.loads(json.dumps(data))
    synth["pool"] = dict(synth_pool)
    check("synth-valid", tool.validate_pool_data(synth) == [], tool.validate_pool_data(synth))
    check("synth-ready", tool.HollowV4Hook(synth).is_ready() is True)
    check("synth-readiness", tool.readiness_report(synth) == {"ready": True, "chain": "ethereum", "dex": "uniswap-v4", "problems": [], "problem_count": 0, "unknown_count": 0, "next_steps": []})
    check("synth-lifecycle-ready", tool.describe_lifecycle(synth)["steps"] == [{"step": s, "status": "ready:not-implemented", "estimator": "UNKNOWN - not implemented"} for s in ("before_swap", "quote", "swap", "after_swap")])
    check("synth-checklist-empty", tool.integration_checklist(synth) == [], tool.integration_checklist(synth))
    check("synth-gate-allow", tool.gate_decision(synth) == {"decision": "allow", "ready": True, "chain": "ethereum", "dex": "uniswap-v4", "problems": [], "blocked_steps": []}, tool.gate_decision(synth))
    check("synth-source-plan-empty", tool.source_plan(synth) == {"ready": True, "chain": "ethereum", "dex": "uniswap-v4", "ask_url": "https://github.com/KyberNetwork/kyberswap-dex-lib/issues/1897", "items": [], "item_count": 0}, tool.source_plan(synth))
    check("synth-export-summary", tool.export_summary(synth) == {"chain": "ethereum", "dex": "uniswap-v4", "ask_url": "https://github.com/KyberNetwork/kyberswap-dex-lib/issues/1897", "ready": True, "decision": "allow", "problems": [], "problem_count": 0, "unknown_count": 0, "blocked_steps": [], "source_items": 0, "pool_fields": synth_pool}, tool.export_summary(synth))
    check("synth-field-status-known", tool.field_status(synth) == [{"field": f, "status": "known"} for f in fields_req], tool.field_status(synth))
    check("synth-coverage", tool.coverage_report(synth) == {"ready": True, "chain": "ethereum", "dex": "uniswap-v4", "total": 7, "known_count": 7, "unknown_count": 0, "missing_count": 0, "invalid_count": 0, "coverage_ratio": 1.0, "fields": [{"field": f, "status": "known"} for f in fields_req]}, tool.coverage_report(synth))
    check("ready-quote-not-implemented", raises(lambda: tool.HollowV4Hook(synth).quote(), NotImplementedError))
    check("ready-config", tool.to_proto_config(synth).get("ready") is True)
    bad = json.loads(json.dumps(synth)); bad["pool"]["fee"] = 0; bad["pool"]["pool_address"] = "not-an-address"; bad["pool"]["token1"] = bad["pool"]["token0"]
    check("bad-format-exact", tool.validate_pool_data(bad) == ["pool.fee:invalid", "pool.pool_address:invalid-address", "pool.tokens:duplicate"], tool.validate_pool_data(bad))
    check("bad-field-status", tool.field_status(bad) == [{"field": "pool_address", "status": "invalid"}, {"field": "hook_address", "status": "known"}, {"field": "token0", "status": "known"}, {"field": "token1", "status": "known"}, {"field": "fee", "status": "invalid"}, {"field": "tick_spacing", "status": "known"}, {"field": "pool_key", "status": "known"}], tool.field_status(bad))
    bad2 = json.loads(json.dumps(synth)); bad2["pool"]["tick_spacing"] = -1; bad2["pool"]["pool_key"] = "  "
    check("bad-format-2", tool.validate_pool_data(bad2) == ["pool.pool_key:invalid", "pool.tick_spacing:invalid"], tool.validate_pool_data(bad2))
    miss = json.loads(json.dumps(synth)); del miss["pool"]["fee"]; miss["pool"]["hook_address"] = None
    check("missing-field-status", tool.field_status(miss) == [{"field": "pool_address", "status": "known"}, {"field": "hook_address", "status": "missing"}, {"field": "token0", "status": "known"}, {"field": "token1", "status": "known"}, {"field": "fee", "status": "missing"}, {"field": "tick_spacing", "status": "known"}, {"field": "pool_key", "status": "known"}], tool.field_status(miss))
    check("missing-coverage", (tool.coverage_report(miss)["missing_count"], tool.coverage_report(miss)["known_count"]) == (2, 5), tool.coverage_report(miss))
    readme_path = os.path.join(HERE, "README.md")
    check("readme-present", os.path.isfile(readme_path))
    rtext = open(readme_path, encoding="utf-8").read() if os.path.isfile(readme_path) else ""
    check("readme-untested", "Untested" in rtext and "python3 self_test.py" in rtext and "gate_decision" in rtext and "source_plan" in rtext and "fill_template" in rtext and "merge_fetched_pool" in rtext and "export_summary" in rtext and "field_status" in rtext and "coverage_report" in rtext)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if all(results) else "self-test: FAILED")
sys.exit(0 if all(results) else 1)
