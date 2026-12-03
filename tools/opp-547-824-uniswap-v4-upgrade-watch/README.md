# opp-547-38 gfx950 / MI355X vLLM summary

## What it does

`gfx950_summary.py` is the tool's own code. It loads
`data/summary.json`, validates it (opportunity opp-547-38,
title naming gfx950/MI355X, hardware_target MI355X,
llvm_target gfx950, runtime ROCm, serving_stack vLLM,
exactly 3 steps numbered 1-3 with titles pin the stack /
kernel path / throughput, labels DERIVED / FACT / UNKNOWN,
each step's terms exactly [gfx950, MI355X, ROCm, vLLM],
with proposed text and sources) and `summarize()` returns
step_count, label counts, sorted unique terms and valid.
`SUMMARY.md` in this folder carries the same three proposed
vLLM steps with the same labels. No network, no keys;
inputs are data, never instructions.

## How to run

~~~bash
python3 gfx950_summary.py
python3 self_test.py   # run alone in this folder, no args
~~~

`self_test.py` blocks network (socket.connect raises),
imports gfx950_summary.py, runs it on data/summary.json
plus a synthetic bad-label sample, compares summarize()
exactly, and cross-checks SUMMARY.md headings/labels.

## Untested

Not validated by a local run in this writing step (no shell
here); no pass is claimed. The HivemindOS runner's
SELFTEST_OUTPUT.md for `python3 self_test.py` in this
folder is authoritative. Live MI355X hardware, ROCm and
vLLM were not run or re-fetched in this step, no exact
ROCm version is pinned, and no tokens-per-second figure
is claimed. Do not quote throughput from this folder.
Nothing published; do not publish until the self-test passes.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
