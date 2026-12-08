# artifact-link-lint — opp-547-2002

Offline Markdown artifact link linter. No network. Stdlib only.

Dataset: hivepunk-547-db38b7a4/opp-547-2002-artifact-link-lint-v1
Planned URL: https://huggingface.co/datasets/hivepunk-547-db38b7a4/opp-547-2002-artifact-link-lint-v1
Note: planned, not confirmed live — see Could not confirm below.

## App page

Static offline page: `app/index.html`. It explains offline use,
shows a `--json-report` example, and lists sample links and the
synthetic fixture files in `data/`. It does not run the linter in
a browser. Open it with any local HTML viewer; no server needed.

## Usage

~~~sh
python3 artifact_link_lint.py
python3 artifact_link_lint.py README.md ARTIFACTS.md
python3 artifact_link_lint.py --json README.md ARTIFACTS.md
python3 artifact_link_lint.py --json-report README.md ARTIFACTS.md
python3 artifact_link_lint.py --json-report --include-placeholders README.md ARTIFACTS.md
python3 artifact_link_lint.py --include-placeholders README.md ARTIFACTS.md
python3 artifact_link_lint.py --json --include-placeholders README.md ARTIFACTS.md
python3 self_test.py
~~~

With no arguments it scans Markdown files beside the script. With
file arguments it scans those files. Relative input paths are
resolved beside the script first. `--json` prints a JSON list of
problem strings and keeps the same shape with or without
`--include-placeholders`.

`--json-report` (v7) prints an offline JSON report object for the
same existing lint findings: `build_json_report(files)` in code,
or `--json-report` on the CLI. It is a JSON object (not the
`--json` list) with tool/dataset, format=json-report, valid,
problem_count, check_counts (counts by check prefix such as
invalid-url, duplicate-url, missing-local-file, placeholder-url),
problems (the full sorted list, identical to findings), and a
per-file breakdown (file, url_count, problem_count, problems).
It is deterministic (sorted, no timestamp, no network) and
composes with `--include-placeholders`. `--json` output is
unchanged.

## Checks

- invalid-url, insecure-scheme, trailing-punct
- duplicate-url, duplicate-url-global, not-in-artifacts, missing-file
- empty-link-text, unbalanced-paren
- missing-local-file: relative Markdown link targets that do not
  exist on disk beside the linking file (anchors and external
  URLs ignored)
- placeholder-host: bare placeholder-host URLs in prose
- placeholder-url (v6, opt-in only): Markdown link targets whose
  host is a placeholder host — example.com or a subdomain of it,
  localhost, or 127.0.0.1, with or without a port. Enabled only
  via `--include-placeholders`; default output is unchanged
  without that flag. Emits problems prefixed placeholder-url:
- missing-label: required labels Untested and Could not confirm

Bare prose mentions of placeholder hosts are not placeholder-url
findings; only Markdown link targets are, and code examples are
stripped first. Example valid URL: https://docs.python.org/3/library/os.html

## Status

v6, including the placeholder-url check and --include-placeholders,
is runner-verified: the logged SELFTEST_OUTPUT.md pass at
2026-12-07 03:33 UTC, run 47743162843, shows all checks PASS
(including v6-cli-flag, v6-cli-default-unchanged and
v6-json-flag-list) and ends with 'self-test: all checks passed'.

Extended malformed-link fixtures (data/malformed_bare_urls.md,
data/malformed_duplicate_links.md,
data/malformed_broken_relative_links.md) are runner-verified on
the logged evidence for this folder only: SELFTEST_OUTPUT.md pass
at 2026-12-07 15:26 UTC, run 47853995581, shows fixture checks
PASS and ends with 'self-test: all checks passed' with network blocked.

v7 (--json-report / build_json_report) is runner-verified on
the logged evidence for this folder only: SELFTEST_OUTPUT.md pass
at 2026-12-07 17:36 UTC, run 47880677118,
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47880677118
shows v7-report-good-valid, v7-report-fixture-bare,
v7-report-fixture-duplicate, v7-report-fixture-broken and
v7-report-json-roundtrip PASS and ends with
'self-test: all checks passed' with network blocked.
SELFTEST_OUTPUT.md was not hand-written; only runner output is
authoritative for this marker.

App page (app/index.html) is runner-verified on the logged
evidence for this folder only: SELFTEST_OUTPUT.md pass at
2026-12-07 23:00 UTC, run 47939856875,
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47939856875
shows app-page-exists, app-page-references-tool,
app-page-references-fixtures, app-page-offline-sample and
readme-app-page PASS and ends with 'self-test: all checks passed'
with network blocked.

## Untested

Could not confirm: a fresh run of self_test.py in this writing step
(the runner result is authoritative), and live Hugging Face dataset
existence for the planned dataset URL above.

## Scope

Do not touch agent-memory-lint-fixtures.
