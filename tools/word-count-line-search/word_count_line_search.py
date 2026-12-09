#!/usr/bin/env python3
"""word-count-line-search - offline line word-count range search.

No network, stdlib only. Reports every non-blank stripped line
whose word count (whitespace-split tokens) is within bounds,
one row per matching line. Leading/trailing whitespace is
stripped before counting/reporting; internal spacing is
preserved in reported text but does not affect the count.
Blank lines never match. Each row is {file,line,column,text,words}
with column 1, sorted by (file,line,column). See README.md.
"""
import argparse, csv, io, json, os, sys
TOOL="word-count-line-search"
TEXT_SUFFIXES=(".md",".txt")

def search_text(text,filename,min_words=0,max_words=None):
    if min_words is None: min_words=0
    if max_words is not None and max_words<min_words: return []
    out=[]
    for lineno,line in enumerate((text or "").splitlines(),1):
        stripped=line.strip()
        if not stripped: continue
        n=len(stripped.split())
        if n<min_words: continue
        if max_words is not None and n>max_words: continue
        out.append({"file":filename,"line":lineno,"column":1,"text":stripped,"words":n})
    out.sort(key=lambda r:(r["file"],r["line"],r["column"]))
    return out

def build_index(files,min_words=0,max_words=None):
    rows=[]
    for name in sorted(files): rows.extend(search_text(files[name],name,min_words,max_words))
    rows.sort(key=lambda r:(r["file"],r["line"],r["column"]))
    return rows

def format_row(r): return "%s:%d:%d words=%d %s"%(r["file"],r["line"],r["column"],r["words"],r["text"])

def build_json_report(rows,file_count,min_words=0,max_words=None):
    return {"tool":TOOL,"format":"json-report","min_words":min_words or 0,"max_words":max_words,"valid":bool(rows),"file_count":file_count,"match_count":len(rows),"matches":rows}

def build_csv_report(rows):
    buf=io.StringIO(); w=csv.writer(buf,lineterminator="\n")
    w.writerow(["file","line","column","text","words"])
    for r in rows: w.writerow([r["file"],r["line"],r["column"],r["text"],r["words"]])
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
    ap=argparse.ArgumentParser(description="Offline line word-count range search over local text files.")
    ap.add_argument("--root",default="data")
    ap.add_argument("--min-words",type=int,default=0,dest="min_words")
    ap.add_argument("--max-words",type=int,default=None,dest="max_words")
    ap.add_argument("--json",action="store_true",dest="as_json")
    ap.add_argument("--csv",action="store_true",dest="as_csv")
    args=ap.parse_args(argv)
    here=os.path.dirname(os.path.abspath(__file__))
    root=args.root if os.path.isdir(args.root) else os.path.join(here,args.root)
    files=collect_files(root) if os.path.isdir(root) else {}
    rows=build_index(files,args.min_words,args.max_words)
    if args.as_csv: print(build_csv_report(rows),end="")
    elif args.as_json: print(json.dumps(build_json_report(rows,len(files),args.min_words,args.max_words),indent=2,sort_keys=True))
    else:
        for r in rows: print(format_row(r))
        if not rows: print("No matches.")
    return 0 if rows else 1

if __name__=="__main__": sys.exit(main())
