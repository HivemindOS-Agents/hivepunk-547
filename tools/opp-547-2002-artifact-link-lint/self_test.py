#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import importlib.util, json, os, shutil, socket, subprocess, sys, tempfile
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
URL = "https://docs.python.org/3/library/os.html"
HFURL = "https://huggingface.co/datasets/" + tool.DATASET
TAIL = "\n## Untested\nCould not confirm: x.\n"
GOOD = {"README.md": "# T\n" + URL + " " + HFURL + TAIL, "ARTIFACTS.md": "# ARTIFACTS\n" + URL + " " + HFURL + TAIL}
ART_TEXT = ("# ARTIFACTS\n\nDataset: " + tool.DATASET + "\n"
    "Planned URL: " + HFURL + "\n" + URL + "\n"
    "Files: artifact_link_lint.py, README.md, self_test.py, ARTIFACTS.md\n"
    "Do not touch agent-memory-lint-fixtures.\n"
    "## Untested\nCould not confirm: live HF dataset existence.\n")
try:
    check("extract-urls", tool.extract_urls("a " + URL + " b " + HFURL) == [URL, HFURL], tool.extract_urls(URL))
    check("valid-url", tool.is_valid_url(URL) and tool.is_valid_url(HFURL) and not tool.is_valid_url("ftp://docs.python.org") and not tool.is_valid_url("https://nodot") and not tool.is_valid_url("https://exa mple.com"), "valid check")
    check("sample-valid", tool.scan_files(tool.SAMPLE_FILES)[0] == [] and tool.summarize(tool.SAMPLE_FILES)["valid"] is True, tool.scan_files(tool.SAMPLE_FILES)[0])
    check("good-valid", tool.scan_files(GOOD)[0] == [], tool.scan_files(GOOD)[0])
    bad = {"README.md": "# T\nhttps://nodot https://nodot " + URL + " " + URL + "\n", "other.md": URL + TAIL}
    probs = tool.scan_files(bad)[0]
    check("bad-flagged", "invalid-url:README.md:https://nodot" in probs and "duplicate-url:README.md:" + URL in probs and "missing-label:README.md:Untested" in probs and "missing-label:README.md:Could not confirm" in probs and "missing-file:ARTIFACTS.md" in probs and any(p.startswith("duplicate-url-global:" + URL) for p in probs), probs)
    # inline fixture: duplicate-url - same URL twice in one file
    dup = {"README.md": "# T\n" + URL + " " + URL + " " + HFURL + TAIL, "ARTIFACTS.md": "# ARTIFACTS\n" + URL + " " + HFURL + TAIL}
    probs_dup1 = tool.scan_files(dup)[0]
    check("duplicate-url", "duplicate-url:README.md:" + URL in probs_dup1 and not any(p.startswith("duplicate-url:README.md:" + HFURL) for p in probs_dup1) and tool.scan_file("README.md", URL + " " + HFURL + TAIL)["valid"] is True, probs_dup1)
    # inline fixture: empty-link-text - [](URL) has no link text
    empty = {"README.md": "# T\n[](" + URL + ") [docs](" + HFURL + ")" + TAIL, "ARTIFACTS.md": "# ARTIFACTS\n" + URL + " " + HFURL + TAIL}
    probs_empty = tool.scan_files(empty)[0]
    check("empty-link-text", "empty-link-text:README.md:" + URL in probs_empty and not any(p.startswith("empty-link-text:README.md:" + HFURL) for p in probs_empty) and tool.find_empty_link_text("[](" + URL + ")") == [URL] and tool.find_empty_link_text("[x](" + URL + ")") == [] and tool.find_empty_link_text("[ ](" + URL + ")") == [] and tool.is_empty_link_text("[](" + URL + ")") and not tool.is_empty_link_text("[x](" + URL + ")"), probs_empty)
    # inline fixture: duplicate URLs within one ARTIFACTS.md
    dup_art = {"README.md": GOOD["README.md"], "ARTIFACTS.md": "# ARTIFACTS\n" + URL + " " + URL + " " + HFURL + TAIL}
    probs_dup = tool.scan_files(dup_art)[0]
    check("duplicate-artifacts", "duplicate-url:ARTIFACTS.md:" + URL in probs_dup, probs_dup)
    # inline fixture: placeholder hosts
    ph = {"README.md": "# T\nhttps://example.com/x https://localhost:8000/x https://127.0.0.1/x\n## Untested\nCould not confirm: x.\n", "ARTIFACTS.md": "# ARTIFACTS\nhttps://example.com/x https://localhost:8000/x https://127.0.0.1/x\n## Untested\nCould not confirm: x.\n"}
    probs_ph = tool.scan_files(ph)[0]
    check("placeholder-hosts", "placeholder-host:README.md:https://example.com/x" in probs_ph and "placeholder-host:README.md:https://localhost:8000/x" in probs_ph and "placeholder-host:README.md:https://127.0.0.1/x" in probs_ph and tool.placeholder_host("https://example.com/x") and tool.placeholder_host("http://localhost/x") and tool.placeholder_host("http://127.0.0.1:9000/x") and not tool.placeholder_host(URL), probs_ph)
    # inline fixture: markdown links with unbalanced parentheses
    r1 = tool.scan_file("README.md", "# T\n[x](https://docs.python.org/3/library/os.html\n## Untested\nCould not confirm: x.\n")
    r2 = tool.scan_file("README.md", "# T\n[x](https://docs.python.org/3/library/os.html))\n## Untested\nCould not confirm: x.\n")
    r3 = tool.scan_file("README.md", "# T\n[x](https://docs.python.org/3/library/os.html)\n## Untested\nCould not confirm: x.\n")
    check("unbalanced-paren", any(p.startswith("unbalanced-paren:README.md:") for p in r1["problems"]) and any(p.startswith("unbalanced-paren:README.md:") for p in r2["problems"]) and not any(p.startswith("unbalanced-paren:") for p in r3["problems"]) and tool.find_unbalanced_paren_links("[a](https://docs.python.org/3/") != [], (r1["problems"], r2["problems"], r3["problems"]))
    # inline fixture: plain http:// links
    ins = {"README.md": "# T\nhttp://docs.python.org/3/library/os.html " + URL + " " + HFURL + TAIL, "ARTIFACTS.md": "# ARTIFACTS\nhttp://docs.python.org/3/library/os.html " + URL + " " + HFURL + TAIL}
    probs_ins = tool.scan_files(ins)[0]
    check("insecure-scheme", "insecure-scheme:README.md:http://docs.python.org/3/library/os.html" in probs_ins and tool.is_insecure_scheme("http://x") and not tool.is_insecure_scheme(URL) and not tool.is_insecure_scheme(""), probs_ins)
    # inline fixture: trailing punctuation captured from bare text
    tp = {"README.md": "# T\nSee " + URL + ".\nAlso " + HFURL + ",\n## Untested\nCould not confirm: x.\n", "ARTIFACTS.md": "# ARTIFACTS\n" + URL + ". " + HFURL + "\n## Untested\nCould not confirm: x.\n"}
    probs_tp = tool.scan_files(tp)[0]
    check("trailing-punct", "trailing-punct:README.md:" + URL + "." in probs_tp and "trailing-punct:README.md:" + HFURL + "," in probs_tp and tool.has_trailing_punct(URL + ".") and tool.has_trailing_punct(URL + ",") and not tool.has_trailing_punct(URL) and "trailing-punct:ARTIFACTS.md:" + URL + "." in probs_tp, probs_tp)
    # inline fixture: relative-link-targets classification
    check("relative-link-targets", tool.find_relative_links("[a](docs/page.md) [b](" + URL + ") [c](#sec) [d](mailto:x@example.com) [e](/abs.md) [f](<./sp%20ace.md>) [g]()) == ["docs/page.md", "./sp%20ace.md"] and tool.is_relative_link_target("docs/page.md") and tool.is_relative_link_target("./a.md#top") and not tool.is_relative_link_target(URL) and not tool.is_relative_link_target("#sec") and not tool.is_relative_link_target("/abs.md") and not tool.is_relative_link_target("mailto:a@b.com") and not tool.is_relative_link_target("URL") and not tool.is_relative_link_target(""), tool.find_relative_links("[a](docs/page.md) [b](" + URL + ")"))
    # inline fixture: missing-local-file - in-memory known files
    miss = {"README.md": "# T\n" + URL + " " + HFURL + " [ok](other.md) [gone](gone.md) [anch](other.md#part) [ext](" + URL + ")" + TAIL, "ARTIFACTS.md": "# ARTIFACTS\n" + URL + " " + HFURL + TAIL, "other.md": "# Other\n" + URL + " " + HFURL + TAIL}
    probs_miss = tool.scan_files(miss)[0]
    check("missing-local-file", "missing-local-file:README.md:gone.md" in probs_miss and not any(p.startswith("missing-local-file:README.md:other.md") for p in probs_miss) and not any(p.startswith("missing-local-file:") and p.endswith(":" + URL) for p in probs_miss) and tool.missing_local_files("README.md", "[x](a.md) [y](b.md)", known_files={"a.md"}) == ["missing-local-file:README.md:b.md"] and tool.missing_local_files("README.md", "[x](a.md)") == [], probs_miss)
    # inline fixture: missing-local-file against real temp dir on disk
    with tempfile.TemporaryDirectory() as td2:
        for fn, body in (("README.md", "# T\n[ok](present.md) [gone](gone.md) [sp](my%20file.md) [anch](present.md#s) [code](#x) ` [no](in-code.md) `\n" + URL + " " + HFURL + TAIL), ("present.md", "# P\n" + URL + " " + HFURL + TAIL), ("my file.md", "# S\n" + URL + " " + HFURL + TAIL), ("ARTIFACTS.md", "# ARTIFACTS\n" + URL + " " + HFURL + TAIL)):
            with open(os.path.join(td2, fn), "w", encoding="utf-8") as fh:
                fh.write(body)
        disk_files = {}
        for fn in sorted(os.listdir(td2)):
            with open(os.path.join(td2, fn), encoding="utf-8") as fh:
                disk_files[fn] = fh.read()
        probs_disk = tool.scan_files(disk_files, base_dir=td2)[0]
        check("missing-local-file-tempdir", "missing-local-file:README.md:gone.md" in probs_disk and not any(p.startswith("missing-local-file:README.md:present.md") or p.startswith("missing-local-file:README.md:my%20file.md") or p.startswith("missing-local-file:README.md:in-code.md") for p in probs_disk) and tool.missing_local_files("README.md", disk_files["README.md"], base_dir=td2) == ["missing-local-file:README.md:gone.md"], probs_disk)
    missing_art = {"README.md": GOOD["README.md"], "ARTIFACTS.md": "# ARTIFACTS\n## Untested\nCould not confirm: x.\n"}
    probs2 = tool.scan_files(missing_art)[0]
    check("not-in-artifacts", "not-in-artifacts:" + URL in probs2 and "not-in-artifacts:" + HFURL in probs2, probs2)
    md = tool.render_markdown(GOOD)
    check("render-markdown", md.startswith("# Artifact link lint") and tool.DATASET in md and URL in md and "Valid: True" in md and "- none" in md, md[:120])
    check("render-problems", "Valid: False" in tool.render_markdown(bad) and "## Problems" in tool.render_markdown(bad), tool.render_markdown(bad)[:120])
    check("resolve-input-script-dir", tool.resolve_input("README.md") == os.path.join(HERE, "README.md") if os.path.isfile(os.path.join(HERE, "README.md")) else tool.resolve_input("README.md") == "README.md", tool.resolve_input("README.md"))
    with tempfile.TemporaryDirectory() as td:
        readme_src = os.path.join(HERE, "README.md")
        if os.path.isfile(readme_src):
            shutil.copyfile(readme_src, os.path.join(td, "README.md"))
        else:
            with open(os.path.join(td, "README.md"), "w", encoding="utf-8") as fh:
                fh.write("# T\n" + URL + " " + HFURL + TAIL)
        with open(os.path.join(td, "ARTIFACTS.md"), "w", encoding="utf-8") as fh:
            fh.write(ART_TEXT)
        out = subprocess.run([sys.executable, os.path.join(HERE, "artifact_link_lint.py"), os.path.join(td, "README.md"), os.path.join(td, "ARTIFACTS.md")], capture_output=True, text=True, timeout=30)
        check("cli-files", out.returncode == 0 and tool.DATASET in out.stdout and "README.md" in out.stdout and "ARTIFACTS.md" in out.stdout, (out.returncode, out.stdout[:200], out.stderr[:200]))
        out_rel = subprocess.run([sys.executable, os.path.join(HERE, "artifact_link_lint.py"), "README.md", os.path.join(td, "ARTIFACTS.md")], capture_output=True, text=True, timeout=30, cwd=td)
        check("cli-files-relative-script-dir", out_rel.returncode == 0 and "README.md" in out_rel.stdout, (out_rel.returncode, out_rel.stdout[:200], out_rel.stderr[:200]))
        out2 = subprocess.run([sys.executable, os.path.join(HERE, "artifact_link_lint.py")], capture_output=True, text=True, timeout=30, cwd=td)
        check("cli-default", out2.returncode == 0 and "# Artifact link lint" in out2.stdout, (out2.returncode, out2.stdout[:120]))
        with open(os.path.join(td, "README.md"), "w", encoding="utf-8") as fh:
            fh.write("# T\nhttp://docs.python.org/3/library/os.html " + URL + " " + HFURL + TAIL)
        out3 = subprocess.run([sys.executable, os.path.join(HERE, "artifact_link_lint.py"), "--json", os.path.join(td, "README.md"), os.path.join(td, "ARTIFACTS.md")], capture_output=True, text=True, timeout=30)
        parsed = None
        try:
            parsed = json.loads(out3.stdout)
        except Exception:
            parsed = None
        check("cli-json", out3.returncode == 0 and isinstance(parsed, list) and all(isinstance(p, str) for p in parsed) and any(p.startswith("insecure-scheme:README.md:") for p in parsed), (out3.returncode, out3.stdout[:200], out3.stderr[:200]))
    readme = read("README.md")
    check("readme-usage-untested", "python3 artifact_link_lint.py" in readme and "python3 self_test.py" in readme and "--json" in readme and "insecure-scheme" in readme and "trailing-punct" in readme and "duplicate-url" in readme and "empty-link-text" in readme and "missing-local-file" in readme and "Untested" in readme and "Could not confirm" in readme and tool.DATASET in readme and "agent-memory-lint-fixtures" in readme, readme[:100])
    synth_files = {"README.md": read("README.md") or GOOD["README.md"], "ARTIFACTS.md": ART_TEXT}
    check("artifacts-dataset", tool.DATASET in ART_TEXT and HFURL in ART_TEXT and "artifact_link_lint.py" in ART_TEXT and "self_test.py" in ART_TEXT and "README.md" in ART_TEXT and "ARTIFACTS.md" in ART_TEXT and "Untested" in ART_TEXT and "Could not confirm" in ART_TEXT and "agent-memory-lint-fixtures" in ART_TEXT and tool.scan_files(synth_files)[0] == [], (ART_TEXT[:120], tool.scan_files(synth_files)[0]))
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if all(results) else "self-test: FAILED")
sys.exit(0 if all(results) else 1)
