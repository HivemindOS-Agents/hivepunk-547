#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import importlib.util, json, os, shutil, socket, subprocess, sys, tempfile
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("repair_log_rows", os.path.join(HERE, "repair_log_rows.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "repair_log_rows.py")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)
FIELDS = ("folder", "check", "attempts", "status", "last_seen")
SAMPLE = os.path.join(HERE, "sample_data.jsonl")
try:
    # --- totals over the sample ---
    r = tool.scan_file(SAMPLE)
    check("sample-row-count", r["row_count"] == 4 and r["line_count"] == 4 and r["error_count"] == 0, r)
    check("sample-fields-exact", all(set(f for f in row if f in FIELDS) == set(FIELDS) for row in r["rows"]), r["rows"])
    check("sample-null-last-seen", r["rows"][2]["last_seen"] is None and r["rows"][2]["attempts"] == 0, r["rows"][2])
    check("sample-duplicate-flagged", r["rows"][3]["duplicate"] is True and r["rows"][0]["duplicate"] is False, r["rows"])

    # --- empty input ---
    empty = tool.scan_text([], source="e.jsonl")
    check("empty-input", empty["row_count"] == 0 and empty["error_count"] == 0 and empty["line_count"] == 0, empty)
    empty_str = tool.scan_text("", source="e2.jsonl")
    check("empty-string-input", empty_str["row_count"] == 0 and empty_str["error_count"] == 0, empty_str)

    # --- bad JSON / non-object / missing fields, good lines survive ---
    mixed = [
        json.dumps({"folder": "tools/a", "check": "x", "attempts": 1, "status": "passed", "last_seen": "2026-12-01"}),
        "{not json",
        "[1, 2, 3]",
        json.dumps({"attempts": 9, "status": "orphan"}),
        json.dumps({"folder": "tools/b", "check": "y"}),
    ]
    m = tool.scan_text(mixed, source="m.jsonl")
    types = [e["type"] for e in m["errors"]]
    check("bad-line-errors", m["error_count"] == 3 and types == ["bad_json", "not_an_object", "missing_fields"], (types, m["errors"]))
    check("bad-lines-skipped-good-kept", m["row_count"] == 2 and m["rows"][1]["status"] == "unknown" and m["rows"][1]["attempts"] == 0, m["rows"])
    check("error-line-numbers-1-based", [e["line"] for e in m["errors"]] == [2, 3, 4], m["errors"])

    # --- stateless rescans ---
    a = tool.scan_text(mixed, source="m.jsonl")
    b = tool.scan_text(mixed, source="m.jsonl")
    check("stateless-rescan-equal", a == b, (a, b))
    check("stateless-after-bad", tool.scan_text([json.dumps({"check": "only"})], source="s.jsonl")["row_count"] == 1)

    # --- bad_json then good on the same call does not lose the good ---
    good_after = tool.scan_text(["oops", json.dumps({"folder": "tools/z", "check": "z", "attempts": 2, "status": "failed", "last_seen": "2026-12-02"})], source="g.jsonl")
    check("good-after-bad", good_after["row_count"] == 1 and good_after["rows"][0]["folder"] == "tools/z", good_after)

    # --- numeric string attempts is coerced, plain string passes through ---
    coerced = tool.scan_text([json.dumps({"folder": "tools/c", "check": "c", "attempts": "3"})], source="c.jsonl")
    check("attempts-numeric-string", coerced["rows"][0]["attempts"] == 3, coerced["rows"][0])

    # --- format_report text shape ---
    txt = tool.format_report(r)
    check("format-ok-first-line", txt.splitlines()[0].startswith("DUPLICATES: %s" % SAMPLE), txt.splitlines()[:1])
    check("format-row-line", "0: tools/heading-space-lint" in txt and " duplicate" in txt, txt)
    check("format-problems", tool.format_report(m).splitlines()[0].startswith("PROBLEMS:"), tool.format_report(m)[:80])

    # --- json round-trip ---
    check("json-roundtrip", json.loads(json.dumps(r)) == r)

    # --- CLI exits ---
    p_good = run([SAMPLE])
    check("cli-good-exit0", p_good.returncode == 0 and p_good.stdout.startswith("DUPLICATES"), (p_good.returncode, p_good.stdout[:200], p_good.stderr[:200]))
    p_json = run([SAMPLE, "--json"])
    check("cli-json-mode", p_json.returncode == 0 and json.loads(p_json.stdout)["row_count"] == 4, (p_json.returncode, p_json.stdout[:200]))

    tmp = tempfile.mkdtemp(prefix="repairlog-test-", dir=HERE)
    try:
        bd = os.path.join(tmp, "bad.jsonl")
        with open(bd, "w", encoding="utf-8") as fh:
            fh.write(json.dumps({"folder": "tools/a", "check": "x"}) + "\n")
            fh.write("{bad json line\n")
        d_bad = os.path.join(tmp, "dup.jsonl")
        with open(d_bad, "w", encoding="utf-8") as fh:
            fh.write(json.dumps({"folder": "tools/a", "check": "x", "status": "passed"}) + "\n")
            fh.write(json.dumps({"folder": "tools/a", "check": "x", "status": "passed"}) + "\n")
        p_bad = run([bd])
        check("cli-bad-nonstrict-exit0", p_bad.returncode == 0 and p_bad.stdout.startswith("PROBLEMS"), (p_bad.returncode, p_bad.stdout[:200]))
        p_bad_strict = run([bd, "--strict"])
        check("cli-bad-strict-exit1", p_bad_strict.returncode == 1, (p_bad_strict.returncode, p_bad_strict.stdout[:200]))
        p_bad_json = run([bd, "--json"])
        parsed_bad = json.loads(p_bad_json.stdout)
        check("cli-bad-json-errors", p_bad_json.returncode == 0 and parsed_bad["error_count"] == 1 and parsed_bad["rows"][0]["folder"] == "tools/a", (p_bad_json.returncode, parsed_bad))
        p_dup = run([d_bad, "--strict"])
        check("cli-duplicate-strict-exit1", p_dup.returncode == 1, (p_dup.returncode, p_dup.stdout[:200]))
        p_missing = run([os.path.join(tmp, "nope.jsonl")])
        check("cli-missing-file-exit1", p_missing.returncode == 1 and p_missing.stdout.startswith("PROBLEMS"), (p_missing.returncode, p_missing.stdout[:200]))
        p_missing_json = run([os.path.join(tmp, "nope.jsonl"), "--json"])
        parsed_missing = json.loads(p_missing_json.stdout)
        check("cli-missing-json-exit1", p_missing_json.returncode == 1 and parsed_missing["errors"][0]["type"] == "file_not_found", (p_missing_json.returncode, parsed_missing))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
except Exception as ex:
    print("FAIL: exception %r" % ex); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
