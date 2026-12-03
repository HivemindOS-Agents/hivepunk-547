#!/usr/bin/env python3
"""Self-test: run alone in this folder, no args, no network.
Validates data/summary.json for opp-547-38 gfx950/MI355X summary.
Exits 0 only when every check passes."""
import json, os, socket, sys
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ")+name+((" "+detail) if detail and not ok else "")); results.append(bool(ok))
try:
    path = os.path.join(HERE, "data", "summary.json")
    check("summary-exists", os.path.isfile(path))
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    check("opportunity", data.get("opportunity") == "opp-547-38")
    check("title-gfx950", "gfx950" in str(data.get("title", "")).lower())
    check("title-mi355x", "mi355x" in str(data.get("title", "")).lower())
    steps = data.get("steps", [])
    check("steps-present", isinstance(steps, list) and len(steps) >= 1)
    labels = set()
    terms_all = " ".join(str(s.get("terms", [])) for s in steps).lower()
    for i, s in enumerate(steps):
        labels.add(s.get("label"))
        check("step-%d-title" % i, bool(s.get("title")))
        check("step-%d-terms" % i, bool(s.get("terms")))
        check("step-%d-sources" % i, bool(s.get("sources")))
    check("labels-known", bool(labels) and labels <= {"FACT", "DERIVED", "UNKNOWN"}, repr(labels))
    check("terms-gfx950", "gfx950" in terms_all)
    check("terms-mi355x", "mi355x" in terms_all)
    check("json-roundtrip", json.loads(json.dumps(data)) == data)
    check("readme-present", os.path.isfile(os.path.join(HERE, "README.md")))
    check("check-report-present", os.path.isfile(os.path.join(HERE, "CHECK_REPORT.md")))
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if all(results) else "self-test: FAILED")
sys.exit(0 if all(results) else 1)
