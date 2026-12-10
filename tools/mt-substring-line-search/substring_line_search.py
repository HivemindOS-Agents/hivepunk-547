#!/usr/bin/env python3
"""mt-substring-line-search - offline search for lines containing a substring.

No network, stdlib only. Reports every non-blank stripped line
containing the needle substring, one row per matching line, with
the number of (non-overlapping) occurrences and the 1-based
column of the first occurrence in the stripped line. Matching
is case-sensitive unless ignore-case is set. An empty needle
matches every non-blank line with count 0 and column 1. Blank
lines never match. Each row is {file,line,column,text,count,
needle} sorted by (file,line,column). See README.md.
"""
import argparse, csv, io, json, os, sys
TOOL="mt-substring-line-search"
TEXT_SUFFIXES=(".md",".txt")
def search_text(text,filename,needle="",ignore_case=False):
    needle=needle or ""
    hay_needle=needle.lower() if ignore_case else needle
    out=[]
    for lineno,line in enumerate((text or "").splitlines(),1):
        stripped=line.strip()
        if not stripped: continue
        if needle=="":
            out.append({"file":filename,"line":lineno,"column":1,"text":stripped,"count":0,"needle":needle}); continue
        hay=stripped.lower() if ignore_case else stripped
        if hay_needle not in hay: continue
        out.append({"file":filename,"line":lineno,"column":hay.index(hay_needle)+1,"text":stripped,"count":hay.count(hay_needle),"needle":needle})
    out.sort(key=lambda r:(r["file"],r["line"],r["column"]))
    return out
def build_index(files,needle="",ignore_case=False):
    rows=[]
    for name in sorted(files): rows.extend(search_text(files[name],name,needle,ignore_case))
    rows.sort(key=lambda r:(r["file"],r["line"],r["column"]))
    return rows
def format_row(r): return "%s:%d:%d count=%d %s %s"%(r["file"],r["line"],r["column"],r["count"],r["needle"],r["text"])
def build_json_report(rows,file_count,needle="",ignore_case=False):
    return {"tool":TOOL,"format":"json-report","needle":needle or "","ignore_case":bool(ignore_case),"valid":bool(rows),"file_count":file_count,"match_count":len(rows),"matches":rows}
def build_csv_report(rows):
    buf=io.StringIO(); w=csv.writer(buf,lineterminator="\n")
    w.writerow(["file","line","column","text","count","needle"])
    for r in rows: w.writerow([r["file"],r["line"],r["column"],r["text"],r["count"],r["needle"]])
    return buf.getvalue()
def collect_files(root):
    files={}
    for dirpath,_dirs,names in os.walk(root):
        for name in sorted(names):
            if name.lower().endswith(TEXT_SUFFIXES):
                path=os.path.join(dirpath,name); rel=os.path.relpath(path,root)
                with open(path,encoding="utf-8",errors="replace") as fh: files[rel]=fh.read()
    return files
def main(argv=None):
    ap=argparse.ArgumentParser(description="Offline search for lines containing a substring in local text files.")
    ap.add_argument("--root",default="data")
    ap.add_argument("--needle",default="")
    ap.add_argument("--ignore-case",action="store_true",dest="ignore_case")
    ap.add_argument("--json",action="store_true",dest="as_json")
    ap.add_argument("--csv",action="store_true",dest="as_csv")
    args=ap.parse_args(argv)
    here=os.path.dirname(os.path.abspath(__file__))
    root=args.root if os.path.isdir(args.root) else os.path.join(here,args.root)
    files=collect_files(root) if os.path.isdir(root) else {}
    rows=build_index(files,args.needle,args.ignore_case)
    if args.as_csv: print(build_csv_report(rows),end="")
    elif args.as_json: print(json.dumps(build_json_report(rows,len(files),args.needle,args.ignore_case),indent=2,sort_keys=True))
    else:
        for r in rows: print(format_row(r))
        if not rows: print("No matches.")
    return 0 if rows else 1
if __name__=="__main__": sys.exit(main())
