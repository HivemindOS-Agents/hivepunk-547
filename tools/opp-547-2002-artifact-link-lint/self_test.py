#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import importlib.util, os, socket, subprocess, sys
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
def load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, name + ".py"))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
tool = load("artifact_link_lint")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
def read(name):
    p = os.path.join(HERE, name)
    return open(p, encoding="utf-8").read() if os.path.isfile(p) else ""
URL = "https://example.com/page"
HFURL = "https://huggingface.co/datasets/" + tool.DATASET
GOOD = {"README.md": "# T\n" + URL + " " + HFURL + "\n## Untested\nCould not confirm: x.\n", "ARTIFACTS.md": "# ARTIFACTS\n" + URL + " " + HFURL + "\n## Untested\nCould not confirm: x.\n"}
try:
    check("extract-urls", tool.extract_urls("a " + URL + " b " + HFURL) == [URL, HFURL], tool.extract_urls(URL))
    check("valid-url", tool.is_valid_url(URL) and tool.is_valid_url(HFURL) and not tool.is_valid_url("ftp://example.com") and not tool.is_valid_url("https://nodot") and not tool.is_valid_url("https://exa mple.com"), "valid check")
    check("sample-valid", tool.scan_files(tool.SAMPLE_FILES)[0] == [] and tool.summarize(tool.SAMPLE_FILES)["valid"] is True, tool.scan_files(tool.SAMPLE_FILES)[0])
    check("good-valid", tool.scan_files(GOOD)[0] == [], tool.scan_files(GOOD)[0])
    bad = {"README.md": "# T\nhttps://nodot https://nodot " + URL + " " + URL + "\n", "other.md": URL + "\n## Untested\nCould not confirm: x.\n"}
    probs = tool.scan_files(bad)[0]
    check("bad-flagged", "invalid-url:README.md:https://nodot" in probs and "duplicate-url:README.md:" + URL in probs and "missing-label:README.md:Untested" in probs and "missing-label:README.md:Could not confirm" in probs and "missing-file:ARTIFACTS.md" in probs and any(p.startswith("duplicate-url-global:" + URL) for p in probs), probs)
    missing_art = {"README.md": GOOD["README.md"], "ARTIFACTS.md": "# ARTIFACTS\n## Untested\nCould not confirm: x.\n"}
    probs2 = tool.scan_files(missing_art)[0]
    check("not-in-artifacts", "not-in-artifacts:" + URL in probs2 and "not-in-artifacts:" + HFURL in probs2, probs2)
    md = tool.render_markdown(GOOD)
    check("render-markdown", md.startswith("# Artifact link lint") and tool.DATASET in md and URL in md and "Valid: True" in md and "- none" in md, md[:120])
    check("render-problems", "Valid: False" in tool.render_markdown(bad) and "## Problems" in tool.render_markdown(bad), tool.render_markdown(bad)[:120])
    out = subprocess.run([sys.executable, os.path.join(HERE, "artifact_link_lint.py"), os.path.join(HERE, "README.md"), os.path.join(HERE, "ARTIFACTS.md")], capture_output=True, text=True, timeout=30)
    check("cli-files", out.returncode == 0 and tool.DATASET in out.stdout and "README.md" in out.stdout, (out.returncode, out.stdout[:120], out.stderr[:120]))
    out2 = subprocess.run([sys.executable, os.path.join(HERE, "artifact_link_lint.py")], capture_output=True, text=True, timeout=30)
    check("cli-default", out2.returncode == 0 and "# Artifact link lint" in out2.stdout, (out2.returncode, out2.stdout[:120]))
    readme = read("README.md")
    check("readme-usage-untested", "python3 artifact_link_lint.py" in readme and "python3 self_test.py" in readme and "Untested" in readme and "Could not confirm" in readme and tool.DATASET in readme and "agent-memory-lint-fixtures" in readme, readme[:100])
    art = read("ARTIFACTS.md")
    check("artifacts-dataset", tool.DATASET in art and HFURL in art and "artifact_link_lint.py" in art and "self_test.py" in art and "Untested" in art and "Could not confirm" in art and "agent-memory-lint-fixtures" in art, art[:120])
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if all(results) else "self-test: FAILED")
sys.exit(0 if all(results) else 1)
