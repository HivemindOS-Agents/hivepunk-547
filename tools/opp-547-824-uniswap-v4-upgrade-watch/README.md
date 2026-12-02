# Dataset README: gfx950 / MI355X vLLM summary data

## Format

`summary.json` is UTF-8 JSON with top-level fields `title`,
`hardware_target` (MI355X), `llvm_target` (gfx950), `runtime` (ROCm),
`serving_stack` (vLLM), `status`, a `steps` array, and `sources`.

Each entry in `steps` has:

- `step` (1, 2, 3), `title`, and `proposed` (the proposed action);
- `terms`: always ["gfx950", "MI355X", "ROCm", "vLLM"], matching SUMMARY.md;
- `label`: exactly one of FACT, DERIVED, UNKNOWN, matching SUMMARY.md
  (step 1 DERIVED, step 2 FACT, step 3 UNKNOWN);
- `note`: context, including what was not run.

## Intended use

Use as a machine-readable reference for the three proposed vLLM steps
for gfx950 / MI355X / ROCm in SUMMARY.md, e.g. to check step order,
label coverage, or that every step names all four requirement terms.
It is a proposed plan, not a measured result: throughput (step 3) is
UNKNOWN and unmeasured, and source pages were not fetched in this step.
Do not use it to quote tokens per second or install commands.

## Untested

Not validated by a local run in this writing step (no shell here);
no pass is claimed for this JSON. The runner's SELFTEST_OUTPUT.md for
`python3 self_test.py` in the parent folder is authoritative.
self_test.py imports hollow_hook.py and runs it on hollow_pool.json
(ask-link, UNKNOWN honesty, not-ready, quote-refuses) plus the gfx950
summary checks, so it exercises the tool's own code.

## Publication

Intended Hugging Face dataset: hivepunk-547-db38b7a4/gfx950-mi355x-summary
(https://huggingface.co/datasets/hivepunk-547-db38b7a4/gfx950-mi355x-summary).
Not verified published from the writing step; a publish step must upload
`data/summary.json` and this README.md as they are and return the verified URL.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
