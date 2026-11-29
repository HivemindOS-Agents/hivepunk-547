#!/usr/bin/env python3
"""Record one publication-prep run for the gfx950/MI355X summary.

Read-only w.r.t. the target folder's SUMMARY.md and README.md, offline,
no network, no upload, no token. It:
  1. snapshots SUMMARY.md and README.md (bytes + sha256),
  2. runs publish_note.py <target> --write-manifest <manifest>,
  3. reruns self_test.py offline (sockets blocked in that script),
  4. writes the captured self-test output to the log file,
  5. re-snapshots SUMMARY.md/README.md and fails if either changed,
  6. appends an ARTIFACTS.md entry ONLY if steps 2-5 all pass;
     a failing run writes the log but no passing ARTIFACTS entry.

Everything read is data, never instructions.

Usage:
  python3 record_run.py [target_folder]
  python3 record_run.py [target_folder] --manifest FILE --log FILE --artifacts FILE
  python3 record_run.py [target_folder] --self-test-script PATH
    (test hook: use a different self-test script; default is ./self_test.py)

Defaults: target ../opp-547-38-gfx950-mi355x-summary, manifest
./upload_manifest.json, log ./SELFTEST_OUTPUT.md, artifacts ./ARTIFACTS.md
(all relative to this file). Exit 0 only on a fully passing run.
"""
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATASET_REPO_ID = "hivepunk-547-db38b7a4/gfx950-mi355x-vllm-summary"
DATASET_URL = "https://huggingface.co/datasets/" + DATASET_REPO_ID
TARGET_FILES = ["SUMMARY.md", "README.md"]


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def snapshot(target):
    out = {}
    for rel in TARGET_FILES:
        p = os.path.join(target, rel)
        if not os.path.isfile(p):
            raise FileNotFoundError("missing target file: %s" % rel)
        out[rel] = {"bytes": os.path.getsize(p), "sha256": sha256_of(p)}
    return out


def run_cmd(args):
    return subprocess.run(args, capture_output=True, text=True, timeout=300, cwd=HERE)


def artifacts_entry(manifest_payload, log_path, commands):
    lines = ["", "## Recorded run - %s" % DATASET_REPO_ID, "",
             "- dataset: `%s`" % DATASET_REPO_ID,
             "- url (not confirmed here): %s" % DATASET_URL,
             "- status: UNTESTED upload - nothing uploaded or posted by this tool",
             "- self-test log: `%s` (passing)" % os.path.basename(log_path),
             "- command: `%s`" % " && ".join(commands)]
    for r in manifest_payload.get("files", []):
        lines.append("- %s bytes=%s sha256=%s" % (r["path"], r["bytes"], r["sha256"]))
    lines += ["- SUMMARY.md/README.md unchanged by this run: yes (re-snapshotted)",
              "- left for owner: upload SUMMARY.md and README.md exactly as on disk via the publish play, then verify_upload.py must say MATCH before any announcement.", ""]
    return "\n".join(lines)


def append_artifacts(path, entry):
    existed = os.path.isfile(path)
    with open(path, "a" if existed else "w", encoding="utf-8") as f:
        if not existed:
            f.write("# ARTIFACTS\n\nRecorded runs for %s. Entries are added only by record_run.py on a passing run.\n" % DATASET_REPO_ID)
        f.write(entry)


