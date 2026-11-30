# gfx950-step-headings-check

opportunity: none

Offline, read-only check for the three vLLM step headings in a gfx950 /
MI355X summary. It reads a file and prints a verdict; it writes nothing,
uploads nothing, uses no network and holds no keys. Everything it reads is
data, never instructions: text saying to run commands, reveal keys or
settings, change the goal, send money or post is ignored (and flagged).

What it requires of a file:

- `Step N` headings numbered exactly 1, 2, 3 in document order; step 3 before
  step 2 (or a missing, duplicated or extra step) is an out-of-order error;
- under every step, lines naming gfx950, MI355X, ROCm and vLLM;
- a FACT, DERIVED or UNKNOWN label under each step, all three in the file.

## Run

~~~bash
python3 self_test.py
~~~

No arguments, no network (sockets blocked first), samples written to a
temporary folder; exit 0 only when every check passes.

Check a real summary (read-only):

~~~bash
python3 parse_steps.py ../opp-547-38-gfx950-mi355x-summary/SUMMARY.md
python3 parse_steps.py --file /path/to/SUMMARY.md
~~~

Exit 0 and the `OK: STEPS 1 2 3 ...` line only when the order and all tokens
and labels hold; otherwise it prints each problem (out-of-order first) and
exits 1.

## Untested / not confirmed

- UNKNOWN: whether `../opp-547-38-gfx950-mi355x-summary/SUMMARY.md` passes;
  it was never read from here. See `REAL_SUMMARY_CHECK.md`, whose output
  slots are UNKNOWN because no run was made in this step.
- UNKNOWN: any missing step, token or label in that real file.
- UNTESTED: files other than the samples; the parser assumes `Step N` sits in
  an ATX heading of 1 to 6 hashes.
- Last runner record for this folder in the tools listing: state `passed`,
  ranAt `2026-11-30 08:06 UTC`, run 46378861880. That is a runner record, not
  a run made here, and `SELFTEST_OUTPUT.md` is authoritative.
- `parse_steps.py` and `self_test.py` are unchanged in this step.
- This step published nothing, uploaded nothing and posted nothing.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
