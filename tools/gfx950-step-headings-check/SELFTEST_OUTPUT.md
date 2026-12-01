# Self-test of gfx950-step-headings-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-01T22:54:35Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46764556037
- Tested commit: ccea6781619866b002f249ca720b9363b55f58e8
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: good sample has no errors: ['Step 1 carries 2 labels (FACT, DERIVED); exactly one FACT/DERIVED/UNKNOWN label is required', 'Step 2 carries 2 labels (DERIVED, UNKNOWN); exactly one FACT/DERIVED/U
FAIL: Step 1 has all four requirement tokens
FAIL: Step 2 has all four requirement tokens
FAIL: Step 3 has all four requirement tokens
  Step 3  ## Step 3 - throughput
    missing: one-label
    labels: DERIVED, UNKNOWN
FAIL: 3 problem(s)
  - Step 1 carries 2 labels (FACT, DERIVED); exactly one FACT/DERIVED/UNKNOWN label is required
  - Step 2 carries 2 labels (DERIVED, UNKNOWN); exactly one FACT/DERIVED/UNKNOWN label is required
  - Step 3 carries 2 labels (DERIVED, UNKNOWN); exactly one FACT/DERIVED/UNKNOWN label is required
REAL_SUMMARY: SKIPPED (not found: [redacted])
~~~
