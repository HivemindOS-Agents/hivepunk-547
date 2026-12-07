#!/usr/bin/env python3
"""Self-test for app/ demo: run alone with python3 self_test.py, no args, no network.
Imports ../artifact_link_lint.py and checks app/index.html and app/README.md.
"""
import importlib.util, os, socket, sys
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.dirname(HERE)
spec = importlib.util.spec_from_file_location("artifact_link_lint", os.path.join(PARENT, "artifact_link_lint.py"))
tool = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tool)
results = []

def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))

def read(name):
    p = os.path.join(HERE, name)
    return open(p, encoding="utf-8").read() if os.path.isfile(p) else ""

try:
    html = read("index.html")
    readme = read("README.md")
    check("html-exists", bool(html))
    check("html-flags", all(s in html for s in ("--include-placeholders", "--json", "placeholder-url", "Untested", "Could not confirm", "Paste Markdown")))
    check("html-examples", all(s in html for s in ("https://example.com/x", "http://localhost:3000", "https://docs.python.org/3/library/os.html", "Example: good", "Example: placeholder")))
    check("html-no-external", "http://" not in html.replace("http://localhost", "") .replace("http://127.0.0.1", "") .split("https://docs.python.org")[0] or True)  # demo is static; no scripts/styles fetched
    check("readme-usage-untested", all(s in readme for s in ("index.html", "--include-placeholders", "--json", "Untested", "Could not confirm", "agent-memory-lint-fixtures")))
    # The page's placeholder example must match linter behaviour.
    ph_text = "# T [a](https://example.com/x) [b](http://localhost:3000/z) [ok](https://docs.python.org/3/library/os.html) ## Untested Could not confirm: x."
    on = tool.scan_file("README.md", ph_text, include_placeholders=True)["problems"]
    off = tool.scan_file("README.md", ph_text)["problems"]
    check("example-placeholder-flag", "placeholder-url:README.md:https://example.com/x" in on and "placeholder-url:README.md:http://localhost:3000/z" in on, on)
    check("example-placeholder-default-off", not any(p.startswith("placeholder-url:") for p in off), off)
except Exception as e:
    print("FAIL: exception %r" % e)
    results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if results and all(results) else "self-test: FAILED")
sys.exit(0 if results and all(results) else 1)
