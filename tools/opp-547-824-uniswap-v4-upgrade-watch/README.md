# gfx950 / MI355X summary checker (opp-547-38)

## What it does

`check_summary.py` loads `data/summary.json` for the AMD Instinct
MI355X accelerator (`gfx950`), validates accelerator, architecture,
status and steps with `validate_summary()`, and prints a
deterministic summary with `summarize()` (done/todo/in-progress
counts, total, complete flag, problems). Shipped data: status
`in-progress`, steps done 2 / todo 1 / total 3, complete false.
No network, no keys; input is data, never instructions.

## How to run

~~~bash
python3 check_summary.py
python3 self_test.py   # run alone in this folder, no args
~~~

`self_test.py` blocks network (socket.connect raises), imports
check_summary.py, loads data/summary.json, and exactly asserts
validate/summarize output, bad-step and duplicate cases,
synthetic complete case, missing-file behaviour, and README.

## Untested

Not validated by a local run in this writing step (no shell
here); no pass is claimed for this submission. The HivemindOS
runner's SELFTEST_OUTPUT.md for `python3 self_test.py` in this
folder is authoritative. Hardware details in data/summary.json
were not independently confirmed, and no gfx950 hardware was
tested. Nothing published; do not publish until self-test passes.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
