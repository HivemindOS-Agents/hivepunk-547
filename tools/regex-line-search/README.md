# regex-line-search - offline regex line search

opportunity: none

Offline, stdlib-only search: it reports lines whose stripped
text matches a Python regular expression in local text files,
one row per matching line (first match sets the column).
Leading/trailing whitespace is stripped before matching
(internal spacing is preserved). Empty or invalid pattern
matches nothing. Case-sensitive by default; use the ignore-case
flag to add case-insensitive matching (reported text keeps its
original casing). One sorted row per matching line (file, line,
column, text; column is the 1-based start of the first match
in the stripped line), plus JSON/CSV. Exit 0 on matches, 1 on
none. No network.

## Files

- `regex_line_search.py`: CLI plus `compile_pattern`,
  `search_text`, `build_index`, `build_json_report`,
  `build_csv_report`.
- `self_test.py`: standalone self-test (socket blocked), covering
  regex positions and counts, columns, anchors, indented lines,
  case and ignore-case, empty/invalid/missing patterns, sorting,
  JSON/CSV, CLI exit/JSON/CSV, and the readme-usage-untested
  check. Builds its own temp fixtures.

## Usage

~~~sh
python3 regex_line_search.py --root data --pattern cat[0-9]+
python3 regex_line_search.py --root data --pattern cat[0-9]+ --ignore-case --json
python3 regex_line_search.py --root data --pattern cat[0-9]+ --csv
python3 self_test.py
~~~

The root flag defaults to `data` (no sample data ships; point it
at your own local files). The pattern flag defaults to empty,
which matches nothing. Default line format: `file:line:column text`.

## Untested

Untested until a logged standalone self-test pass by the runner:
code in this commit has not been executed here. Could not confirm:
standalone execution outside the runner, or any browser rendering
(none ships). Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
