# artifact-link-lint-page — static offline page

opportunity: none

Static offline page wrapping a copy of `artifact_link_lint.py`
(from the capped `tools/opp-547-2002-artifact-link-lint/` folder,
which was not edited). No network, stdlib only for the CLI.

## Files

- `app/index.html`: paste Markdown, click Check links, see
  bare/invalid, duplicate, broken (relative, not disk-verified in
  a browser), insecure-http, empty-link-text and missing-label
  findings, plus copyable usage instructions and copyable results.
  No external resources, fetch, or network calls.
- `artifact_link_lint.py`: copy of the existing linter CLI core.
- `self_test.py`: offline self-test (socket blocked).
- `ARTIFACTS.md`: artifact list with repository links.

## Usage

~~~sh
python3 artifact_link_lint.py --json-report README.md ARTIFACTS.md
python3 self_test.py
~~~

Open `app/index.html` with any local HTML viewer; no server needed.

## Status

Standalone self-test passed in logged run 48071545329:
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48071545329
(2026-12-08 13:34 UTC), ending 'self-test: all checks passed'.
SELFTEST_OUTPUT.md is written by the runner, not hand-written;
runner output there is authoritative for future runs.

## Untested

Could not confirm: browser rendering, that the page JavaScript and
the Python linter agree on every edge case, live Hugging Face dataset
existence. Nothing was published by this step.

Left for owner: check runner-written SELFTEST_OUTPUT.md after this
commit; publish remains for the owner's Publish play.
