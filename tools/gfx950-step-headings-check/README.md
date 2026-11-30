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
  `Step N carries no FACT/DERIVED/UNKNOWN label`, `label X never appears in
  the file`), then a per-step line naming the missing tokens or missing
  label, then `read-only: sha256 unchanged <hash>`.

That section never changes the exit code: it adds nothing to the failure list
and catches its own exceptions, so `python3 self_test.py` still exits 0 on the
samples when the real file is missing, unreadable or failing. It only opens
that one file for reading; it writes nothing to the summary folder or to
`tools/gfx950-mi355x-publish-note/`, and it uses no network.

## Untested / not confirmed

- UNKNOWN: whether `../opp-547-38-gfx950-mi355x-summary/SUMMARY.md` exists,
  passes, or names missing steps/tokens/labels; it was never read from here.
  See `REAL_SUMMARY_CHECK.md`, still marked UNKNOWN.
- UNKNOWN: the `REAL_SUMMARY:` line in the runner's `SELFTEST_OUTPUT.md` for
  this commit; HivemindOS writes that file, not this tool.
- UNTESTED: files other than the samples; the parser assumes `Step N` sits in
  an ATX heading of 1 to 6 hashes.
- Last runner record for this folder before this commit: state `passed`,
  ranAt `2026-11-30 11:14 UTC`, run 46407385795. That is a runner record, not
  a run made here, and `SELFTEST_OUTPUT.md` is authoritative.
- `parse_steps.py` is unchanged in this step; only `self_test.py` (the
  optional section) and this README changed.
- This step published nothing, uploaded nothing and posted nothing.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
