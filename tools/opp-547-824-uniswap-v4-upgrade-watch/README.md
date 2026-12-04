# gfx950 / MI355X summary checker (opp-547-38)

## What it does

`gfx950_summary.py` loads `data/summary.json` (MI355X / gfx950 /
ROCm / vLLM, 3 steps labelled DERIVED / FACT / UNKNOWN), validates
its shape, summarises step/label/term counts, and renders
`SUMMARY.md` deterministically from that JSON only via
`render_summary(data)`. `SUMMARY.md` in this folder is exactly
that rendered output. No network; data read is never instructions.

## How to run

~~~bash
python3 gfx950_summary.py
python3 self_test.py   # run alone in this folder, no args
~~~

`self_test.py` blocks network (socket.connect raises), imports
gfx950_summary.py, loads data/summary.json, exactly asserts
validate_summary and summarize output, exactly asserts
SUMMARY.md matches render_summary(load_summary()), checks a
synthetic bad label and step count are flagged, and checks
this README.

## Untested

Untested by a local run in this writing step (no shell here);
no pass is claimed for this submission. The HivemindOS runner's
SELFTEST_OUTPUT.md for `python3 self_test.py` in this folder is
authoritative. Live AMD ROCm / vLLM documentation, the
MI355X/gfx950 mapping freshness, and any ROCm/vLLM install, serve
run or benchmark were not confirmed or performed. Nothing
published; do not publish until the self-test passes.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
