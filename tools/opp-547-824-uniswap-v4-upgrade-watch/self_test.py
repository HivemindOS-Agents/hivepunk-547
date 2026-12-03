#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import importlib.util, json, os, socket, sys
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
EXPECTED_PROBLEMS = ["pool.fee:UNKNOWN", "pool.hook_address:UNKNOWN", "pool.pool_address:UNKNOWN", "pool.pool_key:UNKNOWN", "pool.tick_spacing:UNKNOWN", "pool.token0:UNKNOWN", "pool.token1:UNKNOWN"]
try:
    check("tool-loaded", all(hasattr(tool, n) for n in ("load_pool", "validate_pool_data", "readiness_report", "to_proto_config", "HollowV4Hook", "HollowHookNotReady")))
    path = os.path.join(HERE, "hollow_pool.json")
    check("pool-exists", os.path.isfile(path))
    data = tool.load_pool(path)
    check("pool-default", tool.load_pool() == data)
    check("pool-fields", data.get("chain") == "ethereum" and data.get("dex") == "uniswap-v4" and data.get("ask_url") == "https://github.com/KyberNetwork/kyberswap-dex-lib/issues/1897" and data.get("integration_target") == "kyberswap-dex-lib")
    check("validate-exact", tool.validate_pool_data(data) == EXPECTED_PROBLEMS, tool.validate_pool_data(data))
    check("validate-none", tool.validate_pool_data(None) == ["not-a-dict"])
    check("readiness-exact", tool.readiness_report(data) == {"ready": False, "chain": "ethereum", "dex": "uniswap-v4", "problems": EXPECTED_PROBLEMS, "problem_count": 7, "unknown_count": 7, "next_steps": ["resolve:" + p for p in EXPECTED_PROBLEMS]}, tool.readiness_report(data))
    check("readiness-none", tool.readiness_report(None) == {"ready": False, "chain": None, "dex": None, "problems": ["not-a-dict"], "problem_count": 1, "unknown_count": 0, "next_steps": ["resolve:not-a-dict"]}, tool.readiness_report(None))
    cfg = tool.to_proto_config(data)
    check("proto-exact", cfg == {"chain": "ethereum", "dex": "uniswap-v4", "proto_hook": "HollowV4Hook", "ready": False, "pool": data["pool"], "lifecycle": ["before_swap", "after_swap"], "estimator": "UNKNOWN - not implemented", "ask_url": data["ask_url"], "integration_target": "kyberswap-dex-lib", "problems": EXPECTED_PROBLEMS}, cfg)
    hook = tool.HollowV4Hook(data)
    check("hook-not-ready", hook.is_ready() is False)
    check("quote-refused", raises(lambda: hook.quote(), tool.HollowHookNotReady))
    check("swap-refused", raises(lambda: hook.swap(), tool.HollowHookNotReady))
    check("missing-file-raises", raises(lambda: tool.load_pool(os.path.join(HERE, "nope.json")), FileNotFoundError))
    rp = os.path.join(HERE, "README.md")
    check("readme-present", os.path.isfile(rp))
    rtext = open(rp, encoding="utf-8").read() if os.path.isfile(rp) else ""
    check("readme-untested", "Untested" in rtext and "python3 self_test.py" in rtext and "hollow_hook.py" in rtext and "hollow_pool.json" in rtext and "kyberswap-dex-lib" in rtext and "1897" in rtext)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if all(results) else "self-test: FAILED")
sys.exit(0 if all(results) else 1)
