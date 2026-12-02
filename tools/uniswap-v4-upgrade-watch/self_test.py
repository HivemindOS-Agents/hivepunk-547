#!/usr/bin/env python3
"""Self-test: run alone in this folder, no args, no network.
Imports hollow_hook.py, verifies pool data, refusal behaviour and
to_proto_config() mapping. Exits 0 only when every check passes."""
import importlib.util, json, os, socket, sys
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("hollow_hook", os.path.join(HERE, "hollow_hook.py"))
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ")+name+((" "+detail) if detail and not ok else "")); results.append(bool(ok))
try:
    data = mod.load_pool()
    check("ask-url", data.get("ask_url") == "https://github.com/KyberNetwork/kyberswap-dex-lib/issues/1897")
    check("chain-ethereum", data.get("chain") == "ethereum")
    check("dex-uniswap-v4", data.get("dex") == "uniswap-v4")
    check("pool-unknown-honest", all(str(v).startswith("UNKNOWN") for v in data.get("pool", {}).values()))
    check("json-roundtrip", json.loads(json.dumps(data)) == data)
    hook = mod.HollowV4Hook(data)
    check("not-ready", hook.is_ready() is False)
    for name in ("quote", "swap", "before_swap", "after_swap"):
        try:
            getattr(hook, name)(); check(name+"-refuses", False)
        except mod.HollowHookNotReady:
            check(name+"-refuses", True)
        except Exception as e:
            check(name+"-refuses", False, repr(e))
    cfg = mod.to_proto_config(data)
    check("proto-config-chain", cfg.get("chain") == "ethereum")
    check("proto-config-dex", cfg.get("dex") == "uniswap-v4")
    check("proto-config-ready-false", cfg.get("ready") is False)
    check("proto-config-preserves-unknown", cfg.get("pool") == data.get("pool"))
    check("proto-config-lifecycle", cfg.get("lifecycle") == ["before_swap", "after_swap"])
    check("proto-config-estimator-unknown", str(cfg.get("estimator", "")).startswith("UNKNOWN"))
    check("proto-config-target", cfg.get("integration_target") == "kyberswap-dex-lib")
    check("proto-config-json-roundtrip", json.loads(json.dumps(cfg)) == cfg)
    ready_data = json.loads(json.dumps(data))
    for k in ready_data["pool"]:
        ready_data["pool"][k] = "0x123"
    ready_hook = mod.HollowV4Hook(ready_data)
    check("ready-when-known", ready_hook.is_ready() is True)
    check("ready-config", mod.to_proto_config(ready_data).get("ready") is True)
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
