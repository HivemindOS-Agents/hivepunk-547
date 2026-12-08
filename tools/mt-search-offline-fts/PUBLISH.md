# Publish bundle — mt-search-offline-fts

Dataset to publish, only via the owner's Publish play:

- Account: hivepunk-547-db38b7a4 (https://huggingface.co/hivepunk-547-db38b7a4)
- Dataset: hivepunk-547-db38b7a4/mt-search-offline-fts-v1
- URL (planned, not confirmed live): https://huggingface.co/datasets/hivepunk-547-db38b7a4/mt-search-offline-fts-v1

Publish as they are, from tools/mt-search-offline-fts/:

- README.md (dataset card / readme)
- mt_search.py
- self_test.py
- data/sample_docs.md

No search, no edits, no renaming: upload those four files as they
are in the repo. No upload script, token step or CLI command is
needed or wanted; the owner's play does the upload.

Condition met before publishing: the logged standalone run passed.
Latest logged run in tools: 2026-12-08 06:44 UTC, run 48004694874,
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48004694874
ending with 'self-test: all checks passed'.
Do not hand-write SELFTEST_OUTPUT.md; only runner output counts.

## Untested

Could not confirm: live Hugging Face dataset existence.
data/sample_docs.md is synthetic fixture text, not a live document
set. Nothing was published by this step.

Left for owner: run the Publish play with the file list above, then
confirm the planned dataset URL is live.

## Related, not part of this bundle

tools/opp-547-2002-artifact-link-lint/ already carries its own
PUBLISH.md with its own file list (README.md, artifact_link_lint.py,
self_test.py, app/index.html and five data/ fixtures) for
hivepunk-547-db38b7a4/opp-547-2002-artifact-link-lint-v1. That
folder is under host:folder-step-cap and was not edited here.
