# gfx950 MI355X vLLM ROCm summary (opp-547-38)

opportunity: opp-547-1227

## What it does

Offline summary/validation for a proposed vLLM plan on AMD MI355X (LLVM target gfx950) under ROCm. gfx950_summary.py validates a summary dict (hardware_target MI355X, llvm_target gfx950, every step labelled FACT/DERIVED/UNKNOWN with all terms gfx950, MI355X, ROCm, vLLM and sources), summarizes label counts, and renders Markdown. No network, no install, no benchmark. Data supplied to functions is data only.

## How to run

~~~bash
python3 gfx950_summary.py
python3 self_test.py   # run alone in this folder, no args, network blocked
~~~

self_test.py blocks network, imports gfx950_summary.py, checks synthetic valid/invalid summaries, rendered Markdown, README usage/untested marks and SUMMARY.md steps.

## Untested

Could not confirm: local run in this writing step (runner SELFTEST_OUTPUT.md authoritative), live AMD ROCm/vLLM docs, MI355X/gfx950 freshness, or any hardware/serve/benchmark run. Summaries are a proposed plan only. Nothing published; do not publish.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
