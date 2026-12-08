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

## Usage

~~~sh
python3 artifact_link_lint.py --json-report README.md
python3 self_test.py
~~~

Open `app/index.html` with any local HTML viewer; no server needed.

## Status

**The page is untested until a logged standalone self-test pass.**
SELFTEST_OUTPUT.md is not hand-written; runner output is authoritative.

## Untested

Could not confirm: browser rendering, that the page JavaScript and
the Python linter agree on every edge case, live Hugging Face dataset
existence. Nothing was published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md for this commit.
