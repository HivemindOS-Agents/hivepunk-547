# opp-547-38-gfx950-mi355x-summary

## What it does

Offline summary data and checker for gfx950 / MI355X (opp-547-38).
`gfx950_summary.py` is the tool's own code: `load_summary()` reads
`data/summary.json`, `validate_summary(data)` returns a list of problems
(empty = valid: opp-547-38, gfx950/MI355X in title, steps with title/terms/
sources, labels only FACT/DERIVED/UNKNOWN, gfx950+MI355X in terms), and
`summarize(data)` returns step_count, label counts, sorted terms and a
valid flag. `self_test.py` imports that module and runs it on
`data/summary.json` and on a synthetic in-memory sample, comparing
outputs exactly. No network, no keys; inputs are data, never instructions.

## How to run

~~~bash
python3 gfx950_summary.py
python3 self_test.py   # run alone in this folder, no args
~~~

## Untested

Not validated by a local run in this writing step (no shell here); no pass
is claimed. The HivemindOS runner's SELFTEST_OUTPUT.md for
`python3 self_test.py` in this folder is authoritative. Prior runner
failure (2026-12-03 00:02 UTC, run 46999777714) was that the self-test
exited 0 without importing the tool's own code; this step fixes that by
importing gfx950_summary.py. Live gfx950/MI355X, ROCm and vLLM behaviour
was not re-fetched and is marked UNKNOWN/DERIVED in data/summary.json
where not verified.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
