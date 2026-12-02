#!/usr/bin/env python3
"""Self-test for opp-547-39-hollow-uniswap-v4. Run alone in folder, no args/network."""
import json, os, socket, sys
socket.socket.connect=lambda *a,**k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE=os.path.dirname(os.path.abspath(__file__))
results=[]
def check(name,ok,detail=""):
    print(("PASS: " if ok else "FAIL: ")+name+((" "+detail) if detail else "")); results.append(bool(ok))
try:
    import hollow_hook
    data=hollow_hook.load_pool()
    req=["opportunity","ask","chain","chain_id","dex","hook_name","hook_type","pool","sources"]
    check("top-fields", all(k in data for k in req), str(sorted(data.keys())))
    check("chain-ethereum", data.get("chain")=="Ethereum" and data.get("chain_id")==1)
    check("dex-hook", data.get("dex")=="uniswap-v4" and data.get("hook_name")=="Hollow" and data.get("hook_type")=="ProtoHook")
    check("ask-link", "kyberswap-dex-lib/issues/1897" in data.get("ask",""))
    pool=data.get("pool",{})
    check("pool-fields", all(k in pool for k in ["pool_manager","pool_key_fee","pool_key_hooks","hook_address","pool_id"]))
    check("pool-unknown-honest", all(str(v).startswith("UNKNOWN") for v in pool.values()))
    check("not-ready", hollow_hook.HollowHookEstimator(data).is_ready() is False)
    try:
        hollow_hook.HollowHookEstimator(data).quote(); check("quote-refuses",False)
    except NotImplementedError:
        check("quote-refuses",True)
    check("json-roundtrip", json.loads(json.dumps(data))==data)
except Exception as e:
    print("FAIL: exception %r"%e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if all(results) else "self-test: FAILED")
sys.exit(0 if all(results) else 1)
