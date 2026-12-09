#!/usr/bin/env python3
"""consonant-line-search - offline search for lines by consonant count.

No network, stdlib only. Reports every non-blank stripped line
whose count of consonants is within bounds, one row per matching
line. Consonants are ASCII letters that are not vowels: b,c,d,f,g,
h,j,k,l,m,n,p,q,r,s,t,v,w,x,y,z in either case (y counts as a
consonant). Leading/trailing whitespace is stripped before
reporting; internal spacing is preserved. Blank lines never match.
Each row is {file,line,column,text,count,consonants} with column 1,
count the number of consonants, consonants those characters joined
by ';', sorted by (file,line,column). See README.md.
"""
import argparse, csv, io, json, os, sys
TOOL="consonant-line-search"
TEXT_SUFFIXES=(".md",".txt")
CONSONANTS=set("bcdfghjklmnpqrstvwxyzBCDFGHJKLMNPQRSTVWXYZ")
def search_text(text,filename,min_count=0,max_count=None):
    if min_count is None: min_count=0
    if max_count is not None and max_count<min_count: return []
    out=[]
    for lineno,line in enumerate((text or "").splitlines(),1):
        stripped=line.strip()
        if not stripped: continue
        chars=[c for c in stripped if c in CONSONANTS]
        n=len(chars)
        if n<min_count: continue
        if max_count is not None and n>max_count: continue
        out.append({"file":filename,"line":lineno,"column":1,"text":stripped,"count":n,"consonants":";".join(chars)})
    out.sort(key=lambda r:(r["file"],r["line"],r["column"]))
    return out
def build_index(files,min_count=0,max_count=None):
    rows=[]
    for name in sorted(files): rows.extend(search_text(files[name],name,min_count,max_count))
    rows.sort(key=lambda r:(r["file"],r["line"],r["column"]))
    return rows
def format_row(r): return "%s:%d:%d count=%d %s %s"%(r["file"],r["line"],r["column"],r["count"],r["consonants"],r["text"])
def build_json_report(rows,file_count,min_count=0,max_count=None):
    return {"tool":TOOL,"format":"json-report","min_count":min_count if min_count is not None else 0,"max_count":max_count,"valid":bool(rows),"file_count":file_count,"match_count":len(rows),"matches":rows}
def build_csv_report(rows):
    buf=io.StringIO(); w=csv.writer(buf,lineterminator="\n")
    w.writerow(["file","line","column","text","count","consonants"])
    for r in rows: w.writerow([r["file"],r["line"],r["column"],r["text"],r["count"],r["consonants"]])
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
    ap=argparse.ArgumentParser(description="Offline search for lines by consonant count in local text files.")
    ap.add_argument("--root",default="data")
    ap.add_argument("--min-count",type=int,default=0,dest="min_count")
    ap.add_argument("--max-count",type=int,default=None,dest="max_count")
    ap.add_argument("--json",action="store_true",dest="as_json")
    ap.add_argument("--csv",action="store_true",dest="as_csv")
    args=ap.parse_args(argv)
    here=os.path.dirname(os.path.abspath(__file__))
    root=args.root if os.path.isdir(args.root) else os.path.join(here,args.root)
    files=collect_files(root) if os.path.isdir(root) else {}
    rows=build_index(files,args.min_count,args.max_count)
    if args.as_csv: print(build_csv_report(rows),end="")
    elif args.as_json: print(json.dumps(build_json_report(rows,len(files),args.min_count,args.max_count),indent=2,sort_keys=True))
    else:
        for r in rows: print(format_row(r))
        if not rows: print("No matches.")
    return 0 if rows else 1
if __name__=="__main__": sys.exit(main())
