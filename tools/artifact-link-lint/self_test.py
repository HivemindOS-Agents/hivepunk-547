#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import csv, importlib.util, io, json, os, re, shutil, socket, subprocess, sys, tempfile
socket.socket.connect=lambda *a,**k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE=os.path.dirname(os.path.abspath(__file__))
spec=importlib.util.spec_from_file_location("artifact_link_lint",os.path.join(HERE,"artifact_link_lint.py"))
tool=importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT=os.path.join(HERE,"artifact_link_lint.py")
results=[]
def check(name,ok,detail=""):
    print(("PASS: " if ok else "FAIL: ")+name+((" "+str(detail)) if detail and not ok else "")); results.append(bool(ok))
def run(args): return subprocess.run([sys.executable,SCRIPT]+args,capture_output=True,text=True,timeout=30,cwd=HERE)
FILES={"a.md":"[ok](b.txt) [miss](no.md) [ext](https://example.com/x) [anch](#top) [mail](mailto:a@b.c)\n![img](pic.png) [dir](sub) [frag](b.txt#s) [q](b.txt?v=1) [up](../too-far.md)\n","b.txt":"hi\n","sub/c.md":"[back](../b.txt) [self](c.md)\n"}
try:
    ex=tool.extract_links(FILES["a.md"],"a.md")
    check("extract-count",len(ex)==10,ex)
    check("extract-first",ex[0]=={"file":"a.md","line":1,"text":"ok","target":"b.txt"},ex[0])
    check("extract-image",{"file":"a.md","line":2,"text":"img","target":"pic.png"} in ex,ex)
    check("extract-empty",tool.extract_links("","a.md")==[] and tool.extract_links("no links\n","a.md")==[])
    have=set(FILES)|{"pic.png"}|tool.derived_dirs(set(FILES)|{"pic.png"})
    check("classify-ok",tool.classify_link("b.txt","a.md",have)=="ok")
    check("classify-missing",tool.classify_link("no.md","a.md",have)=="missing")
    check("classify-external",tool.classify_link("https://example.com/x","a.md",have)=="external" and tool.classify_link("mailto:a@b.c","a.md",have)=="external" and tool.classify_link("//example.com/x","a.md",have)=="external")
    check("classify-anchor",tool.classify_link("#top","a.md",have)=="anchor" and tool.classify_link("","a.md",have)=="anchor")
    check("classify-fragment-query",tool.classify_link("b.txt#s","a.md",have)=="ok" and tool.classify_link("b.txt?v=1","a.md",have)=="ok")
    check("classify-dir-asset",tool.classify_link("sub","a.md",have)=="ok" and tool.classify_link("pic.png","a.md",have)=="ok")
    check("classify-relative-up",tool.classify_link("../b.txt","sub/c.md",have)=="ok" and tool.classify_link("../too-far.md","a.md",have)=="missing")
    check("classify-encoded",tool.classify_link("my%20file.txt","a.md",have|{"my file.txt"})=="ok")
    rows=tool.lint_files(FILES,have)
    check("lint-statuses",[r["status"] for r in rows]==["ok","missing","external","anchor","external","ok","ok","ok","ok","missing","ok","ok"],rows)
    check("lint-sorted",[(r["file"],r["line"]) for r in rows]==sorted((r["file"],r["line"]) for r in rows))
    check("lint-default-existing",tool.lint_files({"a.md":"[x](b.txt)\n","b.txt":""})[0]["status"]=="ok")
    check("lint-empty",tool.lint_files({})==[])
    check("format",tool.format_row(rows[0])=="a.md:1 ok b.txt ok")
    rep=tool.build_json_report(rows,3)
    check("json-fields",rep["tool"]=="artifact-link-lint" and rep["valid"] is False and rep["file_count"]==3 and rep["link_count"]==12 and rep["missing_count"]==2,rep)
    check("json-roundtrip",json.loads(json.dumps(rep))==rep)
    check("json-valid",tool.build_json_report([],0)["valid"] is True)
    parsed=list(csv.reader(io.StringIO(tool.build_csv_report(rows))))
    check("csv-header",parsed[0]==["file","line","text","target","status"],parsed[:1])
    check("csv-count-row",len(parsed)==len(rows)+1 and parsed[1]==["a.md","1","ok","b.txt","ok"],parsed[:2])
    check("csv-empty",list(csv.reader(io.StringIO(tool.build_csv_report([]))))==[["file","line","text","target","status"]])
    readme=open(os.path.join(HERE,"README.md"),encoding="utf-8").read()
    help_out=run(["--help"]).stdout
    documented=set(re.findall(r"--[a-z][a-z-]*",readme))-{"--help"}
    real_flags={"--root","--json","--csv"}
    ok_usage=documented==real_flags and all(f in help_out for f in real_flags) and "python3 artifact_link_lint.py --root" in readme and "python3 self_test.py" in readme
    check("readme-usage-untested",ok_usage and "## Untested / Could not confirm" in readme and "Could not confirm" in readme,(documented,help_out[:200]))
    tmp=tempfile.mkdtemp(prefix="all-test-",dir=HERE)
    try:
        open(os.path.join(tmp,"doc.md"),"w",encoding="utf-8").write("[ok](ok.txt) [ext](https://example.com) [anch](#x) ![i](pic.png)\n")
        open(os.path.join(tmp,"ok.txt"),"w",encoding="utf-8").write("hi\n")
        open(os.path.join(tmp,"pic.png"),"wb").write(b"x")
        open(os.path.join(tmp,"skip.log"),"w",encoding="utf-8").write("[bad](nope.md)\n")
        p1=run(["--root",tmp])
        check("cli-exit-0",p1.returncode==0 and "doc.md:1 ok ok.txt ok" in p1.stdout and "doc.md:1 external https://example.com ext" in p1.stdout and "skip.log" not in p1.stdout,(p1.returncode,p1.stdout,p1.stderr))
        p2=run(["--root",tmp,"--json"])
        parsed2=json.loads(p2.stdout) if p2.stdout.strip() else {}
        check("cli-json",p2.returncode==0 and parsed2.get("link_count")==4 and parsed2.get("file_count")==2 and parsed2.get("missing_count")==0,(p2.returncode,p2.stdout[:300]))
        p3=run(["--root",tmp,"--csv"])
        check("cli-csv",p3.returncode==0 and p3.stdout.splitlines()[0]=="file,line,text,target,status" and "doc.md,1,ok,ok.txt,ok" in p3.stdout,(p3.returncode,p3.stdout[:300]))
        open(os.path.join(tmp,"doc.md"),"w",encoding="utf-8").write("[bad](nope.md)\n")
        p4=run(["--root",tmp])
        check("cli-exit-1-missing",p4.returncode==1 and "missing nope.md bad" in p4.stdout,(p4.returncode,p4.stdout))
        p5=run(["--root",tmp,"--json"])
        parsed5=json.loads(p5.stdout) if p5.stdout.strip() else {}
        check("cli-json-missing",p5.returncode==1 and parsed5.get("valid") is False and parsed5.get("missing_count")==1,(p5.returncode,p5.stdout[:300]))
    finally: shutil.rmtree(tmp,ignore_errors=True)
except Exception as e:
    print("FAIL: exception %r"%e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
