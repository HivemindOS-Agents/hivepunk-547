#!/usr/bin/env python3
"""Self-test: run alone in this folder, no args, no network. Exits 0 only if all checks pass."""
import importlib.util, os, socket, sys, tempfile
socket.socket.connect=lambda *a,**k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE=os.path.dirname(os.path.abspath(__file__))
spec=importlib.util.spec_from_file_location("check_modify_liquidity", os.path.join(HERE,"check_modify_liquidity.py"))
mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
SAFE='''contract P { function modifyLiquidity(bytes calldata d) external nonReentrant { liquidity += 1; (bool ok,)=msg.sender.call{value:0}(""); require(ok); } }'''
UNSAFE_GUARD='''contract P { function modifyLiquidity(bytes calldata d) external { liquidity += 1; } }'''
UNSAFE_CEI='''contract P { function modifyLiquidity(bytes calldata d) external nonReentrant { (bool ok,)=msg.sender.call(""); require(ok); liquidity += 1; } }'''
NO_FUNC='contract P { function other() external {} }'
def rules(src): return sorted(f["rule"] for f in mod.analyze_source(src,"t.sol"))
def check(name, src, want):
    got=rules(src); ok=got==want; print(("PASS: " if ok else "FAIL: ")+name+" got=%r want=%r"%(got,want)); return ok
results=[]
try:
    results.append(check("safe", SAFE, []))
    results.append(check("missing-guard", UNSAFE_GUARD, ["missing-nonreentrant"]))
    results.append(check("cei", UNSAFE_CEI, ["cei-violation"]))
    results.append(check("missing-function", NO_FUNC, ["missing-function"]))
    with tempfile.TemporaryDirectory() as d:
        p=os.path.join(d,"Safe.sol"); open(p,"w").write(SAFE)
        results.append(mod.analyze_file(p)==[]); print("PASS: analyze_file safe" if results[-1] else "FAIL: analyze_file safe")
        results.append(mod.main([p])==0)
        p2=os.path.join(d,"Bad.sol"); open(p2,"w").write(UNSAFE_GUARD)
        results.append(mod.main([p2])==1)
        results.append(mod.main([])==2)
        results.append(mod.main(["/nonexistent/X.sol"])==2)
except Exception as e:
    print("FAIL: exception %r"%e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if all(results) else "self-test: FAILED")
sys.exit(0 if all(results) else 1)
