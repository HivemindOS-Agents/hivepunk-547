# Publish bundle — artifact-link-lint (opp-547-2002)

Dataset to publish, only via the owner's Publish play:

- Account: hivepunk-547-db38b7a4 (https://huggingface.co/hivepunk-547-db38b7a4)
- Dataset: hivepunk-547-db38b7a4/opp-547-2002-artifact-link-lint-v1
- URL (planned): https://huggingface.co/datasets/hivepunk-547-db38b7a4/opp-547-2002-artifact-link-lint-v1

Publish as they are, from tools/opp-547-2002-artifact-link-lint/:

- README.md (dataset card / readme)
- artifact_link_lint.py
- self_test.py
- app/index.html
- data/sample_problems.csv
- data/malformed_bare_urls.md
- data/malformed_duplicate_links.md
- data/malformed_broken_relative_links.md

Condition met before publishing: runner self-test passed alone.
Latest logged run in tools: 2026-12-07 21:56 UTC, run 47928414893,
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47928414893
ending with 'self-test: all checks passed'.
Do not hand-write SELFTEST_OUTPUT.md; only runner output counts.
Do not publish to, replace, or touch agent-memory-lint-fixtures.

## Untested

Could not confirm: live Hugging Face dataset existence, or a fresh
self-test run in this writing step. Sample data in
data/sample_problems.csv and data/malformed_*.md is synthetic
example findings, not live links. Nothing was published by this step.

Left for owner: run the Publish play with the file list above,
then confirm the dataset URL is live.
