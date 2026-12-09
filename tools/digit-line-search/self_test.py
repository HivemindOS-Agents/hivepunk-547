#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import csv, importlib.util, io, json, os, re, shutil, socket, subprocess, sys, tempfile
socket.socket.connect=lambda *a,**k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE=os.path.dirname(os.path.abspath(__file__))
spec=importlib.util.spec_from_file_location("digit_line_search",os.path.join(HERE,"digit_line_search.py"))
tool=importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT=os.path.join(HERE,"digit_line_search.py")
results=[]
def check(name,ok,detail=""):
    print(("PASS: " if ok else "FAIL: ")+name+((" "+str(detail)) if detail and not ok else "")); results.append(bool(ok))
def run(args): return subprocess.run([sys.executable,SCRIPT]+args,capture_output=True,text=True,timeout=30,cwd=HERE)
FILES={"a.md":"Cat1.\nxyz\n  123  \n\nHELLO22\n","b.txt":"Up3\n"}
try:
    rows=tool.build_index(FILES,1,2)
    check("bounds-rows",rows==[{"file":"a.md","line":1,"column":1,"text":"Cat1.","count":1,"digits":"1"},{"file":"a.md","line":5,"column":1,"text":"HELLO22","count":2,"digits":"2;2"},{"file":"b.txt","line":1,"column":1,"text":"Up3","count":1,"digits":"3"}],rows)
    check("min-only",[r["line"] for r in tool.search_text(FILES["a.md"],"a.md",min_count=3)]==[3])
    check("exact-count",[r["line"] for r in tool.search_text(FILES["a.md"],"a.md",3,3)]==[3])
    check("default-min-0",len(tool.search_text(FILES["a.md"],"a.md"))==4)
    check("zero-min-includes-digitfree",len(tool.search_text(FILES["a.md"],"a.md",0,0))==1)
    check("blank-excluded",tool.search_text("\n\n  \n","a.md",0,None)==[] and tool.build_index({"a.md":""})==[])
    check("indented-stripped",tool.search_text("   123  \t\n","a.md")==[{"file":"a.md","line":1,"column":1,"text":"123","count":3,"digits":"1;2;3"}])
    check("letters-not-counted",tool.search_text("xyz\n","a.md",0,0)[0]["count"]==0)
    check("digits-joined",tool.search_text(FILES["a.md"],"a.md",2,2)[0]["digits"]=="2;2")
    check("inverted-bounds-empty",tool.search_text("HELLO22\n","a.md",3,1)==[] and tool.build_index(FILES,3,1)==[])
    check("none-in-range",tool.build_index(FILES,100,None)==[])
    check("sorted",[(r["file"],r["line"],r["column"]) for r in tool.build_index(FILES,0,None)]==sorted((r["file"],r["line"],r["column"]) for r in tool.build_index(FILES,0,None)))
    check("format",tool.format_row({"file":"a.md","line":1,"column":1,"text":"Cat1.","count":1,"digits":"1"})=="a.md:1:1 count=1 1 Cat1.")
    rep=tool.build_json_report(rows,2,1,2)
    check("json-fields",rep["tool"]=="digit-line-search" and rep["min_count"]==1 and rep["max_count"]==2 and rep["valid"] is True and rep["file_count"]==2 and rep["match_count"]==3,rep)
    check("json-roundtrip",json.loads(json.dumps(rep))==rep)
    check("json-null-max",tool.build_json_report([],0)["max_count"] is None and tool.build_json_report([],0)["min_count"]==0)
    parsed=list(csv.reader(io.StringIO(tool.build_csv_report(rows))))
    check("csv-header",parsed[0]==["file","line","column","text","count","digits"],parsed[:1])
    check("csv-count",len(parsed)==len(rows)+1 and parsed[1]==["a.md","1","1","Cat1.","1","1"],parsed)
    check("csv-empty",list(csv.reader(io.StringIO(tool.build_csv_report([]))))==[["file","line","column","text","count","digits"]])
    readme=open(os.path.join(HERE,"README.md"),encoding="utf-8").read()
    help_out=run(["--help"]).stdout
    documented=set(re.findall(r"--[a-z][a-z-]*",readme))-{"--help"}
    real_flags={"--root","--min-count","--max-count","--json","--csv"}
    ok_usage=documented==real_flags and all(f in help_out for f in real_flags) and "python3 digit_line_search.py --root" in readme and "python3 self_test.py" in readme
    check("readme-usage-untested",ok_usage and "## Untested" in readme and "Could not confirm" in readme,(documented,help_out[:200]))
    tmp=tempfile.mkdtemp(prefix="dls-test-",dir=HERE)
    try:
        open(os.path.join(tmp,"doc.md"),"w",encoding="utf-8").write(FILES["a.md"])
        open(os.path.join(tmp,"skip.log"),"w",encoding="utf-8").write("HELLO22\n")
        p1=run(["--root",tmp,"--min-count","1","--max-count","3"])
        check("cli-exit-0",p1.returncode==0 and "doc.md:1:1 count=1 1 Cat1." in p1.stdout and "doc.md:3:1 count=3 1;2;3 123" in p1.stdout and "doc.md:5:1 count=2 2;2 HELLO22" in p1.stdout and "skip.log" not in p1.stdout,(p1.returncode,p1.stdout,p1.stderr))
        p2=run(["--root",tmp,"--min-count","1","--max-count","3","--json"])
        parsed2=json.loads(p2.stdout) if p2.stdout.strip() else {}
        check("cli-json",p2.returncode==0 and parsed2.get("match_count")==3 and parsed2.get("file_count")==1 and parsed2.get("min_count")==1 and parsed2.get("max_count")==3,(p2.returncode,p2.stdout[:300]))
        p3=run(["--root",tmp,"--min-count","1","--max-count","3","--csv"])
        check("cli-csv",p3.returncode==0 and p3.stdout.splitlines()[0]=="file,line,column,text,count,digits" and "doc.md,1,1,Cat1.,1,1" in p3.stdout,(p3.returncode,p3.stdout[:300]))
        p4=run(["--root",tmp,"--min-count","100"])
        check("cli-exit-1-none",p4.returncode==1 and p4.stdout.strip()=="No matches.",(p4.returncode,p4.stdout))
    finally: shutil.rmtree(tmp,ignore_errors=True)
except Exception as e:
    print("FAIL: exception %r"%e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