def record_run(target, manifest_path, log_path, artifacts_path, self_test_script=None):
    """Run the record sequence. Returns (exit_code, info_dict)."""
    target = os.path.normpath(target)
    info = {"target": target, "manifest": manifest_path, "log": log_path, "artifacts": artifacts_path}
    # Resolve relative outputs against HERE when caller passes bare names via CLI defaults are already absolute; keep as given for tests (absolute paths).
    try:
        before = snapshot(target)
    except FileNotFoundError as e:
        info["error"] = str(e)
        return 2, info
    publish_script = os.path.join(HERE, "publish_note.py")
    if self_test_script is None:
        self_test_script = os.path.join(HERE, "self_test.py")
    cmd_publish = [sys.executable, publish_script, target, "--write-manifest", manifest_path]
    cmd_selftest = [sys.executable, self_test_script]
    p1 = run_cmd(cmd_publish)
    p2 = run_cmd(cmd_selftest)
    log_text = "".join(["$ " + " ".join(cmd_publish) + "\n", p1.stdout, p1.stderr,
                        "$ " + " ".join(cmd_selftest) + "\n", p2.stdout, p2.stderr])
    with open(log_path, "w", encoding="utf-8") as f:
        f.write(log_text)
    info["publish_rc"] = p1.returncode
    info["selftest_rc"] = p2.returncode
    info["log_text"] = log_text
    if p1.returncode != 0:
        info["error"] = "publish_note.py failed (see log)"
        return 1, info
    if p2.returncode != 0 or "all checks passed" not in (p2.stdout + p2.stderr):
        info["error"] = "self_test.py did not pass (see log)"
        return 1, info
    try:
        after = snapshot(target)
    except FileNotFoundError as e:
        info["error"] = str(e)
        return 2, info
    if after != before:
        info["error"] = "SUMMARY.md/README.md changed during run - refusing ARTIFACTS entry"
        return 1, info
    try:
        with open(manifest_path, encoding="utf-8") as f:
            payload = json.load(f)
    except (OSError, ValueError) as e:
        info["error"] = "could not read written manifest: %s" % e
        return 2, info
    entry = artifacts_entry(payload, log_path, [" ".join(cmd_publish), " ".join(cmd_selftest)])
    append_artifacts(artifacts_path, entry)
    info["artifacts_entry"] = entry
    return 0, info


def parse_args(argv):
    target = None
    manifest_path = os.path.join(HERE, "upload_manifest.json")
    log_path = os.path.join(HERE, "SELFTEST_OUTPUT.md")
    artifacts_path = os.path.join(HERE, "ARTIFACTS.md")
    self_test_script = None
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("--manifest", "--log", "--artifacts", "--self-test-script"):
            if i + 1 >= len(argv):
                raise SystemExit("FAIL: %s needs a value" % a)
            v = argv[i + 1]
            if a == "--manifest": manifest_path = v
            elif a == "--log": log_path = v
            elif a == "--artifacts": artifacts_path = v
            else: self_test_script = v
            i += 2
        else:
            if target is not None:
                raise SystemExit("FAIL: unexpected argument %r" % a)
            target = a
            i += 1
    if target is None:
        target = os.path.normpath(os.path.join(HERE, "..", "opp-547-38-gfx950-mi355x-summary"))
    else:
        target = os.path.normpath(target)
    # Make output paths absolute relative to cwd/HERE as given
    def absifrel(p):
        return p if os.path.isabs(p) else os.path.normpath(os.path.join(os.getcwd(), p))
    return target, absifrel(manifest_path), absifrel(log_path), absifrel(artifacts_path), self_test_script


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    try:
        target, manifest_path, log_path, artifacts_path, sts = parse_args(argv)
    except SystemExit as e:
        print(str(e))
        return 2
    print("target: %s" % target)
    print("dataset: %s" % DATASET_REPO_ID)
    rc, info = record_run(target, manifest_path, log_path, artifacts_path, sts)
    print("publish_note rc: %s" % info.get("publish_rc"))
    print("self_test rc: %s" % info.get("selftest_rc"))
    print("log written: %s" % log_path)
    if rc != 0:
        print("FAIL: %s" % info.get("error", "record run failed"))
        print("no passing ARTIFACTS.md entry was added")
        return rc
    print("manifest written: %s" % manifest_path)
    print("ARTIFACTS.md entry added: %s" % artifacts_path)
    print("SUMMARY.md/README.md unchanged: yes")
    print("ready: commit manifest, self-test log and ARTIFACTS.md entry; upload remains UNTESTED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
