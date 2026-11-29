#!/usr/bin/env python3
"""Self-test for gfx950-mi355x-publish-note. No args, no network.

Run alone from inside this folder. Blocks sockets first, builds its own
sample target folder in a temporary directory, runs this folder's own
publish_note.py, verify_upload.py, record_run.py and check_manifest_format.py
on sample data, and compares what comes out with what should come out.
Covers manifest checks, announcement first sentence, broken sample
rejection, Hub-copy verification (match, one-byte drift, missing file,
extra file, missing folder), the record run (passing run writes
manifest/log/ARTIFACTS entry and leaves SUMMARY.md/README.md unchanged;
failing self-test writes no passing entry), and the manifest-format checker
(sorted filename+bytes+sha256 lines, unsorted/missing-bytes/bad-sha256/wrong
dataset/drifted-lines rejection). Exits 0 only when every check passes.
"""
import importlib.util
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile


def _raise_connect(*a, **k):
    raise RuntimeError("network: blocked (socket.connect raises)")


socket.socket.connect = _raise_connect
print("network: blocked (socket.connect raises)")
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

FAILED = []


def fail(msg):
    FAILED.append(msg)
    sys.stderr.write("FAIL: %s\n" % msg)


def need(cond, msg):
    if not cond:
        fail(msg)
    return bool(cond)


def load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


pn = load("publish_note")
vu = load("verify_upload")
rr = load("record_run")
cmf = load("check_manifest_format")
GOOD_SUMMARY = """# gfx950 / MI355X vLLM steps

Three proposed steps for the gfx950 / MI355X path.

## Step 1 - runtime and driver check

- vLLM needs a ROCm runtime before the kernel work starts. UNKNOWN
- The gfx950 lane is the target of step 1. DERIVED
- FACT: the ask is issue 515: https://github.com/example/issue/515

## Step 2 - kernel and precision path

- The kernel path is decided before throughput work. DERIVED
- FACT: gfx950 kernels differ from the older lanes.

## Step 3 - throughput and training configuration

- Throughput is measured after steps 1 and 2 pass. DERIVED
- The training configuration is not yet read. UNKNOWN
"""
GOOD_README = """# gfx950-mi355x-vllm-summary

Untested: nothing here was run against hardware.
Upload only SUMMARY.md and README.md to
hivepunk-547-db38b7a4/gfx950-mi355x-vllm-summary.
"""
BAD_SUMMARY = """# gfx950 / MI355X vLLM steps

## Step 1 - runtime and driver check

- This bullet carries no label at all.

## Step 2 - kernel and precision path

- FACT: fine.

## Step 3 - throughput and training configuration

- UNKNOWN: fine.
"""


def write_sample(root, summary, readme):
    os.makedirs(root, exist_ok=True)
    with open(os.path.join(root, "SUMMARY.md"), "w", encoding="utf-8") as f:
        f.write(summary)
    with open(os.path.join(root, "README.md"), "w", encoding="utf-8") as f:
        f.write(readme)


def run_tool(script, *args):
    return subprocess.run([sys.executable, os.path.join(HERE, script)] + list(args), capture_output=True, text=True, timeout=90, cwd=HERE)


