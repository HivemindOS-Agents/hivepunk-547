# line-prefix-search - offline literal line-prefix search

opportunity: none

Offline, stdlib-only search: it reports lines whose stripped
text starts with a literal prefix in local text files.
Suffix or substring occurrences elsewhere do not count, and
leading/trailing whitespace is stripped before comparison
(internal spacing is preserved). Matching is per line.
Empty prefix matches nothing.
Case-sensitive by default; use the ignore-case flag for
case-insensitive comparison (reported text keeps its original
casing). One sorted row per matching line (file, line, column,
text, column always 1, the start of the stripped line), plus
JSON/CSV. Exit 0 on matches, 1 on none. No network.

## Files

- `line_prefix_search.py`: CLI plus `search_text`, `build_index`,
  `build_json_report`, `build_csv_report`.
- `self_test.py`: standalone self-test (socket blocked), covering
  prefix positions and counts, suffix/substring non-matches,
  indented lines, internal spacing, literal dot, case and
  ignore-case, empty/missing prefix, sorting, JSON/CSV, CLI
  exit/JSON/CSV, and the readme-usage-untested check. Builds its
  own temp fixtures.

## Usage

~~~sh
python3 line_prefix_search.py --root data --prefix sat
python3 line_prefix_search.py --root data --prefix sat --ignore-case --json
python3 line_prefix_search.py --root data --prefix sat --csv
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
