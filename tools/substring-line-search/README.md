# substring-line-search - offline literal substring-per-line search

opportunity: none

Offline, stdlib-only search: it reports lines whose stripped
text contains a literal substring anywhere (as prefix, suffix,
middle, or whole line) in local text files. Leading/trailing
whitespace is stripped before searching, and the reported column
is the 1-based position of the first occurrence in the stripped
line. Matching is per line; only the first occurrence per line
is reported. Empty query matches nothing.
Case-sensitive by default; use the ignore-case flag for
case-insensitive comparison (reported text keeps its original
casing). One sorted row per matching line (file, line, column,
text), plus JSON/CSV. Exit 0 on matches, 1 on none. No network.

## Files

- `substring_line_search.py`: CLI plus `search_text`, `build_index`,
  `build_json_report`, `build_csv_report`.
- `self_test.py`: standalone self-test (socket blocked), covering
  substring positions and columns, prefix/middle/suffix matches,
  first occurrence on a line, indented lines, literal dot, case
  and ignore-case, empty/missing query, sorting, JSON/CSV, CLI
  exit/JSON/CSV, and the readme-usage-untested check. Builds its
  own temp fixtures.

## Usage

~~~sh
python3 substring_line_search.py --root data --contains sat
python3 substring_line_search.py --root data --contains sat --ignore-case --json
python3 substring_line_search.py --root data --contains sat --csv
python3 self_test.py
~~~

The root flag defaults to `data` (no sample data ships; point it
at your own local files). The contains flag defaults to empty,
which matches nothing. Default line format: `file:line:column text`.

## Untested

Untested until a logged standalone self-test pass by the runner:
code in this commit has not been executed here. Could not confirm:
standalone execution outside the runner, or any browser rendering
(none ships). Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
