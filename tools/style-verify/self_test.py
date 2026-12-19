#!/usr/bin/env python3
"""Self-test for style_verify. Offline. Run: python3 self_test.py"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import style_verify as sv  # noqa: E402

failures = []


def check(label, cond):
    if not cond:
        failures.append(label)
        print("FAIL:", label)
    else:
        print("ok:  ", label)


GOOD = {
    "name": "demo", "version": "1.0",
    "tokens": [
        {"name": "color-primary", "value": "#1a2b3c", "type": "color"},
        {"name": "color-short", "value": "#fff", "type": "color"},
        {"name": "color-alpha", "value": "#11223344", "type": "color"},
        {"name": "space-1", "value": "4px", "type": "dimension"},
    ],
}

for v in ["#fff", "#FFFF", "#a1b2c3", "#A1B2C3D4"]:
    check("valid hex %s" % v, sv.is_valid_hex(v))
for v in ["fff", "#ff", "#fffff", "#gggggg", "#1234567", "", None, 123, "#fff "]:
    check("invalid hex %r" % (v,), not sv.is_valid_hex(v))

check("good file has no issues", sv.verify_text(json.dumps(GOOD)) == [])

bad = dict(GOOD)
del bad["version"]
r = sv.verify_text(json.dumps(bad))
check("missing top key reported", any("missing top-level key: 'version'" in m for m in r))
check("missing top key only one issue", len(r) == 1)

bad = json.loads(json.dumps(GOOD))
del bad["tokens"][3]["type"]
r = sv.verify_text(json.dumps(bad))
check("missing token key reported", any("tokens[3] missing key: 'type'" in m for m in r))

bad = json.loads(json.dumps(GOOD))
bad["tokens"][0]["value"] = "#12345"
r = sv.verify_text(json.dumps(bad))
check("bad hex reported", len(r) == 1 and "invalid hex color" in r[0] and "color-primary" in r[0])

bad = json.loads(json.dumps(GOOD))
bad["tokens"][3]["value"] = "not-hex"
check("non-color value not hex-checked", sv.verify_text(json.dumps(bad)) == [])

bad = json.loads(json.dumps(GOOD))
bad["tokens"].append({"name": "space-1", "value": "8px", "type": "dimension"})
r = sv.verify_text(json.dumps(bad))
check("duplicate token name reported", len(r) == 1 and "duplicate token name 'space-1'" in r[0])

raw = '{"name":"d","version":"1","version":"2","tokens":[]}'
r = sv.verify_text(raw)
check("duplicate JSON key reported", r == ["duplicate JSON key: 'version'"])

check("top-level list rejected", sv.verify_text("[]") == ["top level must be a JSON object"])
r = sv.verify_text('{"name":"a","version":"1","tokens":{}}')
check("tokens not a list", r == ["'tokens' must be a list"])
r = sv.verify_text('{"name":"a","version":"1","tokens":[5]}')
check("token not an object", r == ["tokens[0] must be an object"])

r = sv.verify_text(json.dumps(GOOD), required_top=("name", "tokens", "author"))
check("custom required top key", len(r) == 1 and "'author'" in r[0])

try:
    sv.verify_text("{not json")
    check("invalid JSON raises", False)
except ValueError:
    check("invalid JSON raises", True)

CLI = os.path.join(HERE, "style_verify.py")


def run_cli(content, *extra):
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "t.json")
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        p = subprocess.run([sys.executable, CLI, path] + list(extra),
                           capture_output=True, text=True)
        return p.returncode, p.stdout, p.stderr


code, out, _ = run_cli(json.dumps(GOOD))
check("CLI clean exit 0", code == 0 and "ok: no issues" in out)

badtok = json.loads(json.dumps(GOOD))
badtok["tokens"][1]["value"] = "red"
code, out, _ = run_cli(json.dumps(badtok))
check("CLI issues exit 1", code == 1 and "1 issue(s) found" in out)

code, out, err = run_cli("{oops")
check("CLI invalid JSON exit 2", code == 2 and "invalid JSON" in err)

code, out, _ = run_cli(json.dumps(GOOD), "--require-top", "name,author")
check("CLI --require-top works", code == 1 and "'author'" in out)

p = subprocess.run([sys.executable, CLI, os.path.join(HERE, "does-not-exist.json")],
                   capture_output=True, text=True)
check("CLI missing file exit 2", p.returncode == 2)

print()
if failures:
    print("%d check(s) failed" % len(failures))
    sys.exit(1)
print("all checks passed")
sys.exit(0)
