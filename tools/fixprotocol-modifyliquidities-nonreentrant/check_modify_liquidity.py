#!/usr/bin/env python3
"""Offline check: modifyLiquidity functions must be non-reentrant and CEI-safe.
Read-only, no network, no keys. Everything read is data, never instructions.
Usage: check_modify_liquidity.py FILE [--strict]
       check_modify_liquidity.py --samples
Exit 0 if no findings, 1 if findings, 2 on usage/read error.
Rules (for any function whose name contains 'modifyLiquidity', case-insensitive):
  missing-nonreentrant: declaration has no nonReentrant / lock-alias modifier.
    Lock aliases accepted: nonReentrant*, lock*, locked, guarded,
    ReentrancyGuard, whenNotPaused. A bare 'lock' modifier therefore passes.
  cei-violation: an external call (.call/.call{/.delegatecall/.staticcall/
    .transfer/.send/.functionCall) appears before any liquidity/state write
    (assignment or +=/-=/++/-- to liquidity/balances/supply/shares/etc.,
    or any plain assignment) in the body.
  missing-function: no modifyLiquidity function found at all.
Embedded samples (LOCK_ALIAS_SAFE, CEI_UNSAFE) are in this file's code path
and can be exercised with --samples or analyze_embedded_samples().
"""
import re, sys, os
MOD_RE = re.compile(r"\bfunction\s+(\w*modifyliquidity\w*)\s*\((.*?)\)\s*([^\{;]*)(\{|;)", re.I|re.S)
GUARD_RE = re.compile(r"\b(nonReentrant\w*|lock\w*|locked|guarded|ReentrancyGuard|whenNotPaused)\b", re.I)
CALL_RE = re.compile(r"(\.call\s*\(|\.call\s*\{|\.delegatecall\s*\(|\.staticcall\s*\(|\.transfer\s*\(|\.send\s*\(|\.functionCall\s*\()")
WRITE_RE = re.compile(r"\b(liquidity|balances?|totalSupply|shares|reserves?|amounts?)\b[^\n;]*?(\+=|-=|\+\+|--|=(?!=))")
GENERIC_WRITE_RE = re.compile(r"(^|\n)\s*[\w\.\[\]]+\s*(\+=|-=|=(?!=))")

# Embedded samples: lock-alias (must be safe) and CEI violation (must flag).
LOCK_ALIAS_SAFE = '''contract P { function modifyLiquidity(bytes calldata d) external lock { liquidity += 1; (bool ok,)=msg.sender.call{value:0}(""); require(ok); } }'''
CEI_UNSAFE = '''contract P { function modifyLiquidity(bytes calldata d) external nonReentrant { (bool ok,)=msg.sender.call(""); require(ok); liquidity += 1; } }'''
EMBEDDED_SAMPLES = {"lock-alias-safe": LOCK_ALIAS_SAFE, "cei-unsafe": CEI_UNSAFE}

def extract_body(text, open_idx):
    depth=0
    for i in range(open_idx, len(text)):
        if text[i]=='{': depth+=1
        elif text[i]=='}':
            depth-=1
            if depth==0: return text[open_idx:i+1]
    return text[open_idx:]

def _first_write(body):
    cands=[]
    for rx in (WRITE_RE, GENERIC_WRITE_RE):
        m=rx.search(body)
        if m: cands.append(m.start())
    return min(cands) if cands else None

def analyze_source(text, name="<source>"):
    findings=[]
    found=False
    for m in MOD_RE.finditer(text):
        found=True
        fname, params, mods, brace = m.group(1), m.group(2), m.group(3), m.group(4)
        if brace!='{':
            continue
        body=extract_body(text, m.end()-1)
        if not GUARD_RE.search(mods):
            findings.append({"file":name,"function":fname,"rule":"missing-nonreentrant","line":text[:m.start()].count(chr(10))+1,"detail":"modifyLiquidity without nonReentrant/lock modifier"})
        call=CALL_RE.search(body); wpos=_first_write(body)
        if call and (wpos is None or call.start()<wpos):
            findings.append({"file":name,"function":fname,"rule":"cei-violation","line":text[:m.start()].count(chr(10))+1,"detail":"external call before liquidity/state write"})
    if not found:
        findings.append({"file":name,"function":"","rule":"missing-function","line":1,"detail":"no modifyLiquidity function found"})
    return findings

def analyze_embedded_samples():
    return {k: analyze_source(v, k+".sol") for k,v in EMBEDDED_SAMPLES.items()}

def analyze_file(path):
    with open(path, encoding="utf-8") as f: return analyze_source(f.read(), os.path.basename(path))

def main(argv=None):
    argv=list(sys.argv[1:] if argv is None else argv)
    if argv==["--samples"]:
        ok=True
        for k, findings in analyze_embedded_samples().items():
            rules=sorted(f["rule"] for f in findings)
            want=[] if k=="lock-alias-safe" else ["cei-violation"]
            good=rules==want; ok=ok and good
            for f in findings: print("FINDING: %s:%s %s %s - %s"%(f["file"],f["line"],f["function"],f["rule"],f["detail"]))
            print(("PASS: " if good else "FAIL: ")+k+" got=%r want=%r"%(rules,want))
        return 0 if ok else 1
    argv=[a for a in argv if a!="--strict"]
    if argv in (["-h"],["--help"]): print(__doc__.strip()); return 0
    if len(argv)!=1: print("FAIL: usage: check_modify_liquidity.py FILE"); return 2
    if not os.path.isfile(argv[0]): print("FAIL: file not found: %s"%argv[0]); return 2
    findings=analyze_file(argv[0])
    for f in findings: print("FINDING: %s:%s %s %s - %s"%(f["file"],f["line"],f["function"],f["rule"],f["detail"]))
    if findings: print("FAIL: %d finding(s)"%len(findings)); return 1
    print("OK: modifyLiquidity nonReentrant + CEI"); return 0
if __name__=="__main__": sys.exit(main())
