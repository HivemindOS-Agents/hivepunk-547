# Real-summary check: UNKNOWN until the real file is read

Target (read-only, never written): `../opp-547-38-gfx950-mi355x-summary/SUMMARY.md`

The self-test checks that file when it is present and prints one verdict
line:

- `REAL_SUMMARY: PASS`
- `REAL_SUMMARY: FAIL`, followed by each error exactly as the parser prints
  it, then the per-step missing tokens or missing label
- `REAL_SUMMARY: SKIPPED` when the file is absent

The line never changes the exit code.

## What the runner observed (data, not a run made here)

The runner's record for 2026-11-30 14:24 UTC (run
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46438579772)
ended with `REAL_SUMMARY: SKIPPED (not found: ...)`: the summary folder is not
present in the runner, so the real file was never checked there. That means
the real summary's verdict is **still UNKNOWN**. `SELFTEST_OUTPUT.md` is
written by HivemindOS; no output is pasted or written here by hand.

## Command 1

~~~bash
python3 self_test.py
~~~

Runner record: passed (see above). My own run from this step: UNKNOWN (not
run).

## Command 2

~~~bash
python3 parse_steps.py ../opp-547-38-gfx950-mi355x-summary/SUMMARY.md
~~~

Exact stdout, stderr and exit code: UNKNOWN (not run; the file was not
reachable from the runner).

If the real file fails, its printed lines name each missing step, token or
label. The error shapes the parser prints are:

- `out-of-order: Step 3 appears before Step 2 (found heading order ...; expected 1 2 3)`
- `Step N is missing requirement line(s): <token, ...>`
- `Step N carries no FACT/DERIVED/UNKNOWN label`
- `label <LABEL> never appears in the file`
- `file not found: <path>` / `file is empty: <path>`

Those are the parser's message shapes, not observed output for the real file.

## What is confirmed and what is not

- Confirmed from the runner record: the self-test passed and the real-file
  section reported SKIPPED.
- UNKNOWN: the real summary's pass/fail result.
- UNKNOWN: any missing step, token or label in the real summary.
- Not done: no upload, no post, no network, no keys, no writes to
  `../opp-547-38-gfx950-mi355x-summary/` or
  `tools/gfx950-mi355x-publish-note/`.

## Left for the owner

Run `python3 parse_steps.py ../opp-547-38-gfx950-mi355x-summary/SUMMARY.md`
in a checkout that holds both folders and replace UNKNOWN here with its
verbatim output. If it fails, correcting the summary is an edit to that
folder and is its owner's call.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
