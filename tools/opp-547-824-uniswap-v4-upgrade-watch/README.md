# opp-547-38-gfx950-mi355x-summary

SUMMARY.md covers three proposed vLLM steps for gfx950 / MI355X / ROCm,
with one declared FACT / DERIVED / UNKNOWN label per step and a Sources
section. self_test.py asserts on SUMMARY.md in this same folder.

## Run

~~~bash
cd tools/opp-547-38-gfx950-mi355x-summary
python3 self_test.py
~~~

No arguments, no network. Exit 0 only if every check passes.

## What self_test.py checks

- SUMMARY.md exists beside it and is non-empty.
- Step headings are exactly 1, 2, 3 in order.
- Every step body names gfx950, MI355X, ROCm and vLLM.
- Every step declares exactly one FACT / DERIVED / UNKNOWN label
  (in its heading or first non-blank line), and all three labels appear.
- Every step has a Proposed line, and there is a Sources section with
  at least two links naming ROCm and vLLM.

## Untested

- Untested by local run in this writing step (no shell here); the
  runner's SELFTEST_OUTPUT.md is authoritative. No pass is claimed.
- Source pages (ROCm and vLLM docs) were not fetched in this step;
  the MI350/gfx950 and ROCm 7.x details are carried forward from the
  earlier summary copy in this repository, as noted in SUMMARY.md.
- No vLLM/ROCm install, serve run or benchmark was done; throughput
  is UNKNOWN and unmeasured.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
