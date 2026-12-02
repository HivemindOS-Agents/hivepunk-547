#!/usr/bin/env python3
"""Validate SUMMARY.md Step 1-3 headings against data/summary.json.

Expected formats (from repo copies):
  SUMMARY.md: Markdown headings '## Step N - <title>' (also accepts '## Step N: <title>'),
    each step section contains its label (FACT/DERIVED/UNKNOWN) and the terms.
  data/summary.json: top-level 'steps' list, each {step:int, title:str, label:str, terms:[...]}.
Usage: check_step_headings.py [SUMMARY.md data/summary.json]
Defaults: ./SUMMARY.md and ./data/summary.json relative to cwd.
Exit 0 consistent, 1 inconsistent, 2 usage/IO/parse error. No network.
"""
import json, re, sys
from pathlib import Path
STEP_COUNT=3
REQUIRED_TERMS=["gfx950","MI355X","ROCm","vLLM"]
VALID_LABELS={"FACT","DERIVED","UNKNOWN"}
HEADING_RE=re.compile(r"^##\s+Step\s+(\d+)\s*(?:[-:]\s*(.+?))?\s*$", re.MULTILINE)

def parse_headings(md_text):
    return {int(m.group(1)): (m.group(2) or "").strip() for m in HEADING_RE.finditer(md_text)}

def parse_json_steps(obj):
    steps=obj.get("steps")
    if not isinstance(steps, list):
        raise ValueError("summary.json: 'steps' must be a list")
    out={}
    for ent in steps:
        if not isinstance(ent, dict) or not isinstance(ent.get("step"), int):
            raise ValueError("summary.json: each step needs integer 'step'")
        out[ent["step"]]=ent
    return out

def _sections(md_text, headings):
    # Split by heading line positions; section runs until next heading or EOF.
    matches=list(HEADING_RE.finditer(md_text))
    secs={}
    for i,m in enumerate(matches):
        end=matches[i+1].start() if i+1<len(matches) else len(md_text)
        secs[int(m.group(1))]=md_text[m.start():end]
    return secs

def check(summary_path, json_path):
    """Return list of problem strings; empty list means consistent."""
    md=Path(summary_path).read_text(encoding="utf-8")
    data=json.loads(Path(json_path).read_text(encoding="utf-8"))
    problems=[]
    headings=parse_headings(md)
    jsteps=parse_json_steps(data)
    secs=_sections(md, headings)
    for n in range(1, STEP_COUNT+1):
        if n not in headings:
            problems.append(f"Step {n}: missing SUMMARY.md heading")
        if n not in jsteps:
            problems.append(f"Step {n}: missing summary.json step")
    for n in sorted(set(headings)&set(jsteps)):
        ht=headings[n].strip().lower()
        jt=str(jsteps[n].get("title","")).strip().lower()
        if ht and jt and ht!=jt:
            problems.append(f"Step {n}: heading title {headings[n]!r} != json title {jsteps[n].get('title')!r}")
        label=str(jsteps[n].get("label","")).upper()
        if label not in VALID_LABELS:
            problems.append(f"Step {n}: json label {label!r} not in FACT/DERIVED/UNKNOWN")
        elif label not in secs.get(n,""):
            problems.append(f"Step {n}: label {label} not found in SUMMARY.md section")
        terms=jsteps[n].get("terms",[])
        for t in REQUIRED_TERMS:
            if t not in terms:
                problems.append(f"Step {n}: json terms missing {t}")
    labels_present={str(s.get("label","")).upper() for s in jsteps.values()}
    if labels_present!=VALID_LABELS:
        # Only require full coverage when steps are 1-3 complete; missing steps already reported.
        if all(n in jsteps for n in range(1,STEP_COUNT+1)):
            problems.append(f"labels: expected FACT/DERIVED/UNKNOWN present, got {sorted(labels_present)}")
    return problems

def main(argv=None):
    argv=list(sys.argv[1:] if argv is None else argv)
    if argv in (["-h"],["--help"]):
        print(__doc__.strip()); return 0
    if len(argv) not in (0,2):
        print("FAIL: usage: check_step_headings.py [SUMMARY.md data/summary.json]"); return 2
    summary=argv[0] if argv else "SUMMARY.md"
    jpath=argv[1] if argv else "data/summary.json"
    try:
        problems=check(summary, jpath)
    except Exception as e:
        print(f"FAIL: {e}"); return 2
    for p in problems:
        print(f"  {p}")
    if problems:
        print(f"FAIL: {len(problems)} problem(s)"); return 1
    print("OK: STEPS 1 2 3 - headings match summary.json, labels and gfx950/MI355X/ROCm/vLLM terms present")
    return 0
if __name__=="__main__":
    sys.exit(main())
