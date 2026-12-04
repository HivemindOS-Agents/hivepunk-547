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
ADDR = "0x" + "a"*40
ADDR2 = "0x" + "b"*40
ADDR3 = "0x" + "c"*40
ADDR4 = "0x" + "d"*40
KNOWN = {"opportunity":"opp-547-39","chain":"ethereum","dex":"uniswap-v4","ask_url":tool.EXPECTED_ASK,"integration_target":"kyberswap-dex-lib","pool":{"pool_address":ADDR,"hook_address":ADDR2,"token0":ADDR3,"token1":ADDR4,"fee":3000,"tick_spacing":60,"pool_key":"key"}}
try:
    data = tool.load_pool()
    check("load-chain", data["chain"]=="ethereum")
    check("load-dex", data["dex"]=="uniswap-v4")
    r = tool.readiness_report(data)
    check("not-ready", r["ready"] is False)
    check("problem-count-7", r["problem_count"]==7, r)
    check("unknown-count-7", r["unknown_count"]==7, r)
    check("blocking-fields", tool.blocking_fields(data)==list(tool.REQUIRED_POOL_FIELDS), tool.blocking_fields(data))
    check("gate-block", tool.gate_decision(data)["decision"]=="block")
    check("field-status-unknown", tool.field_status(data)=={f:"unknown" for f in tool.REQUIRED_POOL_FIELDS}, tool.field_status(data))
    cov = tool.coverage_report(data)
    check("coverage-unknown", cov=={"known":0,"unknown":7,"missing":0,"invalid":0,"total":7,"ratio":0}, cov)
    check("next-action", tool.next_action(data)=="source:"+r["problems"][0], tool.next_action(data))
    check("lifecycle", tool.describe_lifecycle()==[{"step":"before_swap","action":"validate pool ready, else refuse"},{"step":"after_swap","action":"record deterministic summary, no invented quote"}], tool.describe_lifecycle())
    check("checklist", tool.integration_checklist(data)==["fetch:"+f+"-from-ask" for f in tool.REQUIRED_POOL_FIELDS])
    check("source-plan", tool.source_plan(data)[0]=={"field":"pool_address","action":"fetch:pool_address-from-ask","source":tool.EXPECTED_ASK} and len(tool.source_plan(data))==7)
    check("fill-template", tool.fill_template(data)=={f:"UNKNOWN - not fetched" for f in tool.REQUIRED_POOL_FIELDS})
    exp_fp = hashlib.sha256(json.dumps(data,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    check("fingerprint", tool.fingerprint(data)==exp_fp)
    check("markdown", tool.markdown_summary(data).startswith("# Hollow Uniswap v4 hook draft") and "Fingerprint: "+exp_fp in tool.markdown_summary(data))
    check("proto-config-ready-false", tool.to_proto_config(data)["ready"] is False and tool.to_proto_config(data)["lifecycle"]==["before_swap","after_swap"])
    exp = tool.export_summary(data)
    check("export-summary", exp["ready"] is False and exp["decision"]=="block" and exp["blocked"]==list(tool.REQUIRED_POOL_FIELDS) and len(exp["source_items"])==7 and exp["pool_fields"]==tool.fill_template(data), exp)
    hook = tool.HollowV4Hook(data)
    try:
        hook.quote(); check("hook-refuses", False)
    except tool.HollowHookNotReady:
        check("hook-refuses", True)
    # synthetic known
    check("known-valid", tool.validate_pool_data(KNOWN)==[], tool.validate_pool_data(KNOWN))
    check("known-ready", tool.readiness_report(KNOWN)["ready"] is True)
    check("known-gate-allow", tool.gate_decision(KNOWN)["decision"]=="allow")
    check("known-coverage", tool.coverage_report(KNOWN)["ratio"]==1 and tool.coverage_report(KNOWN)["known"]==7)
    check("known-next-action", tool.next_action(KNOWN)=="implement-estimator")
    check("known-checklist", tool.integration_checklist(KNOWN)==["implement-estimator"])
    check("known-blocking-empty", tool.blocking_fields(KNOWN)==[])
    # missing
    missing = copy.deepcopy(KNOWN); del missing["pool"]["fee"]
    check("missing-status", tool.field_status(missing)["fee"]=="missing")
    check("missing-coverage", tool.coverage_report(missing)["missing"]==1)
    check("missing-blocking", tool.blocking_fields(missing)==["fee"])
    check("missing-file-raises", tool.validate_pool_data({"chain":"ethereum","dex":"uniswap-v4","ask_url":"x"})==["pool:missing"])
    # invalid
    bad = copy.deepcopy(KNOWN); bad["pool"]["pool_address"]="bad"; bad["pool"]["fee"]=-1; bad["pool"]["token1"]=bad["pool"]["token0"]
    check("bad-blocking-fields", set(tool.blocking_fields(bad))=={"pool_address","fee","token1"}, tool.blocking_fields(bad))
    check("bad-status", tool.field_status(bad)["pool_address"]=="invalid")
    # merge
    fetched = {"pool_address":ADDR}
    merged = tool.merge_fetched_pool(data, fetched)
    check("merge-only", merged["pool"]["pool_address"]==ADDR and data["pool"]["pool_address"].startswith("UNKNOWN") and merged is not data)
    try:
        tool.merge_fetched_pool(data, {"nope":1}); check("merge-unknown-raises", False)
    except ValueError:
        check("merge-unknown-raises", True)
    readme = open(os.path.join(HERE,"README.md"),encoding="utf-8").read() if os.path.isfile(os.path.join(HERE,"README.md")) else ""
    check("readme-present", bool(readme))
    check("readme-untested", "Untested" in readme and "Could not confirm" in readme, readme[:80])
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if all(results) else "self-test: FAILED")
sys.exit(0 if all(results) else 1)
