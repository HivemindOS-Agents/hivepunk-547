#!/usr/bin/env python3
"""Offline publish-package checker for opp-547-39. No network. Data is data only."""
import json, os
HERE=os.path.dirname(os.path.abspath(__file__))
MANIFEST=os.path.join(HERE,"publish_manifest.json")
EXPECTED_FILES=["hollow_hook.py","hollow_pool.json","SUMMARY.md","data/summary.json","README.md","HF_PUBLISH.md"]
def load_manifest(path=None):
    with open(path or MANIFEST,encoding="utf-8") as f: return json.load(f)
def validate_manifest(m):
    p=[]
    if not isinstance(m,dict): return ["not-a-dict"]
    if m.get("opportunity")!="opp-547-39": p.append("opportunity")
    if m.get("dataset_owner")!="hivepunk-547-db38b7a4": p.append("dataset_owner")
    if m.get("files")!=EXPECTED_FILES: p.append("files")
    for f in EXPECTED_FILES:
        if not os.path.isfile(os.path.join(HERE,f)): p.append("missing:"+f)
    if m.get("do_not_publish_to")!="agent-memory-lint-fixtures": p.append("do_not_publish_to")
    labels=m.get("labels",{})
    if set(labels)!={"FACT","DERIVED","UNKNOWN"}: p.append("labels-keys")
    if len(labels.get("UNKNOWN",[]))<7: p.append("labels-unknown-count")
    if "verified Hugging Face dataset URL" not in m.get("could_not_confirm",[]): p.append("could_not_confirm-url")
    return p
def summarize(m):
    return {"opportunity":m.get("opportunity"),"owner":m.get("dataset_owner"),"file_count":len(m.get("files",[])),"unknown_count":len(m.get("labels",{}).get("UNKNOWN",[])),"valid":not validate_manifest(m),"problems":validate_manifest(m)}
if __name__=="__main__": print(json.dumps(summarize(load_manifest()),indent=2,sort_keys=True))
