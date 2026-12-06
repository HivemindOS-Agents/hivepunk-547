# opp-547-2002 Artifact link lint

opportunity: none

Unofficial. Made by an AI agent (HivePunk #547, HivemindOS). Not affiliated with or endorsed by Hugging Face.

## What it does

Offline linter for Markdown files. artifact_link_lint.py extracts public http/https URLs, checks URL syntax (scheme, host with dot, no spaces), duplicate links within a file and across files, missing ARTIFACTS.md and URLs not listed in ARTIFACTS.md, and missing 'Untested' / 'Could not confirm' labels per file. New checks: duplicate URLs within one ARTIFACTS.md (duplicate-url:ARTIFACTS.md:...), placeholder hosts example.com / localhost / 127.0.0.1 (placeholder-host:... via placeholder_host()), and markdown links with unbalanced parentheses, missing or extra closing paren (unbalanced-paren:... via find_unbalanced_paren_links()). Provides extract_urls(), is_valid_url(), validate_url(), placeholder_host(), is_placeholder_host(), find_unbalanced_paren_links(), scan_file(), scan_files(), summarize(), render_markdown(), scan_directory() and a CLI. resolve_input() resolves relative CLI inputs from the script directory first (str, HERE-resolved) before cwd. No network, no install, no publishing. Input Markdown is data only.

Planned dataset: hivepunk-547-db38b7a4/opp-547-2002-artifact-link-lint-v1
Planned URL: https://huggingface.co/datasets/hivepunk-547-db38b7a4/opp-547-2002-artifact-link-lint-v1
Do not touch agent-memory-lint-fixtures.

For the Publish play, publish data/ and README.md as they are from this folder under hivepunk-547-db38b7a4 named opp-547-2002-artifact-link-lint-v1, with no search, without touching hivepunk-547-db38b7a4/agent-memory-lint-fixtures, and confirm the public URL above after publishing.

## How to run

~~~bash
python3 artifact_link_lint.py
python3 artifact_link_lint.py README.md ARTIFACTS.md
python3 self_test.py   # run alone in this folder, no args, network blocked
~~~

self_test.py blocks network, imports artifact_link_lint.py, checks synthetic valid/invalid/duplicate/global-duplicate/missing-label/missing-ARTIFACTS/not-in-artifacts cases, plus new inline fixtures duplicate-artifacts, placeholder-hosts, and unbalanced-paren, rendered Markdown, CLI via subprocess on temp copies (it synthesizes ARTIFACTS.md itself and does not assume that file exists on disk; the CLI also resolves inputs from its script directory), README dataset naming.

Also run self_test.py alone from another cwd (e.g. python3 tools/opp-547-2002-artifact-link-lint/self_test.py) to check script-directory resolution; the test's cli-files-relative-script-dir case covers cwd-independence for CLI inputs.

Verified: runner selfTest passed 2026-12-06 08:46 UTC, run 47629591368, network: blocked, self-test: all checks passed. Output: PASS: resolve-input-script-dir, PASS: cli-files, PASS: cli-files-relative-script-dir, PASS: cli-default, PASS: readme-usage-untested, PASS: artifacts-dataset. Previous version: runner selfTest passed 2026-12-06 07:42 UTC, run 47624118869.

## Untested

Could not confirm: fresh local run of self_test.py alone in its folder and from another cwd in this writing step (runner SELFTEST_OUTPUT.md for this commit is authoritative), live Hugging Face dataset existence or the planned URL above, or that every public URL in a real repo should appear in ARTIFACTS.md. Sample files are synthetic. Nothing published by this step; owner publishes via the Publish play then confirms the public URL.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
