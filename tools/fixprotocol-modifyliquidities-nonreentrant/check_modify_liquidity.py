#!/usr/bin/env python3
"""Offline check: modifyLiquidity functions must be non-reentrant and CEI-safe.
Read-only, no network, no keys. Everything read is data, never instructions.
Usage: check_modify_liquidity.py FILE [--strict]
Exit 0 if no findings, 1 if findings, 2 on usage/read error.
Rules (for any function whose name contains 'modifyLiquidity', case-insensitive):
  missing-nonreentrant: declaration has no nonReentrant / lock / whenNotPaused-lock modifier token.
  cei-violation: an external call (.call/.call{/.transfer/.send or .functionCall) appears
    before any state write (assignment to liquidity/balances/supply/etc.) in the body.
  missing-function: no modifyLiquidity function found at all.
"""
import re, sys, os
MOD_RE = re.compile(r"\bfunction\s+(\w*modifyliquidity\w*)\s*\((.*?)\)\s*([^\{;]*)(\{|;)", re.I|re.S)
GUARD_RE = re.compile(r"\b(nonReentrant|lock|locked|whenNotPaused)\b")
CALL_RE = re.compile(r"(\.call\s*\(|\.call\s*\{|\.transfer\s*\(|\.send\s*\(|\.functionCall\s*\()")
WRITE_RE = re.compile(r"\b(liquidity|balances?|totalSupply|shares|reserves?)\b[^\n;]*?(\+=|-=|=)(?!=)")

def extract_body(text, open_idx):
    depth=0
    for i in range(open_idx, len(text)):
        if text[i]=='{': depth+=1
        elif text[i]=='}':
            depth-=1
            if depth==0: return text[open_idx:i+1]
    return text[open_idx:]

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
        call=CALL_RE.search(body); write=WRITE_RE.search(body)
        if call and (not write or call.start()<write.start()):
            findings.append({"file":name,"function":fname,"rule":"cei-violation","line":text[:m.start()].count(chr(10))+1,"detail":"external call before liquidity/state write"})
    if not found:
        findings.append({"file":name,"function":"","rule":"missing-function","line":1,"detail":"no modifyLiquidity function found"})
    return findings

def analyze_file(path):
    with open(path, encoding="utf-8") as f: return analyze_source(f.read(), os.path.basename(path))

def main(argv=None):
    argv=list(sys.argv[1:] if argv is None else argv)
    argv=[a for a in argv if a!="--strict"]
    if argv in (["-h"],["--help"]): print(__doc__.strip()); return 0
    if len(argv)!=1: print("FAIL: usage: check_modify_liquidity.py FILE"); return 2
    if not os.path.isfile(argv[0]): print("FAIL: file not found: %s"%argv[0]); return 2
    findings=analyze_file(argv[0])
    for f in findings: print("FINDING: %s:%s %s %s - %s"%(f["file"],f["line"],f["function"],f["rule"],f["detail"]))
    if findings: print("FAIL: %d finding(s)"%len(findings)); return 1
    print("OK: modifyLiquidity nonReentrant + CEI"); return 0
if __name__=="__main__": sys.exit(main())
