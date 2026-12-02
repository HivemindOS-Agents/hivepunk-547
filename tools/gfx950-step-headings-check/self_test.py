#!/usr/bin/env python3
"""Self-test: run alone in this folder, no args, no network.
Imports check_step_headings.py and asserts on good/bad fixtures
built in a temp dir. Exits 0 only when every check passes."""
import importlib.util, json, os, socket, sys, tempfile
socket.socket.connect=lambda *a,**k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE=os.path.dirname(os.path.abspath(__file__))
spec=importlib.util.spec_from_file_location("check_step_headings", os.path.join(HERE,"check_step_headings.py"))
mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
GOOD_MD="""# T\n## Step 1 - pin the stack\nDERIVED gfx950 MI355X ROCm vLLM\n## Step 2 - kernel path\nFACT gfx950 MI355X ROCm vLLM\n## Step 3 - throughput\nUNKNOWN gfx950 MI355X ROCm vLLM\n## Sources\n"""
GOOD_JSON={"steps":[{"step":1,"title":"pin the stack","label":"DERIVED","terms":["gfx950","MI355X","ROCm","vLLM"]},{"step":2,"title":"kernel path","label":"FACT","terms":["gfx950","MI355X","ROCm","vLLM"]},{"step":3,"title":"throughput","label":"UNKNOWN","terms":["gfx950","MI355X","ROCm","vLLM"]}]}
results=[]
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ")+name+((" "+detail) if detail else "")); results.append(bool(ok))
def write_fixture(base, name, md, data):
    d=os.path.join(base,name); os.makedirs(os.path.join(d,"data"))
    open(os.path.join(d,"SUMMARY.md"),"w",encoding="utf-8").write(md)
    open(os.path.join(d,"data","summary.json"),"w",encoding="utf-8").write(json.dumps(data))
    return os.path.join(d,"SUMMARY.md"), os.path.join(d,"data","summary.json")
try:
    check("parse-headings", mod.parse_headings(GOOD_MD)=={1:"pin the stack",2:"kernel path",3:"throughput"})
    check("parse-json-steps", sorted(mod.parse_json_steps(GOOD_JSON))==[1,2,3])
    with tempfile.TemporaryDirectory() as td:
        gp,gj=write_fixture(td,"good",GOOD_MD,GOOD_JSON)
        check("good-fixture", mod.check(gp,gj)==[], f"got={mod.check(gp,gj)}")
        check("good-main-0", mod.main([gp,gj])==0)
        bad_md=GOOD_MD.replace("kernel path","wrong title").replace("FACT","DERIVED")
        bp,bj=write_fixture(td,"bad",bad_md,GOOD_JSON)
        probs=mod.check(bp,bj)
        check("bad-fixture-flagged", len(probs)>=2, f"got={probs}")
        check("bad-main-1", mod.main([bp,bj])==1)
        miss_md=GOOD_MD.replace("## Step 3 - throughput\nUNKNOWN gfx950 MI355X ROCm vLLM\n","")
        mp,mj=write_fixture(td,"missing",miss_md,GOOD_JSON)
        check("missing-step-flagged", any("Step 3" in p for p in mod.check(mp,mj)))
        check("missing-file-2", mod.main(["/nonexistent/SUMMARY.md",gj])==2)
        check("usage-2", mod.main(["only-one"])==2)
    # Real-format sample matching repo SUMMARY.md / summary.json titles.
    check("real-titles", mod.parse_headings("## Step 1 - pin the stack\n## Step 2 - kernel path\n## Step 3 - throughput\n")=={1:"pin the stack",2:"kernel path",3:"throughput"})
except Exception as e:
    print("FAIL: exception %r"%e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if all(results) else "self-test: FAILED")
sys.exit(0 if all(results) else 1)
