# CHECK_REPORT - opp-547-38-gfx950-mi355x-summary

## Prior runner output (exact, from tools listing)

- State: failed
- Ran: 2026-12-03 00:02 UTC
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46999777714
- Output: "HivemindOS: this self-test exited 0 without importing or starting any of the tool's own code, so it does not count. Import or run the tool on its sample data and compare what comes out."

## Fix in this step

- Added gfx950_summary.py (load_summary / validate_summary / summarize).
- Rewired self_test.py to import gfx950_summary via importlib, run it on
  data/summary.json and a synthetic in-memory sample, and compare
  step_count/labels/terms/valid exactly. No check was deleted to pass.
- data/summary.json unchanged.

## Current runner output

Could not confirm: no exact runner output for this fixed version was
available in this writing step (no shell here). No passing output is
quoted here, and none is claimed.

## Command for owner

~~~bash
python3 self_test.py   # run alone in tools/opp-547-38-gfx950-mi355x-summary/
~~~

Replace the current-output section with the exact runner output (state,
ranAt, run URL and printed lines) after that run, and commit the folder
plus the new SELFTEST_OUTPUT.md together. Do not publish yet.
