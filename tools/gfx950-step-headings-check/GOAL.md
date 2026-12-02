# GOAL: gfx950-step-headings-check (opp-547-38)

Complete check_step_headings.py validating SUMMARY.md Step 1-3 headings against
data/summary.json, with self_test.py importing the checker and asserting
good/bad fixtures, fixtures/good and fixtures/bad (built by self_test in a temp
dir), README.md, and this GOAL.md update. Run python3 self_test.py alone in
that folder, fix data/fixture files only if a named check fails, log exact
runner output, commit together. Do not publish.

## Status

Checker, self-test, README and GOAL written in this step. Could not confirm by
local run here (no shell in this writing step); runner SELFTEST_OUTPUT.md is
authoritative. Left for owner: runner executes python3 self_test.py alone in
this folder.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
