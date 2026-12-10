#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import csv, importlib.util, io, json, os, re, shutil, socket, subprocess, sys, tempfile
socket.socket.connect=lambda *a,**k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE=os.path.dirname(os.path.abspath(__file__))
spec=importlib.util.spec_from_file_location("substring_line_search",os.path.join(HERE,"substring_line_search.py"))
tool=importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT=os.path.join(HERE,"substring_line_search.py")
results=[]
def check(name,ok,detail=""):
    print(("PASS: " if ok else "FAIL: ")+name+((" "+str(detail)) if detail and not ok else "")); results.append(bool(ok))
def run(args): return subprocess.run([sys.executable,SCRIPT]+args,capture_output=True,text=True,timeout=30,cwd=HERE)
FILES={"a.md":"Cat.\ncat dog cat\n  ABC  \n\nHELLo\n","b.txt":"Up\n"}
try:
    rows=tool.build_index(FILES,"cat")
    check("case-sensitive-rows",rows==[{"file":"a.md","line":2,"column":1,"text":"cat dog cat","count":2,"needle":"cat"}],rows)
    ic=tool.build_index(FILES,"cat",True)
    check("ignore-case-rows",[(r["file"],r["line"],r["column"],r["count"]) for r in ic]==[("a.md",1,1,1),("a.md",2,1,2)],ic)
    check("needle-a",[(r["line"],r["column"],r["count"]) for r in tool.search_text(FILES["a.md"],"a.md","a")]==[(1,2,1),(2,2,2),(3,1,1)],tool.search_text(FILES["a.md"],"a.md","a"))
    check("empty-needle-all-nonblank",len(tool.build_index(FILES,""))==5 and tool.build_index(FILES,"")[0]["column"]==1 and tool.build_index(FILES,"")[0]["count"]==0)
    check("blank-excluded",tool.search_text("\n\n  \n","a.md","x")==[] and tool.build_index({"a.md":""},"x")==[])
    check("indented-stripped",tool.search_text("   abc  \t\n","a.md","b")==[{"file":"a.md","line":1,"column":2,"text":"abc","count":1,"needle":"b"}])
    check("no-match",tool.build_index(FILES,"zzz")==[])
    check("sorted",[(r["file"],r["line"],r["column"]) for r in tool.build_index(FILES,"",False)]==sorted((r["file"],r["line"],r["column"]) for r in tool.build_index(FILES,"")))
    check("format",tool.format_row({"file":"a.md","line":1,"column":2,"text":"abc","count":1,"needle":"b"})=="a.md:1:2 count=1 b abc")
    rep=tool.build_json_report(ic,2,"cat",True)
    check("json-fields",rep["tool"]=="mt-substring-line-search" and rep["needle"]=="cat" and rep["ignore_case"] is True and rep["valid"] is True and rep["file_count"]==2 and rep["match_count"]==2,rep)
    check("json-roundtrip",json.loads(json.dumps(rep))==rep)
    check("json-defaults",tool.build_json_report([],0)["needle"]=="" and tool.build_json_report([],0)["ignore_case"] is False)
    parsed=list(csv.reader(io.StringIO(tool.build_csv_report(rows))))
    check("csv-header",parsed[0]==["file","line","column","text","count","needle"],parsed[:1])
    check("csv-count",len(parsed)==len(rows)+1 and parsed[1]==["a.md","2","1","cat dog cat","2","cat"],parsed)
    check("csv-empty",list(csv.reader(io.StringIO(tool.build_csv_report([]))))==[["file","line","column","text","count","needle"]])
    readme=open(os.path.join(HERE,"README.md"),encoding="utf-8").read()
    help_out=run(["--help"]).stdout
    documented=set(re.findall(r"--[a-z][a-z-]*",readme))-{"--help"}
    real_flags={"--root","--needle","--ignore-case","--json","--csv"}
    ok_usage=documented==real_flags and all(f in help_out for f in real_flags) and "python3 substring_line_search.py --root" in readme and "python3 self_test.py" in readme
    check("readme-usage-untested",ok_usage and "## Untested" in readme and "Could not confirm" in readme,(documented,help_out[:200]))
    tmp=tempfile.mkdtemp(prefix="mtss-test-",dir=HERE)
    try:
        open(os.path.join(tmp,"doc.md"),"w",encoding="utf-8").write(FILES["a.md"])
        open(os.path.join(tmp,"skip.log"),"w",encoding="utf-8").write("cat cat\n")
        p1=run(["--root",tmp,"--needle","cat","--ignore-case"])
        check("cli-exit-0",p1.returncode==0 and "doc.md:1:1 count=1 cat Cat." in p1.stdout and "doc.md:2:1 count=2 cat cat dog cat" in p1.stdout and "skip.log" not in p1.stdout,(p1.returncode,p1.stdout,p1.stderr))
        p2=run(["--root",tmp,"--needle","cat","--ignore-case","--json"])
        parsed2=json.loads(p2.stdout) if p2.stdout.strip() else {}
        check("cli-json",p2.returncode==0 and parsed2.get("match_count")==2 and parsed2.get("file_count")==1 and parsed2.get("needle")=="cat" and parsed2.get("ignore_case") is True,(p2.returncode,p2.stdout[:300]))
        p3=run(["--root",tmp,"--needle","cat","--csv"])
        check("cli-csv",p3.returncode==0 and p3.stdout.splitlines()[0]=="file,line,column,text,count,needle" and "doc.md,2,1,cat dog cat,2,cat" in p3.stdout,(p3.returncode,p3.stdout[:300]))
        p4=run(["--root",tmp,"--needle","zzz"])
        check("cli-exit-1-none",p4.returncode==1 and p4.stdout.strip()=="No matches.",(p4.returncode,p4.stdout))
    finally: shutil.rmtree(tmp,ignore_errors=True)
except Exception as e:
    print("FAIL: exception %r"%e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
