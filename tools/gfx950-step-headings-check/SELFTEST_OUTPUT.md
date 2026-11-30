# Self-test of gfx950-step-headings-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-11-30T08:06:52Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46378861880
- Tested commit: f5804862720eb3a25b6ad58627a3f87ac621eb9a
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
FAIL: 1 problem(s)
FAIL: 1 problem(s)
FAIL: 6 problem(s)
FAIL: 1 problem(s)
    labels: FACT, DERIVED
  Step 2  ## Step 2 - kernel path
    labels: DERIVED, UNKNOWN
  Step 3  ## Step 3 - throughput
    labels: DERIVED, UNKNOWN
OK: STEPS 1 2 3 - gfx950/MI355X/ROCm/vLLM on every step, FACT/DERIVED/UNKNOWN present
OK: STEPS 1 2 3 - gfx950/MI355X/ROCm/vLLM on every step, FACT/DERIVED/UNKNOWN present
self-test: all checks passed
~~~
