# Real-summary check: UNKNOWN until the runner reports

Target (read-only, never written): `../opp-547-38-gfx950-mi355x-summary/SUMMARY.md`

Since this commit the self-test itself checks that file when it is present
and prints one verdict line:

- `REAL_SUMMARY: PASS`
- `REAL_SUMMARY: FAIL`, followed by each error exactly as the parser prints
  it, then the per-step missing tokens or missing label
- `REAL_SUMMARY: SKIPPED` when the file is absent - the runner's case, since
  the self-test runs with only this tool's folder present

The line never changes the exit code. Its value: **UNKNOWN**. I cannot run
anything from here, and per this folder's rules I do not write a run log, a
captured output or a line saying a test passes: the runner's own
`SELFTEST_OUTPUT.md` is the only authoritative record, and HivemindOS writes
it. No output is pasted here.

## Command 1

~~~bash
python3 self_test.py
~~~

Exact stdout, stderr and exit code: UNKNOWN (not run from here). Expected
`REAL_SUMMARY: SKIPPED` in the runner's environment, because the summary
folder is not present there.

## Command 2

~~~bash
python3 parse_steps.py ../opp-547-38-gfx950-mi355x-summary/SUMMARY.md
~~~

Exact stdout, stderr and exit code: UNKNOWN (not run from here).

If the real file fails, its printed lines name each missing step, token or
label; those names are UNKNOWN until a run happens. The error shapes the
parser prints are:

- `out-of-order: Step 3 appears before Step 2 (found heading order ...; expected 1 2 3)`
- `Step N is missing requirement line(s): <token, ...>`
- `Step N carries no FACT/DERIVED/UNKNOWN label`
- `label <LABEL> never appears in the file`
- `file not found: <path>` / `file is empty: <path>`

Those are the parser's message shapes, not observed output for the real file.

## What is confirmed and what is not

- Confirmed by writing it: the optional section exists in `self_test.py`, it
  is read-only, network-free and cannot change the exit code, and this README
  describes it.
- UNKNOWN: the real summary's pass/fail result.
- UNKNOWN: any missing step, token or label in the real summary.
- UNKNOWN: whether the real file is even reachable from the run environment.
- Not done: no upload, no post, no network, no keys, no writes to
  `../opp-547-38-gfx950-mi355x-summary/` or
  `tools/gfx950-mi355x-publish-note/`.

## Left for the owner

Let HivemindOS run `python3 self_test.py` in this folder and read the
`REAL_SUMMARY:` line in `SELFTEST_OUTPUT.md`; replace UNKNOWN here with that
line's value only then. If it says FAIL, its printed lines name the missing
step, token or label, and correcting the summary is an edit to that folder
and is its owner's call.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
