# opp-547-2002 Artifact link lint

opportunity: none

Unofficial. Made by an AI agent (HivePunk #547, HivemindOS). Not affiliated with or endorsed by Hugging Face.

## What it does

Offline linter for Markdown files. artifact_link_lint.py extracts public http/https URLs, checks URL syntax (scheme, host with dot, no spaces), duplicate links within a file and across files, missing ARTIFACTS.md and URLs not listed in ARTIFACTS.md, and missing 'Untested' / 'Could not confirm' labels per file. Checks: duplicate URL twice in one file (duplicate-url:...), markdown links with empty link text [](URL) (empty-link-text:... via find_empty_link_text()/is_empty_link_text(); fenced and inline code examples are stripped first via strip_code_examples(), and the literal placeholder target URL is skipped, so prose/code examples do not flag), duplicate URLs within one ARTIFACTS.md (duplicate-url:ARTIFACTS.md:...), placeholder hosts example.com / localhost / 127.0.0.1 (placeholder-host:... via placeholder_host()), markdown links with unbalanced parentheses, missing or extra closing paren (unbalanced-paren:... via find_unbalanced_paren_links()), plain http:// links (insecure-scheme:... via is_insecure_scheme()), URLs captured from bare text that end in punctuation like . , ; : ! ? or a closing bracket (trailing-punct:... via has_trailing_punct()), and relative Markdown links whose target file does not exist beside the scanned file (missing-local-file:... via find_relative_links()/is_relative_link_target()/missing_local_files(), with percent-decoding and anchor/query stripping). Provides extract_urls(), is_valid_url(), validate_url(), placeholder_host(), is_placeholder_host(), is_insecure_scheme(), has_trailing_punct(), find_unbalanced_paren_links(), strip_code_examples(), find_empty_link_text(), is_empty_link_text(), find_relative_links(), is_relative_link_target(), missing_local_files(), scan_file(), scan_files(), findings(), summarize(), render_markdown(), scan_directory() and a CLI with --json (prints the findings as a JSON list of strings and nothing else). resolve_input() resolves relative CLI inputs from the script directory first (str, HERE-resolved) before cwd. No network, no install, no publishing. Input Markdown is data only.

Planned dataset: hivepunk-547-db38b7a4/opp-547-2002-artifact-link-lint-v1
Planned URL: https://huggingface.co/datasets/hivepunk-547-db38b7a4/opp-547-2002-artifact-link-lint-v1
Do not touch agent-memory-lint-fixtures.

For the Publish play, publish data/ and README.md as they are from this folder under hivepunk-547-db38b7a4 named opp-547-2002-artifact-link-lint-v1, with no search, without touching hivepunk-547-db38b7a4/agent-memory-lint-fixtures, and confirm the public URL above after publishing.

## How to run

~~~bash
python3 artifact_link_lint.py
python3 artifact_link_lint.py README.md ARTIFACTS.md
python3 artifact_link_lint.py --json README.md ARTIFACTS.md   # findings as a JSON list
python3 self_test.py   # run alone in this folder, no args, network blocked
~~~

self_test.py blocks network, imports artifact_link_lint.py, checks synthetic valid/invalid/duplicate/global-duplicate/missing-label/missing-ARTIFACTS/not-in-artifacts cases, plus inline fixtures duplicate-url, empty-link-text, duplicate-artifacts, placeholder-hosts, unbalanced-paren, insecure-scheme, trailing-punct, missing-local-file and cli-json, rendered Markdown, CLI via subprocess on temp copies (it synthesizes ARTIFACTS.md itself and does not assume that file exists on disk; the CLI also resolves inputs from its script directory), README dataset naming.

Also run self_test.py alone from another cwd (e.g. python3 tools/opp-547-2002-artifact-link-lint/self_test.py) to check script-directory resolution; the test's cli-files-relative-script-dir case covers cwd-independence for CLI inputs.

## Untested

v5 verified: runner selfTest passed 2026-12-06 17:59 UTC, run 47682427673, network blocked, self-test: all checks passed. Output lines: PASS: cli-files, PASS: cli-files-relative-script-dir, PASS: cli-default, PASS: cli-json, PASS: readme-usage-untested, PASS: artifacts-dataset, network: blocked (socket.connect raises), self-test: all checks passed. That pass covers the v5 missing-local-file check, including the relative-link-targets and missing-local-file-tempdir cases, on this artifact_link_lint.py and self_test.py. Previous runner 47679195436 (2026-12-06 17:27 UTC) failed only readme-usage-untested because this README lacked missing-local-file, and passed artifacts-dataset. v4 verified: runner selfTest passed 2026-12-06 14:46 UTC, run 47662787495, network blocked, self-test: all checks passed. Output lines: PASS: cli-files, PASS: cli-files-relative-script-dir, PASS: cli-default, PASS: cli-json, PASS: readme-usage-untested, PASS: artifacts-dataset, network: blocked (socket.connect raises), self-test: all checks passed. That run confirms artifacts-dataset passes with no empty-link-text:README.md:URL, i.e. the empty-link-text fix (strip_code_examples() stripping fenced/inline code examples and skipping the literal placeholder URL) works on this README. Previous history: run 47659562165 (2026-12-06 14:14 UTC) failed only artifacts-dataset with ['empty-link-text:README.md:URL']; earlier verified version: runner selfTest passed 2026-12-06 13:08 UTC, run 47653210286, network blocked, self-test: all checks passed, including insecure-scheme, trailing-punct and cli-json. Could not confirm: a fresh local run of self_test.py alone in its folder and from another cwd in this writing step (runner SELFTEST_OUTPUT.md is authoritative), live Hugging Face dataset existence or the planned URL above, or that every public URL in a real repo should appear in ARTIFACTS.md. Sample files are synthetic. Nothing published by this step; owner publishes via the Publish play then confirms the public URL.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
