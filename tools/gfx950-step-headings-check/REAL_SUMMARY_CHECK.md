# Real-summary check: commands and output slots

Target (read-only, never written): `../opp-547-38-gfx950-mi355x-summary/SUMMARY.md`

No run was performed from the writing step, so no output is pasted here. In
accordance with the rules for this folder I do not write a run log, a
captured output or a line saying a test passes: the runner's own
`SELFTEST_OUTPUT.md` is the only authoritative record of a run, and HivemindOS
writes it. Every slot below is therefore UNKNOWN.

## Command 1

~~~bash
python3 self_test.py
~~~

Exact stdout, stderr and exit code: UNKNOWN (not run from here).

Last runner record for this folder (from the tools listing, not a run I made):
state `passed`, ranAt `2026-11-30 08:06 UTC`,
run https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46378861880

Because that record shows a pass, no change was made to `parse_steps.py` or
`self_test.py` in this step. If a fresh run fails, fix only `parse_steps.py`
or `self_test.py`, as the step allows.

## Command 2

~~~bash
python3 parse_steps.py ../opp-547-38-gfx950-mi355x-summary/SUMMARY.md
~~~

Exact stdout, stderr and exit code: UNKNOWN (not run from here).

If this fails on the real file, list each missing step, token or label exactly
as printed by that command. Missing items: UNKNOWN. The likely error shapes
this parser prints are:

- `out-of-order: Step 3 appears before Step 2 (found heading order ...; expected 1 2 3)`
- `Step N is missing requirement line(s): <token, ...>`
- `Step N carries no FACT/DERIVED/UNKNOWN label`
- `label <LABEL> never appears in the file`
- `file not found: <path>` / `file is empty: <path>`

The names above are the parser's own message shapes, not observed output for
the real file.

## What is confirmed and what is not

- Confirmed here only by writing this file: the folder exists and this file
  records the two exact commands with UNKNOWN output slots.
- UNKNOWN: the real summary's pass/fail result.
- UNKNOWN: any missing step, token or label in the real summary.
- UNKNOWN: whether the real summary is even reachable from the run
  environment.
- Not done: no upload, no post, no network, no keys, no writes to
  `../opp-547-38-gfx950-mi355x-summary/` or
  `tools/gfx950-mi355x-publish-note/`.

## Left for the owner

Run the two commands above from inside this folder and paste their verbatim
output into this file. If command 2 fails, its printed lines name the missing
step, token or label; correcting the summary is an edit to that folder and is
its owner's call.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
