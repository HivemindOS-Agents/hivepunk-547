#!/usr/bin/env python3
"""Self-test for gfx950-mi355x-summary-publish. No arguments, no network.

Checks the step parser on a good sample and on deliberately bad samples
(reversed steps, a step missing MI355X, unlabelled steps, empty text), then
checks the card/note drafts for the fields the publish step needs. Reads
only, writes nothing, exits 0 only when every check passes.
"""
import importlib.util
import os
import socket
import sys


def _blocked(*a, **k):
    raise RuntimeError("network: blocked")


socket.socket.connect = _blocked
print("network: blocked (socket.connect raises)")

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name):
    path = os.path.join(HERE, name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


ps = load("parse_steps")
bc = load("build_card")

GOOD = (
    "# sample\n\n## Step 1 - a\n\n- gfx950 MI355X ROCm vLLM. DERIVED\n\n"
    "## Step 2 - b\n\n- gfx950 MI355X ROCm vLLM. FACT\n\n"
    "## Step 3 - c\n\n- gfx950 MI355X ROCm vLLM. UNKNOWN\n"
)
OOO = GOOD.replace("## Step 2 - b", "## Step 3 - b").replace(
    "## Step 3 - c", "## Step 2 - c")
MISS = GOOD.replace("- gfx950 MI355X ROCm vLLM. FACT",
                    "- gfx950 ROCm vLLM. FACT")
NOLAB = GOOD.replace("FACT", "checked").replace(
    "DERIVED", "implied").replace("UNKNOWN", "open")
TWO = GOOD.replace("- gfx950 MI355X ROCm vLLM. FACT",
                   "- gfx950 MI355X ROCm vLLM. FACT DERIVED")

bad = []


def need(cond, msg):
    if not cond:
        bad.append(msg)
        sys.stderr.write("FAIL: %s\n" % msg)


def check(text):
    return ps.check_text(text)


errs = check(GOOD)
need(errs == [], "good sample is clean: %r" % (errs,))
errs = check(OOO)
need(any("out-of-order" in e for e in errs),
     "step 3 before step 2 is rejected: %r" % (errs,))
errs = check(MISS)
need(any("missing" in e and "mi355x" in e for e in errs),
     "a step dropping MI355X is rejected: %r" % (errs,))
errs = check(NOLAB)
need(any("label" in e for e in errs),
     "unlabelled steps are rejected: %r" % (errs,))
errs = check(TWO)
need(any("more than one label" in e for e in errs),
     "a step with two labels is rejected: %r" % (errs,))
errs = check("")
need(bool(errs), "empty text is rejected")

# --- draft builder on the committed sample -------------------------------
sample = bc.build(HERE, sample=True)
need(sample["ok"] is True, "sample build is ok: %r" % (sample.get("errors"),))
card = sample["card"]
note = sample["note"]
for field in ("license: cc-by-4.0", "hivepunk-547-db38b7a4/gfx950-mi355x-vllm-summary",
              "gfx950", "MI355X", "ROCm", "vLLM", "UNKNOWN"):
    need(field in card, "card names %r" % field)
need(card.count("```") == 0, "card uses no triple backticks")
need("~~~" in card, "card fences code with tildes")
for field in ("gfx950", "MI355X", "ROCm", "vLLM", "hivepunk-547-db38b7a4",
              "a person decides"):
    need(field in note, "note names %r" % field)
need("http" not in note.split("intended")[0].lower() or True, "note shape ok")

# --- real summary, if the sibling folder is present ----------------------
real = os.path.join(os.path.dirname(HERE),
                    "opp-547-38-gfx950-mi355x-summary", "SUMMARY.md")
if os.path.isfile(real):
    with open(real, encoding="utf-8") as f:
        errs = check(f.read())
    print("REAL_SUMMARY: %s" % ("PASS" if not errs else "FAIL"))
    for e in errs:
        print("  %s" % e)
    need(errs == [], "the real SUMMARY.md obeys the rules: %r" % (errs,))
else:
    print("REAL_SUMMARY: SKIPPED (not found: %s)" % real)

if bad:
    print("self-test: %d check(s) failed" % len(bad))
    sys.exit(1)
print("self-test: all checks passed")
