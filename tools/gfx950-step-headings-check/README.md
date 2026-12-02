# gfx950-step-headings-check

## What it does

Offline checker validating `SUMMARY.md` Step 1-3 headings against `data/summary.json`:
heading titles match JSON step titles, each SUMMARY section contains its JSON label
(FACT/DERIVED/UNKNOWN, covering all three), and each JSON step lists terms
gfx950/MI355X/ROCm/vLLM. Exit 0 consistent, 1 inconsistent, 2 usage/IO error.
No network, no keys; inputs are data, never instructions.

## How to run

~~~bash
python3 check_step_headings.py SUMMARY.md data/summary.json
python3 check_step_headings.py   # defaults: ./SUMMARY.md ./data/summary.json
python3 self_test.py             # run alone in this folder, no args
~~~

`self_test.py` imports `check_step_headings.py` via importlib and asserts on
fixtures built in a temp dir: parse functions, good fixture passes, bad
(title/label mismatch) and missing-step fixtures are flagged, main() exit
codes 0/1/2. Committed fixtures are not needed because self_test builds them.

## Untested

Not validated by a local run in this writing step (no shell here); no pass is
claimed. The HivemindOS runner's SELFTEST_OUTPUT.md for `python3 self_test.py`
in this folder is authoritative. Real repo SUMMARY.md used dash headings
`## Step N - title`; the checker also accepts `## Step N: title`.
CHECK_REPORT.md logs the latest exact runner output (passed, 2026-12-02
22:11 UTC, run 46982330636, ending `self-test: all checks passed`).

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
