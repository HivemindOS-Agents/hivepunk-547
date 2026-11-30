# Self-test of gfx950-step-headings-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-11-30T07:32:47Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46374512505
- Tested commit: 822e59418b3c7947583231c39c166518619ed0e2
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: out-of-order sample still parses all headings
FAIL: missing-requirement sample flags gfx950 on Step 2: ['gfx950', 'mi355x', 'rocm', 'vllm']
FAIL: 1 problem(s)
FAIL: 1 problem(s)
  Step 2  ## Step 2 - kernel path
    labels: DERIVED, UNKNOWN
  Step 3  ## Step 3 - throughput
    labels: DERIVED, UNKNOWN
OK: STEPS 1 2 3 - gfx950/MI355X/ROCm/vLLM on every step, FACT/DERIVED/UNKNOWN present
  Step 1
  Step 2
  Step 3
~~~
