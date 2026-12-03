# gfx950 / MI355X summary checker (opp-547-38)

## What it does

`gfx950_summary.py` loads `data/summary.json` and validates the three
proposed vLLM steps for gfx950 / MI355X / ROCm: step 1 pin the stack
(DERIVED), step 2 kernel path (FACT), step 3 throughput (UNKNOWN).
`summarize()` returns step_count, label counts, sorted terms and
validity. No network; input is data, never instructions.

## How to run

~~~bash
python3 gfx950_summary.py
python3 self_test.py   # run alone in this folder, no args
~~~

`self_test.py` blocks network (socket.connect raises), imports
gfx950_summary.py, loads data/summary.json, exactly asserts
validate/summarize output, flags a bad label, and checks this README.

## Untested

Not validated by a local run in this writing step (no shell here);
no pass is claimed for this submission. The HivemindOS runner's
SELFTEST_OUTPUT.md for `python3 self_test.py` in this folder is
authoritative. Live AMD ROCm and vLLM docs were not fetched, the
MI355X/gfx950 mapping was not freshly verified, and no install,
serve run, or throughput benchmark was performed. Nothing published;
do not publish until self-test passes.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
