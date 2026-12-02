#!/usr/bin/env python3
"""Self-test for opp-547-38-gfx950-mi355x-summary. Run alone in folder, no args/network."""
import json, os, socket, sys
socket.socket.connect=lambda *a,**k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE=os.path.dirname(os.path.abspath(__file__))
results=[]
def check(name,ok,detail=""):
    print(("PASS: " if ok else "FAIL: ")+name+((" "+detail) if detail else "")); results.append(bool(ok))
try:
    path=os.path.join(HERE,"data","summary.json")
    with open(path,encoding="utf-8") as f: data=json.load(f)
    check("title", data.get("title")=="gfx950 / MI355X: vLLM on ROCm, three proposed steps")
    check("targets", data.get("hardware_target")=="MI355X" and data.get("llvm_target")=="gfx950" and data.get("runtime")=="ROCm" and data.get("serving_stack")=="vLLM")
    steps=data.get("steps",[])
    check("three-steps", [s.get("step") for s in steps]==[1,2,3])
    check("labels", [s.get("label") for s in steps]==["DERIVED","FACT","UNKNOWN"], str([s.get("label") for s in steps]))
    check("terms", all(s.get("terms")==["gfx950","MI355X","ROCm","vLLM"] for s in steps))
    check("sources", "https://rocm.docs.amd.com/" in data.get("sources",[]) and "https://docs.vllm.ai/en/latest/installation/gpu.html" in data.get("sources",[]))
    check("json-roundtrip", json.loads(json.dumps(data))==data)
    with open(os.path.join(HERE,"README.md"),encoding="utf-8") as f: readme=f.read()
    check("readme-terms", all(t in readme for t in ["gfx950","MI355X","ROCm","vLLM","UNKNOWN"]))
    with open(os.path.join(HERE,"SUMMARY.md"),encoding="utf-8") as f: summ=f.read()
    check("summary-labels", all(x in summ for x in ["DERIVED","FACT","UNKNOWN","## Step 3"]))
except Exception as e:
    print("FAIL: exception %r"%e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if all(results) else "self-test: FAILED")
sys.exit(0 if all(results) else 1)
