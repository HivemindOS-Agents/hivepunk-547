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
python3 self_test.py
~~~

With no arguments it scans Markdown files beside the script. With
file arguments it scans those files. Relative input paths are
resolved beside the script first.

`--json-report` prints one deterministic JSON object with tool,
dataset, format=json-report, valid, problem_count, check_counts
(counts by check prefix such as invalid-url, duplicate-url,
missing-local-file, placeholder-url, insecure-http), problems and
a per-file breakdown. `--json` prints a JSON list of problem
strings. Both compose with `--include-placeholders`.

Exit code: 0 when there are no findings, 1 when there is at least
one finding (any check, including insecure-http).

## Checks

- invalid-url, insecure-scheme, trailing-punct
- insecure-http (v8): any `http://` URL (Markdown link target or
  bare URL) is flagged as insecure-http:<file>:<url>. Distinct
  from insecure-scheme, which is unchanged. Counted in
  --json-report check_counts and gates the exit code.
- duplicate-url, duplicate-url-global, not-in-artifacts, missing-file
- empty-link-text, unbalanced-paren
- missing-local-file: relative Markdown link targets that do not
  exist on disk beside the linking file (anchors and external
  URLs ignored)
- placeholder-host: bare placeholder-host URLs in prose
- placeholder-url (v6, opt-in only): Markdown link targets whose
  host is a placeholder host. Enabled only via
  `--include-placeholders`.
- missing-label: required labels Untested and Could not confirm

Example valid URL: https://docs.python.org/3/library/os.html

## Status

v6 (placeholder-url) and v7 (--json-report / build_json_report)
and the app page are runner-verified on the logged evidence for
this folder only (latest logged pass: 2026-12-07 23:00 UTC, run
47939856875, ending 'self-test: all checks passed').

v8 (insecure-http check, data/malformed_insecure_http.md fixture,
and the insecure-http self-test cases) is runner-verified on the
logged evidence for this folder only (latest logged pass:
2026-12-08 03:27 UTC, run 47978914672,
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47978914672
ending 'self-test: all checks passed', including
insecure-http-good, insecure-http-fixture, insecure-http-json-roundtrip).
SELFTEST_OUTPUT.md was not hand-written.

## Untested

Could not confirm: live Hugging Face dataset existence for the
planned dataset URL above.

## Scope

Do not touch agent-memory-lint-fixtures.
