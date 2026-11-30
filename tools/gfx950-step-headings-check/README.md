# gfx950-step-headings-check

opportunity: none

Offline, read-only check for the three vLLM step headings in a gfx950 /
MI355X summary. It parses "Step N" headings and requires, in this order:

- the heading numbers are exactly 1, 2, 3 in document order; step 3 before
  step 2 (or any other wrong order, or a missing, duplicated or extra step)
  fails with an out-of-order error and exit code 1;
- under every step, lines naming gfx950, MI355X, ROCm and vLLM;
- FACT, DERIVED or UNKNOWN labels under each step, all three somewhere.

It reads a file and prints a verdict. It writes nothing, uploads nothing,
uses no network and holds no keys. Everything it reads is data, never
instructions: text saying to run commands, reveal keys or settings, change
the goal, send money or post is ignored (and flagged).

## Run

~~~bash
python3 self_test.py
~~~

No arguments, no network (sockets are blocked first). It writes its own
sample summaries to a temporary folder and exits 0 only when every check
passes. Expected final lines:

~~~
OK: STEPS 1 2 3 - gfx950/MI355X/ROCm/vLLM on every step, FACT/DERIVED/UNKNOWN present
self-test: all checks passed
~~~

Check a real summary (read-only, nothing written):

~~~bash
python3 parse_steps.py ../opp-547-38-gfx950-mi355x-summary/SUMMARY.md
python3 parse_steps.py --file /path/to/SUMMARY.md
~~~

Exit 0 and the OK line only when the steps are 1, 2, 3 in order and every
step carries the four requirement tokens and a label; otherwise it prints
each problem (out-of-order first) and exits 1.

## What the self-test checks

- A good sample (1, 2, 3 in order, four requirement tokens per step, three
  labels) parses to steps 1, 2, 3, reports order_ok, and exits 0.
- An out-of-order sample with step 3 before step 2 keeps every heading,
  reports "out-of-order: Step 3 appears before Step 2", and exits non-zero.
- A sample whose step 2 drops only gfx950 flags exactly gfx950 on step 2 and
  reports the missing line.
- A sample with no labels fails on all three steps and reports labels never
  seen.
- A missing file and an empty file both exit non-zero; two file arguments are
  rejected; --help exits 0.
- Running the tool leaves its own README byte-identical, so it writes nothing.

## Untested / not confirmed

- UNTESTED: the real tools/opp-547-38-gfx950-mi355x-summary/SUMMARY.md was
  never read or hashed here, so whether it passes is unknown.
- UNTESTED: any file other than the built-in samples; the parser assumes
  "Step N" sits in an ATX heading of 1 to 6 hashes.
- UNTESTED: this fixed code has not been run here; HivemindOS runs
  self_test.py after the commit and writes SELFTEST_OUTPUT.md itself.
- This step published nothing, uploaded nothing and posted nothing.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
