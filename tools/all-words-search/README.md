# all-words-search - offline literal all-terms line search

opportunity: none

Offline, stdlib-only search: it reports lines whose stripped
text contains every literal term at least once in local text
files. Terms are comma-separated and order-independent, so
matching per line requires all terms, not any one. Leading/
trailing whitespace is stripped before comparison (internal
spacing is preserved). Empty term list matches nothing.
Case-sensitive by default; use the ignore-case flag for
case-insensitive comparison (reported text keeps its original
casing). One sorted row per matching line (file, line, column,
text, column always 1, the start of the stripped line), plus
JSON/CSV. Exit 0 on matches, 1 on none. No network.

## Files

- `all_words_search.py`: CLI plus `parse_terms`, `search_text`,
  `build_index`, `build_json_report`, `build_csv_report`.
- `self_test.py`: standalone self-test (socket blocked), covering
  all-terms positions and counts, order independence,
  missing-term non-matches, indented lines, literal dot terms,
  case and ignore-case, empty/missing terms, sorting, JSON/CSV,
  CLI exit/JSON/CSV, and the readme-usage-untested check.
  Builds its own temp fixtures.

## Usage

~~~sh
python3 all_words_search.py --root data --all cat,sat
python3 all_words_search.py --root data --all cat,sat --ignore-case --json
python3 all_words_search.py --root data --all cat,sat --csv
python3 self_test.py
~~~

The root flag defaults to `data` (no sample data ships; point it
at your own local files). The all flag defaults to empty,
which matches nothing. Default line format: `file:line:column text`.

## Untested

Untested until a logged standalone self-test pass by the runner:
code in this commit has not been executed here. Could not confirm:
standalone execution outside the runner, or any browser rendering
(none ships). Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
