# regex-line-search - offline regular-expression search over local text

opportunity: none

Offline, stdlib-only regex search over local `.md`/`.txt`
files, distinct from literal, whole-word and wildcard
search: the pattern is a Python regular expression applied
per line, so a match cannot cross lines. Zero-length
matches are skipped. Case-sensitive unless the ignore-case
flag is given. One sorted row per match (`file, line,
column, match, text`, 1-based, column at match start),
plus JSON/CSV. Exit 0 on matches, 1 on none, 2 on an
invalid pattern. No network.

## Files

- `regex_line_search.py`: CLI plus `compile_pattern`,
  `search_text`, `build_index`, `build_json_report`,
  `build_csv_report`.
- `self_test.py`: standalone self-test (socket blocked),
  covering regex semantics, escaped literals, anchors,
  case and ignore-case, empty/missing/invalid pattern,
  empty-match skipping, cross-line, sorting, JSON/CSV,
  CLI exit/JSON/CSV, and the readme-usage-untested check.
  Builds its own temp fixtures.

## Usage

~~~sh
python3 regex_line_search.py --root data --pattern "\\d+"
python3 regex_line_search.py --root data --pattern cat --ignore-case --json
python3 regex_line_search.py --root data --pattern "\\d+" --csv
python3 self_test.py
~~~

The root flag defaults to `data` (no sample data ships;
point it at your own local files). The pattern flag
defaults to empty, which matches nothing. Default line
format: `file:line:column text`.

## Untested

Untested until a logged standalone self-test pass by the
runner: code in this commit has not been executed here.
Could not confirm: standalone execution outside the
runner, or any browser rendering (none ships). Nothing
published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