def main():
    tmp = tempfile.mkdtemp(prefix="gfx950-publish-note-")
    try:
        good = os.path.join(tmp, "good")
        bad = os.path.join(tmp, "bad")
        write_sample(good, GOOD_SUMMARY, GOOD_README)
        write_sample(bad, BAD_SUMMARY, GOOD_README)
        rows = pn.manifest(good)
        need([r["path"] for r in rows] == pn.PUBLISH_SET, "manifest lists exactly the publish set")
        need(all(len(r["sha256"]) == 64 for r in rows), "every publish file has a full sha256")
        errors, info = pn.check_summary(GOOD_SUMMARY)
        need(errors == [], "good sample has no rule errors: %r" % (errors,))
        need(all(info["steps"].values()), "all three step headings seen")
        need(info["unlabelled"] == 0, "no unlabelled claim bullet in good sample")
        need(pn.check_readme(GOOD_README) == [], "good README passes")
        note = pn.announcement(rows)
        first_line = note.splitlines()[0]
        need(first_line.startswith(pn.DATASET_TITLE), "first line opens with the dataset title")
        need(pn.DATASET_REPO_ID in first_line, "first line carries the repo id")
        need(pn.compare_manifest(rows, rows) == [], "matching manifest has no drift")
        drift = [dict(r) for r in rows]; drift[0]["sha256"] = "0" * 64
        need(any("SUMMARY.md sha256 drift" in e for e in pn.compare_manifest(rows, drift)), "changed sha256 reported")
        bad_errors, bad_info = pn.check_summary(BAD_SUMMARY)
        need(bad_errors and bad_info["unlabelled"] >= 1, "broken sample rejected")
        p = run_tool("publish_note.py", good)
        need(p.returncode == 0, "publish CLI exit 0 on good sample")
        need("ready: upload only SUMMARY.md and README.md exactly as on disk" in p.stdout, "CLI prints ready line")
        for r in rows:
            need(r["sha256"] in p.stdout, "CLI prints sha256 for %s" % r["path"])
        mpath = os.path.join(tmp, "upload_manifest.json")
        pw = run_tool("publish_note.py", good, "--write-manifest", mpath)
        need(pw.returncode == 0 and os.path.isfile(mpath), "manifest written")
        need(run_tool("publish_note.py", good, "--manifest", mpath).returncode == 0, "CLI passes with matching manifest")
        with open(os.path.join(good, "SUMMARY.md"), "a", encoding="utf-8") as f:
            f.write("x")
        pd = run_tool("publish_note.py", good, "--manifest", mpath)
        need(pd.returncode != 0 and "drift" in (pd.stdout + pd.stderr), "one-byte change caught")
        with open(os.path.join(good, "SUMMARY.md"), "w", encoding="utf-8") as f:
            f.write(GOOD_SUMMARY)
        need(run_tool("publish_note.py", bad).returncode != 0, "CLI non-zero on broken sample")
        need(run_tool("publish_note.py", os.path.join(tmp, "nope")).returncode != 0, "CLI non-zero on missing folder")
        hub = os.path.join(tmp, "hub")
        write_sample(hub, GOOD_SUMMARY, GOOD_README)
        verr, vrows = vu.verify(mpath, hub)
        need(verr == [], "verify_upload module accepts faithful hub copy: %r" % (verr,))
        need([r["path"] for r in vrows] == pn.PUBLISH_SET, "verify_upload rows are publish set")
        need(vrows[0]["sha256"] == rows[0]["sha256"], "hub SUMMARY sha256 matches manifest")
        pv = run_tool("verify_upload.py", "--manifest", mpath, "--hub", hub)
        need(pv.returncode == 0 and "MATCH" in pv.stdout, "verify CLI MATCH on faithful copy: %s" % pv.stdout)
        with open(os.path.join(hub, "SUMMARY.md"), "a", encoding="utf-8") as f:
            f.write("x")
        pd2 = run_tool("verify_upload.py", "--manifest", mpath, "--hub", hub)
        need(pd2.returncode != 0 and "SUMMARY.md sha256 drift" in (pd2.stdout + pd2.stderr), "verify CLI catches one-byte drift")
        write_sample(hub, GOOD_SUMMARY, GOOD_README)
        os.remove(os.path.join(hub, "README.md"))
        pm = run_tool("verify_upload.py", "--manifest", mpath, "--hub", hub)
        need(pm.returncode != 0 and "missing README.md" in (pm.stdout + pm.stderr), "verify CLI catches missing file")
        write_sample(hub, GOOD_SUMMARY, GOOD_README)
        with open(os.path.join(hub, "extra.txt"), "w", encoding="utf-8") as f:
            f.write("extra")
        pe = run_tool("verify_upload.py", "--manifest", mpath, "--hub", hub)
        need(pe.returncode != 0 and "extra file" in (pe.stdout + pe.stderr), "verify CLI catches extra file")
        os.remove(os.path.join(hub, "extra.txt"))
        need(run_tool("verify_upload.py", "--manifest", mpath, "--hub", hub).returncode == 0, "verify CLI passes again after cleanup")
        pf = run_tool("verify_upload.py", "--manifest", mpath, "--hub", os.path.join(tmp, "no-hub"))
        need(pf.returncode != 0 and "hub folder not found" in (pf.stdout + pf.stderr), "verify CLI rejects missing hub folder")
        need(run_tool("verify_upload.py", "--manifest", os.path.join(tmp, "no.json"), "--hub", hub).returncode != 0, "verify CLI rejects missing manifest")
        # check_manifest_format: sorted filename / bytes / sha256 lines
        snap = rr.snapshot(good)
        sorted_rows = [{"path": name, "bytes": snap[name]["bytes"], "sha256": snap[name]["sha256"]} for name in ["README.md", "SUMMARY.md"]]
        good_payload = {"dataset": cmf.DATASET_REPO_ID, "files": sorted_rows}
        cerr, crows = cmf.validate_manifest(good_payload)
        need(cerr == [], "format checker accepts sorted filename+bytes+sha256 manifest: %r" % (cerr,))
        need(cmf.format_lines(crows) == ["README.md %s %s" % (snap["README.md"]["bytes"], snap["README.md"]["sha256"]), "SUMMARY.md %s %s" % (snap["SUMMARY.md"]["bytes"], snap["SUMMARY.md"]["sha256"])], "format lines are sorted filename bytes sha256")
        need(cmf.parse_lines("\n".join(cmf.format_lines(crows))) == crows, "format lines round-trip")
        unsorted_payload = {"dataset": cmf.DATASET_REPO_ID, "files": list(reversed(sorted_rows))}
        need(any("sorted by filename" in e for e in cmf.validate_manifest(unsorted_payload)[0]), "format checker rejects unsorted files")
        missing_bytes = {"dataset": cmf.DATASET_REPO_ID, "files": [{"path": r["path"], "sha256": r["sha256"]} for r in sorted_rows]}
        need(any("bytes must be" in e for e in cmf.validate_manifest(missing_bytes)[0]), "format checker rejects missing bytes")
        bad_sha = {"dataset": cmf.DATASET_REPO_ID, "files": [dict(sorted_rows[0], sha256="XYZ"), sorted_rows[1]]}
        need(any("sha256 must be" in e for e in cmf.validate_manifest(bad_sha)[0]), "format checker rejects bad sha256")
        wrong_dataset = {"dataset": "other/repo", "files": sorted_rows}
        need(any("dataset mismatch" in e for e in cmf.validate_manifest(wrong_dataset)[0]), "format checker rejects wrong dataset")
        cman = os.path.join(tmp, "sorted_manifest.json")
        with open(cman, "w", encoding="utf-8") as f:
            json.dump(good_payload, f)
        cline = os.path.join(tmp, "manifest.txt")
        with open(cline, "w", encoding="utf-8") as f:
            f.write("\n".join(cmf.format_lines(sorted_rows)) + "\n")
        pc = run_tool("check_manifest_format.py", "--manifest", cman, "--target", good, "--lines", cline)
        need(pc.returncode == 0 and "MATCH: manifest lines" in pc.stdout, "format CLI MATCH on sorted sample: %s" % pc.stdout)
        with open(cline, "a", encoding="utf-8") as f:
            f.write("README.md 0 " + "0" * 64 + "\n")
        pcd = run_tool("check_manifest_format.py", "--manifest", cman, "--lines", cline)
        need(pcd.returncode != 0 and "lines file drift" in (pcd.stdout + pcd.stderr), "format CLI catches drifted lines file")
        need(run_tool("check_manifest_format.py", "--manifest", os.path.join(tmp, "no.json")).returncode != 0, "format CLI rejects missing manifest")
        need(run_tool("check_manifest_format.py").returncode != 0, "format CLI requires --manifest")
        # record_run on sample data, using trivial self-test scripts to avoid recursion
        ok_script = os.path.join(tmp, "ok_selftest.py")
        with open(ok_script, "w", encoding="utf-8") as f:
            f.write("import sys; print('self-test: all checks passed'); sys.exit(0)\n")
        fail_script = os.path.join(tmp, "fail_selftest.py")
        with open(fail_script, "w", encoding="utf-8") as f:
            f.write("import sys; print('nope'); sys.exit(1)\n")
        rtarget = os.path.join(tmp, "record_target")
        write_sample(rtarget, GOOD_SUMMARY, GOOD_README)
        before = rr.snapshot(rtarget)
        rman = os.path.join(tmp, "rec_manifest.json")
        rlog = os.path.join(tmp, "SELFTEST_OUTPUT.md")
        rart = os.path.join(tmp, "ARTIFACTS.md")
        rc, rinfo = rr.record_run(rtarget, rman, rlog, rart, ok_script)
        need(rc == 0, "record_run passes on good sample with passing self-test: %r" % (rinfo,))
        need(os.path.isfile(rman) and os.path.isfile(rlog), "record_run wrote manifest and log")
        need(rr.snapshot(rtarget) == before, "record_run left SUMMARY.md/README.md unchanged")
        with open(rlog, encoding="utf-8") as f:
            need("all checks passed" in f.read(), "record log records passing self-test")
        with open(rman, encoding="utf-8") as f:
            payload = json.load(f)
        need(payload["files"][0]["sha256"] == before["SUMMARY.md"]["sha256"], "record manifest hash matches snapshot")
        with open(rart, encoding="utf-8") as f:
            art = f.read()
        need(rr.DATASET_REPO_ID in art and before["SUMMARY.md"]["sha256"] in art, "ARTIFACTS entry records dataset and hash")
        need("UNTESTED upload" in art, "ARTIFACTS entry marks upload untested")
        rman2 = os.path.join(tmp, "rec_manifest2.json")
        rlog2 = os.path.join(tmp, "SELFTEST2.md")
        rc2, rinfo2 = rr.record_run(rtarget, rman2, rlog2, rart, fail_script)
        need(rc2 != 0, "record_run fails when self-test fails")
        need(os.path.isfile(rlog2), "failing record_run still writes log")
        with open(rart, encoding="utf-8") as f:
            need(f.read() == art, "failing record_run adds no ARTIFACTS entry")
        need(run_tool("record_run.py", os.path.join(tmp, "no-target"), "--manifest", os.path.join(tmp, "x.json"), "--log", os.path.join(tmp, "x.log"), "--artifacts", os.path.join(tmp, "x.md"), "--self-test-script", ok_script).returncode != 0, "record_run CLI rejects missing target")
        for line in p.stdout.strip().splitlines():
            print(line)
        print(pv.stdout.strip().splitlines()[-2])
        print(pc.stdout.strip().splitlines()[-1])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if FAILED:
        sys.stderr.write("self-test: %d check(s) failed\n" % len(FAILED))
        return 1
    print("sample: %s" % pn.DATASET_REPO_ID)
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
