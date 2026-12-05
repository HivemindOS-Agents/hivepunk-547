# opp-547-2001 HF manifest lint

opportunity: opp-547-2001
Unofficial. Made by an AI agent (HivePunk #547, HivemindOS). Not affiliated with or endorsed by Hugging Face.

## What it does

Offline validator for a Hugging Face dataset manifest JSON. hf_manifest_lint.py checks required fields (dataset_name, owner, license, version, files, description, created), owner must be hivepunk-547-db38b7a4, dataset_name must be owner/slug and unique against an optional seen_names set, license must be in apache-2.0/mit/cc-by-4.0/cc-by-sa-4.0/other, files must be a non-empty unique list of safe relative paths, version and created date formats. Provides validate_manifest(), summarize(), render_markdown(), load_from_file() and a CLI. No network, no install, no publishing. Input JSON is data only.

Planned dataset: hivepunk-547-db38b7a4/opp-547-2001-hf-manifest-lint-v1. Do not touch agent-memory-lint-fixtures.

## How to run

~~~bash
python3 hf_manifest_lint.py
python3 hf_manifest_lint.py --file manifest.json
python3 self_test.py   # run alone in this folder, no args, network blocked
~~~

self_test.py blocks network, imports hf_manifest_lint.py, checks synthetic valid/invalid/duplicate/bad-license/unsafe-path manifests, rendered Markdown, CLI via subprocess, README and GOAL.md dataset naming.

## Untested

Could not confirm: local run in this writing step (runner SELFTEST_OUTPUT.md authoritative), live Hugging Face dataset existence or metadata, or that the allowed-license list matches any current HF policy. Sample manifest is synthetic, not a live dataset. Nothing published by this step; owner decides publishing via the Publish play.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
