# Label-rule check: gfx950-step-headings-check (updated)

This step edited `parse_steps.py` only. `self_test.py` and its fixtures were
not touched, no code branches on any sample or fixture text. Offline: no
network, nothing uploaded, nothing posted, no other folder touched.

## Two-declared-labels fix

Before: `declared_labels()` used an end-anchored regex on the first line, so
only one label per step could ever be returned and the two-label branch in
`check_steps` was unreachable.

Now: `declared_labels(body, heading)` collects every standalone
FACT/DERIVED/UNKNOWN token in the step's own declaration - the heading
line and the first non-blank body line (label after a colon/dash, or at
the end after a period). `check_steps` passes the heading and rejects
`len(labels) > 1` with `Step N carries 2 labels (...); exactly one ... is
required`.

## Unchanged rules

- Zero declared labels: rejected (`carries no FACT/DERIVED/UNKNOWN label`,
  plus `label` in missing).
- Label words in later prose lines: not counted (only heading + first
  non-blank line scanned).
- Steps 1-3 once each in order, gfx950/mi355x/rocm/vllm under every step,
  all three labels present across the file.

## Self-test run

Not run from this writing step (no shell): no output pasted, no PASS
claimed. Last recorded runner output (2026-12-02 02:37 UTC, passed, run
46796472298) predates this change; `SELFTEST_OUTPUT.md` written by
HivemindOS after the next run is authoritative.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
