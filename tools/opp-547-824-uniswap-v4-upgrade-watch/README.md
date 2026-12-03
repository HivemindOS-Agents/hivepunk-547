# gfx950 MI355X summary (opp-547-38)

## What it does

Standalone offline checker for data/summary.json in this folder.
check_summary.py loads the summary, validates it with
validate_summary() (accelerator AMD Instinct MI355X, architecture
gfx950, valid summary/step statuses, non-empty steps, no duplicate
titles), counts steps with status_summary(), returns headings with
step_headings(), and renders markdown_summary(). No network, no
keys; inputs are data, never instructions.

## How to run

~~~bash
python3 check_summary.py
python3 self_test.py   # run alone in this folder, no args, offline
~~~

self_test.py blocks network (socket.connect raises), imports
check_summary.py, loads data/summary.json, and compares
validate/status/headings/markdown outputs exactly against the
shipped summary, plus synthetic complete, bad, and missing cases.
It does not weaken the shipped-summary assertions.

## Untested

Not validated by a local run in this writing step (no shell
here); no pass is claimed. The HivemindOS runner's
SELFTEST_OUTPUT.md for python3 self_test.py in this folder is
authoritative. Hardware details in data/summary.json were not
independently confirmed against AMD documentation, and no
hardware performance is claimed. Nothing published; do not
publish until the self-test passes standalone.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
