#!/usr/bin/env python3
"""Self-test: run alone, no args, no network. Imports tool code."""
import hashlib, importlib.util, json, os, socket, sys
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
    names = ("load_pool","validate_pool_data","readiness_report","to_proto_config","describe_lifecycle","integration_checklist","gate_decision","source_plan","fill_template","merge_fetched_pool","export_summary","field_status","coverage_report","fingerprint","markdown_summary","next_action","blocking_fields","HollowV4Hook")
    check("tool-module-loaded", all(hasattr(tool, n) for n in names))
    path = os.path.join(HERE, "hollow_pool.json")
    check("pool-exists", os.path.isfile(path))
    data = tool.load_pool(path)
    check("pool-chain-dex-ask", data.get("opportunity")=="opp-547-39" and data.get("chain")=="ethereum" and data.get("dex")=="uniswap-v4" and data.get("ask_url")=="https://github.com/KyberNetwork/kyberswap-dex-lib/issues/1897", data)
    exp = ["pool.fee:UNKNOWN","pool.hook_address:UNKNOWN","pool.pool_address:UNKNOWN","pool.pool_key:UNKNOWN","pool.tick_spacing:UNKNOWN","pool.token0:UNKNOWN","pool.token1:UNKNOWN"]
    check("validate-exact", tool.validate_pool_data(data)==exp, tool.validate_pool_data(data))
    check("validate-none", tool.validate_pool_data(None)==["not-a-dict"])
    hook = tool.HollowV4Hook(data)
    check("hook-not-ready", hook.is_ready() is False)
    check("quote-refused", raises(lambda: hook.quote(), tool.HollowHookNotReady))
    check("swap-refused", raises(lambda: hook.swap(), tool.HollowHookNotReady))
    check("before-swap-refused", raises(lambda: hook.before_swap(), tool.HollowHookNotReady))
    check("readiness-exact", tool.readiness_report(data)=={"ready":False,"chain":"ethereum","dex":"uniswap-v4","problems":exp,"problem_count":7,"unknown_count":7,"next_steps":["resolve:"+p for p in exp]}, tool.readiness_report(data))
    check("lifecycle-blocked", tool.describe_lifecycle(data)=={"ready":False,"chain":"ethereum","dex":"uniswap-v4","problems":exp,"steps":[{"step":s,"status":"blocked:pool.fee:UNKNOWN","estimator":"UNKNOWN - not fetched"} for s in ("before_swap","quote","swap","after_swap")]}, tool.describe_lifecycle(data))
    check("checklist-exact", tool.integration_checklist(data)==[{"problem":p,"action":"source:"+p,"blocks":["before_swap","quote","swap","after_swap"]} for p in exp])
    check("gate-block-exact", tool.gate_decision(data)=={"decision":"block","ready":False,"chain":"ethereum","dex":"uniswap-v4","problems":exp,"blocked_steps":["before_swap","quote","swap","after_swap"]})
    plan = tool.source_plan(data)
    check("source-plan-exact", plan=={"ready":False,"chain":"ethereum","dex":"uniswap-v4","ask_url":"https://github.com/KyberNetwork/kyberswap-dex-lib/issues/1897","items":[{"field":p.split(":",1)[0],"problem":p,"action":"fetch:"+p.split(":",1)[0]+"-from-ask","source":"https://github.com/KyberNetwork/kyberswap-dex-lib/issues/1897"} for p in exp],"item_count":7}, plan)
    fields_req = ("pool_address","hook_address","token0","token1","fee","tick_spacing","pool_key")
    check("fill-template-exact", tool.fill_template(data)=={"chain":"ethereum","dex":"uniswap-v4","ask_url":"https://github.com/KyberNetwork/kyberswap-dex-lib/issues/1897","pool":{f:"UNKNOWN - not fetched" for f in fields_req}})
    check("export-summary-exact", tool.export_summary(data)=={"chain":"ethereum","dex":"uniswap-v4","ask_url":"https://github.com/KyberNetwork/kyberswap-dex-lib/issues/1897","ready":False,"decision":"block","problems":exp,"problem_count":7,"unknown_count":7,"blocked_steps":["before_swap","quote","swap","after_swap"],"source_items":7,"pool_fields":{f:"UNKNOWN - not fetched" for f in fields_req}}, tool.export_summary(data))
    check("field-status-exact", tool.field_status(data)==[{"field":f,"status":"unknown"} for f in fields_req], tool.field_status(data))
    check("coverage-exact", tool.coverage_report(data)=={"ready":False,"chain":"ethereum","dex":"uniswap-v4","total":7,"known_count":0,"unknown_count":7,"missing_count":0,"invalid_count":0,"coverage_ratio":0.0,"fields":[{"field":f,"status":"unknown"} for f in fields_req]}, tool.coverage_report(data))
    cfg = tool.to_proto_config(data)
    check("proto-config", cfg.get("ready") is False and cfg.get("problems")==exp and cfg.get("pool")==data.get("pool") and json.loads(json.dumps(cfg))==cfg, cfg)
    def canon(d):
        return {"chain":d.get("chain"),"dex":d.get("dex"),"ask_url":d.get("ask_url"),"pool":d.get("pool")}
    def exp_fp(d):
        t = json.dumps(canon(d), sort_keys=True, separators=(",",":"), ensure_ascii=True)
        return hashlib.sha256(t.encode("utf-8")).hexdigest()
    before = json.loads(json.dumps(data))
    fp = tool.fingerprint(data)
    check("fingerprint-exact", fp==exp_fp(data) and len(fp)==64, fp)
    check("fingerprint-stable", tool.fingerprint(data)==fp and tool.fingerprint(json.loads(json.dumps(data)))==fp)
    check("fingerprint-no-mutate", data==before, data)
    def exp_md(d):
        probs = tool.validate_pool_data(d); ready = not probs
        lines = ["## Hollow Uniswap v4 pool","","- chain: "+str(d.get("chain")),"- dex: "+str(d.get("dex")),"- ask_url: "+str(d.get("ask_url")),"- ready: "+("true" if ready else "false"),"- decision: "+("allow" if ready else "block"),"- problems: "+str(len(probs)),"- fingerprint: "+exp_fp(d),"","Problems:" if probs else "Problems: none."] + ["- "+p for p in probs] + ["","No quote, swap or on-chain state is claimed."]
        return "\n".join(lines)+"\n"
    md = tool.markdown_summary(data)
    check("markdown-exact", md==exp_md(data), repr(md))
    check("markdown-no-mutate", data==before, data)
    check("next-action-block-exact", tool.next_action(data)=={"ready":False,"action":"source:pool.fee:UNKNOWN","problem":"pool.fee:UNKNOWN"}, tool.next_action(data))
    check("next-action-no-mutate", data==before, data)
    check("blocking-fields-shipped-exact", tool.blocking_fields(data)==list(fields_req), tool.blocking_fields(data))
    check("blocking-fields-no-mutate", data==before, data)
    synth_pool = {"pool_address":"0x1111111111111111111111111111111111111111","hook_address":"0x2222222222222222222222222222222222222222","token0":"0x3333333333333333333333333333333333333333","token1":"0x4444444444444444444444444444444444444444","fee":3000,"tick_spacing":60,"pool_key":"synthetic-key"}
    merged = tool.merge_fetched_pool(data, synth_pool)
    check("merge-original-unchanged", data==before)
    check("merge-pool-exact", merged.get("pool")==synth_pool and tool.validate_pool_data(merged)==[] and tool.HollowV4Hook(merged).is_ready() is True)
    check("merge-unknown-refused", raises(lambda: tool.merge_fetched_pool(data, {"bogus":1}), ValueError))
    check("merge-non-dict-refused", raises(lambda: tool.merge_fetched_pool(data, [1]), ValueError))
    synth = json.loads(json.dumps(data)); synth["pool"]=dict(synth_pool)
    check("synth-valid-ready", tool.validate_pool_data(synth)==[] and tool.HollowV4Hook(synth).is_ready() is True)
    check("synth-gate-allow", tool.gate_decision(synth)=={"decision":"allow","ready":True,"chain":"ethereum","dex":"uniswap-v4","problems":[],"blocked_steps":[]})
    check("synth-source-plan-empty", tool.source_plan(synth)["item_count"]==0 and tool.integration_checklist(synth)==[])
    check("synth-field-coverage", tool.field_status(synth)==[{"field":f,"status":"known"} for f in fields_req] and tool.coverage_report(synth)["coverage_ratio"]==1.0)
    check("synth-fingerprint-exact", tool.fingerprint(synth)==exp_fp(synth) and tool.fingerprint(synth)!=fp)
    check("synth-markdown-exact", tool.markdown_summary(synth)==exp_md(synth), repr(tool.markdown_summary(synth)))
    check("synth-next-action", tool.next_action(synth)=={"ready":True,"action":"implement-estimator","problem":None}, tool.next_action(synth))
    check("synth-blocking-fields", tool.blocking_fields(synth)==[], tool.blocking_fields(synth))
    check("ready-quote-not-implemented", raises(lambda: tool.HollowV4Hook(synth).quote(), NotImplementedError))
    bad = json.loads(json.dumps(synth)); bad["pool"]["fee"]=0; bad["pool"]["pool_address"]="not-an-address"; bad["pool"]["token1"]=bad["pool"]["token0"]
    check("bad-format-exact", tool.validate_pool_data(bad)==["pool.fee:invalid","pool.pool_address:invalid-address","pool.tokens:duplicate"], tool.validate_pool_data(bad))
    check("bad-field-status", tool.field_status(bad)==[{"field":"pool_address","status":"invalid"},{"field":"hook_address","status":"known"},{"field":"token0","status":"known"},{"field":"token1","status":"known"},{"field":"fee","status":"invalid"},{"field":"tick_spacing","status":"known"},{"field":"pool_key","status":"known"}], tool.field_status(bad))
    check("bad-next-action", tool.next_action(bad)=={"ready":False,"action":"source:pool.fee:invalid","problem":"pool.fee:invalid"}, tool.next_action(bad))
    check("bad-blocking-fields", tool.blocking_fields(bad)==["pool_address","fee"], tool.blocking_fields(bad))
    miss = json.loads(json.dumps(synth)); del miss["pool"]["fee"]; miss["pool"]["hook_address"]=None
    check("missing-status-coverage", tool.field_status(miss)[1]=={"field":"hook_address","status":"missing"} and (tool.coverage_report(miss)["missing_count"], tool.coverage_report(miss)["known_count"])==(2,5))
    check("missing-blocking-fields", tool.blocking_fields(miss)==["hook_address","fee"], tool.blocking_fields(miss))
    rp = os.path.join(HERE, "README.md")
    check("readme-present", os.path.isfile(rp))
    rtext = open(rp, encoding="utf-8").read() if os.path.isfile(rp) else ""
    check("readme-untested", "Untested" in rtext and "python3 self_test.py" in rtext and "gate_decision" in rtext and "source_plan" in rtext and "fill_template" in rtext and "merge_fetched_pool" in rtext and "export_summary" in rtext and "field_status" in rtext and "coverage_report" in rtext and "fingerprint" in rtext and "markdown_summary" in rtext and "next_action" in rtext and "blocking_fields" in rtext)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if all(results) else "self-test: FAILED")
sys.exit(0 if all(results) else 1)
