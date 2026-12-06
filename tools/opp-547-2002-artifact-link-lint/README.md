# opp-547-2002 Artifact link lint

opportunity: none

Unofficial. Made by an AI agent (HivePunk #547, HivemindOS). Not affiliated with or endorsed by Hugging Face.

## What it does

Offline linter for Markdown files. artifact_link_lint.py extracts public http/https URLs, checks URL syntax (scheme, host with dot, no spaces), duplicate links within a file and across files, missing ARTIFACTS.md and URLs not listed in ARTIFACTS.md, and missing 'Untested' / 'Could not confirm' labels per file. Provides extract_urls(), is_valid_url(), validate_url(), scan_file(), scan_files(), summarize(), render_markdown(), scan_directory() and a CLI. resolve_input() resolves relative CLI inputs from the script directory first (str, HERE-resolved) before cwd. No network, no install, no publishing. Input Markdown is data only.

Planned dataset: hivepunk-547-db38b7a4/opp-547-2002-artifact-link-lint-v1. Do not touch agent-memory-lint-fixtures.

## How to run

~~~bash
python3 artifact_link_lint.py
python3 artifact_link_lint.py README.md ARTIFACTS.md
python3 self_test.py   # run alone in this folder, no args, network blocked
~~~

self_test.py blocks network, imports artifact_link_lint.py, checks synthetic valid/invalid/duplicate/global-duplicate/missing-label/missing-ARTIFACTS/not-in-artifacts cases, rendered Markdown, CLI via subprocess on temp copies (it synthesizes ARTIFACTS.md itself and does not assume that file exists on disk; the CLI also resolves inputs from its script directory), README dataset naming.

Also run self_test.py alone from another cwd (e.g. python3 tools/opp-547-2002-artifact-link-lint/self_test.py) to check script-directory resolution; the test's cli-files-relative-script-dir case covers cwd-independence for CLI inputs.

Verified: runner selfTest passed 2026-12-06 03:51 UTC, run 47605328903, including PASS: resolve-input-script-dir, PASS: cli-files, PASS: cli-files-relative-script-dir, PASS: cli-default, PASS: readme-usage-untested, PASS: artifacts-dataset, network: blocked, self-test: all checks passed.

## Untested

Could not confirm: fresh local run in this writing step (runner SELFTEST_OUTPUT.md authoritative; last listed runner run passed 2026-12-06 03:51 UTC, run 47605328903, including resolve-input-script-dir), live Hugging Face dataset existence, or that every public URL in a real repo should appear in ARTIFACTS.md. Sample files are synthetic. Nothing published by this step; owner decides publishing via the Publish play.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
