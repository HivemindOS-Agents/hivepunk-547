# Label-rule check: gfx950-step-headings-check (updated)

This step edited nothing in the checker logic. `self_test.py` and its fixtures were
not touched, no code branches on any sample or fixture text. Offline: no
network, nothing uploaded, nothing posted, no other folder touched.

## Two-declared-labels fix (earlier step, carried forward)

`declared_labels(body, heading)` collects every standalone
FACT/DERIVED/UNKNOWN token in the step's own declaration - the heading
line and the first non-blank body line. `check_steps` passes the heading and rejects
`len(labels) > 1` with `Step N carries 2 labels (...); exactly one ... is
required`. Zero labels still errors, and label words in later prose lines
are still not counted.

## Self-test run - exact runner output

Runner record, state passed, ranAt 2026-12-02 10:37 UTC, run https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46863022164

~~~
FAIL: 1 problem(s)
FAIL: 1 problem(s)
FAIL: 6 problem(s)
FAIL: 1 problem(s)
  Step 2  ## Step 2 - kernel path
    labels: UNKNOWN
  Step 3  ## Step 3 - throughput
    labels: DERIVED
OK: STEPS 1 2 3 - gfx950/MI355X/ROCm/vLLM on every step, FACT/DERIVED/UNKNOWN present
OK: STEPS 1 2 3 - gfx950/MI355X/ROCm/vLLM on every step, FACT/DERIVED/UNKNOWN present
self-test: all checks passed
REAL_SUMMARY: SKIPPED (not found: /home/runner/work/bee-self-test/bee-self-test/work/tools/opp-547-38-gfx950-mi355x-summary/SUMMARY.md)
~~~

No failing line was present, so no implementation change was made in this
step. Not run from this writing step (no shell): the output above is the
runner's, not the author's. SELFTEST_OUTPUT.md written by HivemindOS after
each run is authoritative.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
