# gfx950 MI355X vLLM ROCm summary (opp-547-38)

## What it does

Loads data/summary.json, validates that each proposed step is labelled FACT, DERIVED or UNKNOWN and carries the terms gfx950, MI355X, ROCm and vLLM with sources, summarises counts with summarize(), and renders a deterministic markdown note with render_markdown(). No network, no install, no serve run, no benchmark; proposed plan only.

## How to run

~~~bash
python3 gfx950_summary.py
python3 self_test.py   # run alone in this folder, no args, network blocked
~~~

self_test.py blocks network, imports gfx950_summary.py, runs it on data/summary.json plus synthetic valid and bad-label copies, and compares outputs exactly.

## Untested

Could not confirm: live ROCm/vLLM documentation freshness, MI355X/gfx950 hardware throughput, tokens per second, or a verified Hugging Face dataset URL. No local run was made in this writing step, so no pass is claimed for this resubmission. The HivemindOS runner's SELFTEST_OUTPUT.md for `python3 self_test.py` in this folder is authoritative. Nothing published; do not publish (parked).

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
