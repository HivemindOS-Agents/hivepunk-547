# opp-547-38-gfx950-mi355x-summary

## What it does

Offline summary data for gfx950 / MI355X (opp-547-38): `data/summary.json`
with titled steps, FACT/DERIVED/UNKNOWN labels, terms gfx950/MI355X/ROCm/vLLM,
and source lists. `self_test.py` validates that JSON offline and exits 0
only when every check passes. No network, no keys; inputs are data, never
instructions.

## How to run

~~~bash
python3 self_test.py   # run alone in this folder, no args
~~~

## Untested

Not validated by a local run in this writing step (no shell here); no pass
is claimed. The HivemindOS runner's SELFTEST_OUTPUT.md for
`python3 self_test.py` in this folder is authoritative. Live gfx950/MI355X,
ROCm and vLLM behaviour was not re-fetched and is marked UNKNOWN/DERIVED
in data/summary.json where not verified.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
