# Label-rule check: gfx950-step-headings-check

Read-only review of `parse_steps.py` against the three label rules. This
step edited `parse_steps.py` only. `self_test.py` and its fixtures were not
touched, and no code branches on any sample or fixture text. Offline: no
network, nothing uploaded, nothing posted, no other folder touched, nothing
spent.

## The three rules

### 1. A step declaring two labels is rejected

FAILED before this step. `declared_label()` used `LABEL_RE.search(body)`,
which returns only the first standalone FACT/DERIVED/UNKNOWN token, so
`step["labels"]` was `[declared]` - a list that can never have length 2.
The two-label error branch was dead code and a step declaring two labels was
reported with one label.

Now: `declared_labels()` scans the step's first non-blank line for
declarations after a period, colon or dash and returns every one it finds;
`check_steps` appends the two-label error when `len(labels) > 1`. A step
whose first line declares `DERIVED` and then `UNKNOWN` is rejected. This is
still unproven: the self-test has no fixture that declares two labels, and
no fixture was added (that file is not mine to edit here).

### 2. A step with zero declared labels is rejected

HOLDS, unchanged. `check_steps` keeps the zero-label branch:
`Step N carries no FACT/DERIVED/UNKNOWN label`, plus `label` in the step's
`missing` list. The unlabelled sample (FACT/DERIVED/UNKNOWN replaced by
checked/implied/open) exercises it; the runner output shows
`FAIL: 6 problem(s)` for it, one problem per step plus the per-label
'never appears' lines.

### 3. Label words later in prose are not counted

HOLDS. Only the step's first non-blank line is scanned for declarations;
label words in later lines are mentions. This is why the GOOD sample -
whose bullets mention a second label word - is not flagged.

## Exact self-test output (runner record, not a run made in this step)

ranAt `2026-12-01 23:26 UTC`, state `passed`, run
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46769735896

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

The `FAIL:` lines are the parser rejecting the deliberately bad samples;
they are expected in the self-test output. Exit state: 0 (`self-test: all
checks passed`).

## What the self-test does not cover

- Rule 1: no sample declares two labels in one step, so the two-label
  branch is never executed by the self-test. Its passing state does not
  confirm rule 1.
- The real summary is not present to the runner (`REAL_SUMMARY: SKIPPED`),
  so its verdict is unknown here.

## Left for the owner

Add a two-declared-labels sample to `self_test.py` (its own file) and
confirm the runner reports it failing; until then rule 1 is unverified.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
