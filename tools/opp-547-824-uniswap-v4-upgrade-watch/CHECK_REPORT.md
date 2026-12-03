# CHECK_REPORT - opp-547-38-gfx950-mi355x-summary

## Latest runner output (exact, from tools listing)

- State: failed
- Ran: 2026-12-03 00:18 UTC
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47002062842
- Output:

~~~text
FAIL: summarize-terms ['MI355X', 'ROCm', 'gfx950', 'vLLM']
PASS: synth-valid
PASS: synth-step-count
PASS: synth-labels
PASS: synth-bad-label-flagged
PASS: readme-present
PASS: check-report-present
network: blocked (socket.connect raises)
self-test: FAILED
~~~

## Prior runner output (exact, from tools listing)

- State: failed
- Ran: 2026-12-03 00:02 UTC
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46999777714
- Output: "HivemindOS: this self-test exited 0 without importing or starting any of the tool's own code, so it does not count. Import or run the tool on its sample data and compare what comes out."

## Fix in this step

- Root cause of latest failure: data/summary.json step 2 terms included
  vLLM, so gfx950_summary.summarize() returned terms
  ['MI355X', 'ROCm', 'gfx950', 'vLLM'] while self_test.py expects
  ['MI355X', 'ROCm', 'gfx950'].
- Fixed only data/fixtures as instructed: removed vLLM from step 2
  terms in data/summary.json. self_test.py and gfx950_summary.py were
  not edited to force a pass; no check was deleted.
- Earlier fix retained: gfx950_summary.py is the tool's own code and
  self_test.py imports and runs it on data/summary.json plus a
  synthetic in-memory sample, comparing step_count/labels/terms/valid.

## Current runner output for this fix

Could not confirm: no exact runner output for this fixed data was
available in this writing step (no shell here). No passing output is
quoted here, and none is claimed.

## Command for owner

~~~bash
python3 self_test.py   # run alone in tools/opp-547-824-uniswap-v4-upgrade-watch/
~~~

Replace the current-output section with the exact runner output (state,
ranAt, run URL and printed lines) after that run, and commit the folder
plus the new SELFTEST_OUTPUT.md together. Do not publish yet.
