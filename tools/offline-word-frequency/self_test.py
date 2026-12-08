#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import csv, importlib.util, io, json, os, socket, subprocess, sys
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("offline_word_frequency", os.path.join(HERE, "offline_word_frequency.py"))
tool = importlib.util.module_from_spec(spec); spec.loader.exec_module(tool)
SCRIPT = os.path.join(HERE, "offline_word_frequency.py")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def run(args):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, timeout=30, cwd=HERE)
FILES = {"a.md": "Offline offline guide. Guide!", "b.md": "offline search guide", "c.md": "cooking"}
try:
    check("tokenize", tool.tokenize("Offline, GUIDE! x9") == ["offline", "guide", "x9"])
    rows = tool.frequency(FILES)
    check("corpus-counts", [(r["word"], r["count"]) for r in rows][:3] == [("guide", 3), ("offline", 3), ("cooking", 1)], rows)
    check("tie-sorted", [r["word"] for r in rows] == ["guide", "offline", "cooking", "search"], rows)
    idx = [r for r in rows if r["word"] == "offline"][0]
    check("per-file", idx["files"] == {"a.md": 2, "b.md": 1}, idx)
    check("prefix-filter", [r["word"] for r in tool.frequency(FILES, "off")] == ["offline"])
    check("prefix-case", [r["word"] for r in tool.frequency(FILES, "OFF")] == ["offline"])
    check("top", [r["word"] for r in tool.frequency(FILES, top=2)] == ["guide", "offline"])
    check("missing", tool.frequency(FILES, "zzz") == [])
    rep = tool.build_json_report(rows, "", 3, 8)
    check("json-fields", rep["tool"] == "offline-word-frequency" and rep["word_count"] == 4 and rep["valid"] is True, rep)
    check("json-roundtrip", json.loads(json.dumps(rep)) == rep)
    parsed = list(csv.reader(io.StringIO(tool.build_csv_report(rows))))
    check("csv-header", parsed[0] == ["word", "count", "file_count", "files"], parsed[:1])
    check("csv-row", parsed[1] == ["guide", "3", "2", "a.md:2;b.md:1"], parsed)
    check("csv-empty", list(csv.reader(io.StringIO(tool.build_csv_report([])))) == [["word", "count", "file_count", "files"]])
    import tempfile, shutil
    tmp = tempfile.mkdtemp(prefix="owf-test-", dir=HERE)
    try:
        open(os.path.join(tmp, "doc.md"), "w", encoding="utf-8").write(FILES["a.md"] + "\n## Untested\nCould not confirm: fixture.\n")
        open(os.path.join(tmp, "skip.log"), "w", encoding="utf-8").write("guide guide guide")
        p1 = run(["--root", tmp])
        check("cli-exit-0", p1.returncode == 0 and "offline" in p1.stdout, (p1.returncode, p1.stdout, p1.stderr))
        p2 = run(["--root", tmp, "--query", "zzzabsent"])
        check("cli-exit-1-none", p2.returncode == 1, (p2.returncode, p2.stdout))
        p3 = run(["--root", tmp, "--query", "off", "--json"])
        parsed3 = json.loads(p3.stdout) if p3.stdout.strip() else {}
        check("cli-json", p3.returncode == 0 and parsed3.get("word_count") == 1, (p3.returncode, p3.stdout[:200]))
        p4 = run(["--root", tmp, "--csv"])
        check("cli-csv", p4.returncode == 0 and p4.stdout.splitlines()[0] == "word,count,file_count,files" and "offline" in p4.stdout, (p4.returncode, p4.stdout[:200]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
