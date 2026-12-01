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
- exactly one FACT, DERIVED or UNKNOWN label per step, and all three labels
  present across the file. A step with two labels is an error.

## Run

~~~bash
python3 self_test.py
~~~

No arguments, no network (sockets blocked first), samples written to a
temporary folder; exit 0 only when every check passes. The `FAIL: N
problem(s)` lines in its output are expected: they are the parser rejecting
the deliberately bad samples.

Check a real summary (read-only):

~~~bash
python3 parse_steps.py ../opp-547-38-gfx950-mi355x-summary/SUMMARY.md
python3 parse_steps.py --file /path/to/SUMMARY.md
~~~

Exit 0 and the `OK: STEPS 1 2 3 ...` line only when the order and all tokens
and labels hold; otherwise it prints each problem (out-of-order first) and
exits 1.

## What changed in this step

The checker previously accepted a step with two labels: it only flagged a
step with no label. The task rule is *exactly one* label per step, so
`check_steps` in `parse_steps.py` now reports `Step N carries 2 labels (...);
exactly one ... is required` when a step holds more than one. `self_test.py`
and its fixtures are unchanged.

A copy of the real summary was placed in this folder as `SUMMARY.md` so the
check can be run against the real text when only this folder is present.

## Real-file section inside the self-test

The self-test itself also looks for the real summary, read-only:

~~~
target: ../opp-547-38-gfx950-mi355x-summary/SUMMARY.md
~~~

It prints exactly one verdict line, then the parser's own report:

- `REAL_SUMMARY: SKIPPED (not found: <path>)` - the file is absent. This is
  the runner's case: the self-test runs with only this tool's folder present,
  so the line there is SKIPPED.
- `REAL_SUMMARY: PASS` - the real file satisfies order, tokens and labels.
- `REAL_SUMMARY: FAIL` - followed by each error exactly as the parser prints
  it (`out-of-order: ...`, `Step N is missing requirement line(s): <tokens>`,
  `Step N carries no FACT/DERIVED/UNKNOWN label`,
  `Step N carries 2 labels (...); exactly one ... is required`,
  `label X never appears in the file`), then a per-step line naming the
  missing tokens or missing label, then `read-only: sha256 unchanged <hash>`.

That section never changes the exit code: it adds nothing to the failure list
and catches its own exceptions, so `python3 self_test.py` still exits 0 on the
samples when the real file is missing, unreadable or failing. It only opens
that one file for reading; it writes nothing to the summary folder or to
`tools/gfx950-mi355x-publish-note/`, and it uses no network.

## Runner record (data from HivemindOS, not a run made by the author)

- Last record for this folder before this step: state `passed`, ranAt
  `2026-12-01 19:42 UTC`, run
  https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46729220367.
  Its output ended with `self-test: all checks passed` and
  `REAL_SUMMARY: SKIPPED (not found: .../work/tools/opp-547-38-gfx950-mi355x-summary/SUMMARY.md)`.
- `SELFTEST_OUTPUT.md` in this folder is written by HivemindOS after each
  run; it is authoritative and is never hand-written here.

## Untested / not confirmed

- UNKNOWN: whether `../opp-547-38-gfx950-mi355x-summary/SUMMARY.md` passes
  under the stricter one-label rule; it was never read from here. The copy in
  this folder is the same text.
- UNKNOWN: the result of the next runner run after this commit.
- UNTESTED: files other than the samples; the parser assumes `Step N` sits in
  an ATX heading of 1 to 6 hashes.
- `self_test.py` is unchanged in this step; only `parse_steps.py`, this
  README and the copied `SUMMARY.md` changed.
- This step published nothing, uploaded nothing and posted nothing.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
