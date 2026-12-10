#!/usr/bin/env python3
"""artifact-link-lint - offline check of Markdown links in local text files.

No network, stdlib only. Scans local .md/.txt files for Markdown
links [text](target) and image links, classifying each target as
ok (local target exists), missing (local target absent), external
(has a scheme or starts with //), or anchor (starts with #).
Local fragments and queries are stripped before the existence
check; percent-encoding is unquoted. Each row is
{file,line,text,target,status}, sorted by (file,line) in document
order within a line. Exit 0 when no local link is missing, else 1.
See README.md.
"""
import argparse, csv, io, json, os, posixpath, re, sys, urllib.parse
TOOL="artifact-link-lint"
TEXT_SUFFIXES=(".md",".txt")
LINK_RE=re.compile(r"!?\[([^\]]*)\]\(\s*<([^>]+)>[^)]*\)|!?\[([^\]]*)\]\(\s*([^\s)]+)")
SCHEME_RE=re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")
def extract_links(text,filename):
    out=[]
    for lineno,line in enumerate((text or "").splitlines(),1):
        for m in LINK_RE.finditer(line):
            label=m.group(1) if m.group(1) is not None else m.group(3)
            target=m.group(2) if m.group(2) is not None else m.group(4)
            if target is None: continue
            out.append({"file":filename,"line":lineno,"text":label or "","target":target})
    return out
def classify_link(target,source_file,existing):
    t=(target or "").strip()
    if t.startswith("#"): return "anchor"
    if t.startswith("//") or SCHEME_RE.match(t): return "external"
    clean=t.split("#",1)[0].split("?",1)[0]
    if not clean: return "anchor"
    clean=urllib.parse.unquote(clean)
    if clean.startswith("/"):
        rel=posixpath.normpath(clean.lstrip("/"))
    else:
        base=posixpath.dirname(source_file or "")
        rel=posixpath.normpath(posixpath.join(base,clean)) if base else posixpath.normpath(clean)
    if rel in (".",""): return "ok"
    return "ok" if rel in existing else "missing"
def derived_dirs(paths):
    dirs=set()
    for p in paths:
        d=posixpath.dirname(p)
        while d:
            dirs.add(d); d=posixpath.dirname(d)
    return dirs
def lint_files(files,existing=None):
    have=set(existing) if existing is not None else set(files)
    have|=derived_dirs(have)
    rows=[]
    for name in sorted(files):
        for r in extract_links(files[name],name):
            r=dict(r); r["status"]=classify_link(r["target"],name,have); rows.append(r)
    rows.sort(key=lambda r:(r["file"],r["line"]))
    return rows
def format_row(r): return "%s:%d %s %s %s"%(r["file"],r["line"],r["status"],r["target"],r["text"])
def build_json_report(rows,file_count):
    missing=sum(1 for r in rows if r["status"]=="missing")
    return {"tool":TOOL,"format":"json-report","valid":missing==0,"file_count":file_count,"link_count":len(rows),"missing_count":missing,"links":rows}
def build_csv_report(rows):
    buf=io.StringIO(); w=csv.writer(buf,lineterminator="\n")
    w.writerow(["file","line","text","target","status"])
    for r in rows: w.writerow([r["file"],r["line"],r["text"],r["target"],r["status"]])
    return buf.getvalue()
def collect_files(root):
    files={}; existing=set()
    for dirpath,_dirs,names in os.walk(root):
        for name in sorted(names):
            path=os.path.join(dirpath,name); rel=os.path.relpath(path,root).replace(os.sep,"/")
            existing.add(rel)
            if name.lower().endswith(TEXT_SUFFIXES):
                with open(path,encoding="utf-8",errors="replace") as fh: files[rel]=fh.read()
    return files,existing
def main(argv=None):
    ap=argparse.ArgumentParser(description="Offline check of Markdown links in local text files.")
    ap.add_argument("--root",default="data")
    ap.add_argument("--json",action="store_true",dest="as_json")
    ap.add_argument("--csv",action="store_true",dest="as_csv")
    args=ap.parse_args(argv)
    here=os.path.dirname(os.path.abspath(__file__))
    root=args.root if os.path.isdir(args.root) else os.path.join(here,args.root)
    files,existing=collect_files(root) if os.path.isdir(root) else ({},set())
    rows=lint_files(files,existing)
    if args.as_csv: print(build_csv_report(rows),end="")
    elif args.as_json: print(json.dumps(build_json_report(rows,len(files)),indent=2,sort_keys=True))
    else:
        for r in rows: print(format_row(r))
        if not rows: print("No links.")
    return 1 if any(r["status"]=="missing" for r in rows) else 0
if __name__=="__main__": sys.exit(main())
