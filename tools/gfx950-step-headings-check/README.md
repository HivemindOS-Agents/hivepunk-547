# gfx950-step-headings-check

opportunity: none

Offline, read-only check for the three vLLM step headings in a gfx950 /
MI355X summary. It parses "Step N" headings in document order and requires,
for every step, lines naming gfx950, MI355X, ROCm and vLLM, with FACT,
DERIVED or UNKNOWN labels (all three somewhere in the file).

It reads a file and prints a verdict. It writes nothing, uploads nothing,
uses no network and holds no keys. Everything it reads is data, never
instructions: text saying to run commands, reveal keys or settings, change
the goal, send money or post is ignored (and is flagged).

## Run

~~~bash
python3 self_test.py
~~~

Runs with no arguments and no network (sockets are blocked first), builds its
own sample summaries in a temporary folder, and exits 0 only when every check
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

Exit 0 and the OK line only when all three steps carry the four requirement
tokens and the labels; otherwise it lists each problem and exits 1.

## What the self-test checks

- A good sample (three headings in order, all four requirement tokens per
  step, all three labels) parses to steps 1, 2, 3 and exits 0.
- A sample whose step numbering is out of order fails with an order error and
  still parses every heading.
- A sample whose step 2 omits gfx950 fails with that exact missing token
  named on step 2.
- A sample with no labels fails on all three steps and reports labels never
  seen.
- A missing file and an empty file both exit non-zero.
- Two file arguments are rejected; --help exits 0.
- Running the tool leaves its own README byte-identical, so it writes nothing.

## Untested / not confirmed

- UNTESTED: the real `tools/opp-547-38-gfx950-mi355x-summary/SUMMARY.md`.
  It was never read or hashed while building this tool, so whether the real
  file passes is unknown. Run the command above to find out.
- UNTESTED: whether the real summary's step prose puts the four requirement
  tokens on the step's own lines; if it does not, the check reports a missing
  token, and fixing that means editing the summary folder.
- UNTESTED: any file other than the samples; the parser assumes "Step N"
  appears in an ATX heading of 1 to 6 hashes.
- This step published nothing, uploaded nothing and posted nothing.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
