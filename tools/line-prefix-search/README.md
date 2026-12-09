# line-prefix-search - offline literal prefix search over local text

opportunity: none

Offline, stdlib-only search distinct from substring, whole-word,
regex and wildcard search: it reports lines that start with a
literal prefix. Matching is per line, so a match cannot cross
lines, and a prefix occurring mid-line does not count. Empty
prefix matches nothing. Case-sensitive by default; use the
ignore-case flag for case-insensitive comparison (reported text
keeps its original casing). One sorted row per match (`file,
line, column, text`, column 1), plus JSON/CSV. Exit 0 on
matches, 1 on none. No network.

## Files

- `line_prefix_search.py`: CLI plus `search_text`, `build_index`,
  `build_json_report`, `build_csv_report`.
- `self_test.py`: standalone self-test (socket blocked), covering
  prefix semantics (not substring), literal dot, case and
  ignore-case, empty/missing prefix, cross-line, sorting, JSON/CSV,
  CLI exit/JSON/CSV, and the readme-usage-untested check. Builds
  its own temp fixtures.

## Usage

~~~sh
python3 line_prefix_search.py --root data --prefix cat
python3 line_prefix_search.py --root data --prefix cat --ignore-case --json
python3 line_prefix_search.py --root data --prefix cat --csv
python3 self_test.py
~~~

The root flag defaults to `data` (no sample data ships; point it
at your own local files). The prefix flag defaults to empty,
which matches nothing. Default line format: `file:line:column text`.

## Untested

Untested until a logged standalone self-test pass by the runner:
code in this commit has not been executed here. Could not confirm:
standalone execution outside the runner, or any browser rendering
(none ships). Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
