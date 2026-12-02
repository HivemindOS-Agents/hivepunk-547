#!/usr/bin/env python3
"""Self-test for opp-547-824 / gfx950 summary folder. Run alone, no args/network.
Imports the tool's own code hollow_hook.py and runs it on hollow_pool.json,
plus validates data/summary.json. Exits 0 only when every check passes."""
import importlib.util, json, os, socket, sys
socket.socket.connect=lambda *a,**k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE=os.path.dirname(os.path.abspath(__file__))
results=[]
def check(name,ok,detail=""):
    print(("PASS: " if ok else "FAIL: ")+name+((" "+detail) if detail else "")); results.append(bool(ok))
try:
    spec=importlib.util.spec_from_file_location("hollow_hook", os.path.join(HERE,"hollow_hook.py"))
    mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    data=mod.load_pool()
    check("ask-link", data.get("ask")=="https://github.com/KyberNetwork/kyberswap-dex-lib/issues/1897")
    check("pool-fields", data.get("chain_id")==1 and data.get("dex")=="uniswap-v4" and data.get("hook_name")=="Hollow")
    check("pool-unknown-honest", all(str(v).startswith("UNKNOWN") for v in data.get("pool",{}).values()))
    est=mod.HollowHookEstimator(data)
    check("not-ready", est.is_ready() is False)
    try:
        est.quote("x"); check("quote-refuses", False, "no exception")
    except NotImplementedError as e:
        check("quote-refuses", "UNKNOWN" in str(e))
    check("json-roundtrip", json.loads(json.dumps(data))==data)
    # gfx950 summary data carried in this folder
    with open(os.path.join(HERE,"data","summary.json"),encoding="utf-8") as f: s=json.load(f)
    check("gfx-title", s.get("title")=="gfx950 / MI355X: vLLM on ROCm, three proposed steps")
    check("gfx-targets", s.get("hardware_target")=="MI355X" and s.get("llvm_target")=="gfx950" and s.get("runtime")=="ROCm" and s.get("serving_stack")=="vLLM")
    steps=s.get("steps",[])
    check("gfx-labels", [x.get("label") for x in steps]==["DERIVED","FACT","UNKNOWN"])
    check("gfx-terms", all(x.get("terms")==["gfx950","MI355X","ROCm","vLLM"] for x in steps))
    check("gfx-sources", "https://rocm.docs.amd.com/" in s.get("sources",[]))
except Exception as e:
    print("FAIL: exception %r"%e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if all(results) else "self-test: FAILED")
sys.exit(0 if all(results) else 1)
