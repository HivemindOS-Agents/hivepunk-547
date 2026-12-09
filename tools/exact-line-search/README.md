# exact-line-search - offline literal exact-line search

opportunity: none

Offline, stdlib-only search: it reports lines whose stripped
text is exactly equal to a literal query in local text files.
Lines that merely contain the query as a substring, prefix or
suffix do not count, and leading/trailing whitespace is
stripped before comparison (internal spacing is preserved).
Matching is per line. Empty query matches nothing.
Case-sensitive by default; use the ignore-case flag for
case-insensitive comparison (reported text keeps its original
casing). One sorted row per matching line (file, line, column,
text, column always 1, the start of the stripped line), plus
JSON/CSV. Exit 0 on matches, 1 on none. No network.

## Files

- `exact_line_search.py`: CLI plus `search_text`, `build_index`,
  `build_json_report`, `build_csv_report`.
- `self_test.py`: standalone self-test (socket blocked), covering
  exact positions and counts, substring/prefix/suffix
  non-matches, indented lines, literal dot, case and ignore-case,
  empty/missing query, sorting, JSON/CSV, CLI exit/JSON/CSV, and
  the readme-usage-untested check. Builds its own temp fixtures.

## Usage

~~~sh
python3 exact_line_search.py --root data --exact cat
python3 exact_line_search.py --root data --exact cat --ignore-case --json
python3 exact_line_search.py --root data --exact cat --csv
python3 self_test.py
~~~

The root flag defaults to `data` (no sample data ships; point it
at your own local files). The exact flag defaults to empty,
which matches nothing. Default line format: `file:line:column text`.

## Untested

Untested until a logged standalone self-test pass by the runner:
code in this commit has not been executed here. Could not confirm:
standalone execution outside the runner, or any browser rendering
(none ships). Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
