#!/usr/bin/env python3
"""Self-test for gfx950-step-headings-check. No arguments, no network.

Run alone from inside this folder: it blocks sockets first, imports this
folder's own parse_steps.py, and drives it over samples written to a
temporary directory, comparing what comes out with what should. It never
reads the real summary folder, never writes to it, and reaches nothing
outside this folder plus a temporary directory. Exit 0 only when every check
passes.
"""
import hashlib
import importlib.util
import os
import shutil
import socket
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


spec = importlib.util.spec_from_file_location(
    "parse_steps", os.path.join(HERE, "parse_steps.py"))
ps = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ps)

GOOD = """# gfx950 / MI355X vLLM steps

## Step 1 - runtime check

- vLLM needs a ROCm runtime on gfx950 / MI355X first. FACT
- The lane order is read from the issue. DERIVED

## Step 2 - kernel path

- gfx950 kernels run under ROCm with vLLM MI355X. UNKNOWN
- Kernel work waits on step 1. DERIVED

## Step 3 - throughput

- Throughput on MI355X under ROCm vLLM gfx950 comes last. DERIVED
- Training config not read yet. UNKNOWN
"""

# Step 3 physically before step 2: must be an out-of-order failure.
OUT_OF_ORDER = """# gfx950 / MI355X vLLM steps

## Step 1 - runtime check

- vLLM needs a ROCm runtime on gfx950 / MI355X first. FACT
- The lane order is read from the issue. DERIVED

## Step 3 - throughput

- Throughput on MI355X under ROCm vLLM gfx950 comes last. DERIVED
- Training config not read yet. UNKNOWN

## Step 2 - kernel path

- gfx950 kernels run under ROCm with vLLM MI355X. UNKNOWN
- Kernel work waits on step 1. DERIVED
"""

# Step 2 keeps mi355x/rocm/vllm and drops only gfx950.
MISSING_REQ = GOOD.replace(
    "- gfx950 kernels run under ROCm with vLLM MI355X. UNKNOWN",
    "- MI355X kernels run under ROCm with vLLM. UNKNOWN")

NO_LABELS = GOOD.replace("FACT", "checked").replace(
    "DERIVED", "implied").replace("UNKNOWN", "open")

OK_LINE = ("OK: STEPS 1 2 3 - gfx950/MI355X/ROCm/vLLM on every step, "
           "FACT/DERIVED/UNKNOWN present")


def write(tmp, name, text):
    p = os.path.join(tmp, name)
    with open(p, "w", encoding="utf-8") as f:
        f.write(text)
    return p


def main():
    tmp = tempfile.mkdtemp(prefix="gfx950-steps-")
    try:
        good_path = write(tmp, "SUMMARY.md", GOOD)
        steps, errors = ps.check_file(good_path)
        need(errors == [], "good sample has no errors: %r" % (errors,))
        need([s["number"] for s in steps] == [1, 2, 3],
             "good sample steps are 1, 2, 3 in order")
        for s in steps:
            need(s["missing"] == [],
                 "Step %d has all four requirement tokens" % s["number"])
            need(s["labels"], "Step %d carries a label" % s["number"])
        _e, info = ps.check_steps(ps.parse_steps(GOOD)[0])
        need(info["order_ok"] is True, "good sample order_ok is True")
        need(info["labels_seen"] == ["DERIVED", "FACT", "UNKNOWN"],
             "all three labels seen across the file: %r" % (info,))
        need(ps.main([good_path]) == 0, "good sample exits 0")

        ooo_path = write(tmp, "out_of_order.md", OUT_OF_ORDER)
        ooo_steps, ooo_errors = ps.check_file(ooo_path)
        need([s["number"] for s in ooo_steps] == [1, 3, 2],
             "out-of-order sample still parses every heading: %r"
             % ([s["number"] for s in ooo_steps],))
        need(any("out-of-order" in e for e in ooo_errors),
             "out-of-order sample reports an out-of-order error: %r"
             % (ooo_errors,))
        need(any("Step 3 appears before Step 2" in e for e in ooo_errors),
             "out-of-order error names Step 3 before Step 2: %r"
             % (ooo_errors,))
        need(ps.main([ooo_path]) != 0, "out-of-order sample exits non-zero")

        miss_path = write(tmp, "missing_req.md", MISSING_REQ)
        miss_steps, miss_errors = ps.check_file(miss_path)
        need(miss_steps[1]["missing"] == ["gfx950"],
             "missing-requirement sample flags only gfx950 on Step 2: %r"
             % (miss_steps[1]["missing"],))
        need(any("Step 2 is missing requirement" in e for e in miss_errors),
             "missing-requirement sample reports the missing line: %r"
             % (miss_errors,))
        need(ps.main([miss_path]) != 0,
             "missing-requirement sample exits non-zero")

        lab_path = write(tmp, "no_labels.md", NO_LABELS)
        lab_steps, lab_errors = ps.check_file(lab_path)
        need(len([e for e in lab_errors
                  if "no FACT/DERIVED/UNKNOWN label" in e]) == 3,
             "unlabelled sample flags all three steps: %r" % (lab_errors,))
        need(any("never appears" in e for e in lab_errors),
             "unlabelled sample reports labels never seen")
        need(ps.main([lab_path]) != 0, "unlabelled sample exits non-zero")

        need(ps.main([os.path.join(tmp, "nope.md")]) != 0,
             "missing file exits non-zero")
        empty_path = write(tmp, "empty.md", "")
        need(ps.main([empty_path]) != 0, "empty file exits non-zero")
        need(ps.main([good_path, "extra"]) != 0, "two file arguments rejected")
        need(ps.main(["--help"]) == 0, "--help exits 0")

        readme = os.path.join(HERE, "README.md")
        before = (hashlib.sha256(open(readme, "rb").read()).hexdigest()
                  if os.path.isfile(readme) else None)
        ps.main([good_path])
        ps.check_file(good_path)
        after = (hashlib.sha256(open(readme, "rb").read()).hexdigest()
                 if os.path.isfile(readme) else None)
        need(before == after, "tool wrote nothing (README hash unchanged)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if FAILED:
        sys.stderr.write("self-test: %d check(s) failed\n" % len(FAILED))
        return 1
    print(OK_LINE)
    print("self-test: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
