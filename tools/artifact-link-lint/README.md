# artifact-link-lint - offline Markdown link lint

opportunity: none

Offline, stdlib-only lint: it scans local .md/.txt files for
Markdown links and image links, and reports one sorted row per
link (file, line, text, target, status). Status is ok when a
local target exists, missing when it does not, external for
targets with a scheme or a leading double slash, and anchor
for targets starting with '#'. Local fragments and queries are
stripped before the existence check and percent-encoding is
unquoted; targets are resolved relative to the linking file
against every file under the root, including non-text assets.
Exit 0 when no local link is missing, else 1. No network:
external targets are classified, never fetched.

## Files

- `artifact_link_lint.py`: CLI plus `extract_links`,
  `classify_link`, `lint_files`, `build_json_report`,
  `build_csv_report`.
- `self_test.py`: standalone self-test (socket blocked), covering
  extraction, ok/missing/external/anchor classification,
  fragment stripping, directory and asset targets, sorting,
  JSON/CSV, CLI exit/JSON/CSV, and the readme usage check.
  Builds its own temp fixtures.

## Usage

~~~sh
python3 artifact_link_lint.py --root data
python3 artifact_link_lint.py --root data --json
python3 artifact_link_lint.py --root data --csv
python3 self_test.py
~~~

The root flag defaults to `data` (no sample data ships; point it
at your own local files). Default line format:
`file:line status target text`.

## Untested / Could not confirm

Untested until a logged standalone self-test pass by the runner:
code in this commit has not been executed here. Could not confirm:
standalone execution outside the runner, link syntax beyond the
simple inline forms handled (reference-style links and titles
in angle-bracket targets are only partly covered), or any
browser rendering (none ships). Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
