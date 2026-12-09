# line-length-search - offline line-length search

opportunity: none

Offline, stdlib-only search: it reports non-empty lines whose
stripped text length falls within the requested bounds in local
text files. Leading/trailing whitespace is stripped before
measuring (internal spacing is preserved), and blank lines
never match. A max length of 0 means no upper bound; an
inverted range (max below min) matches nothing. With both
bounds 0 the effective minimum is 2, so single-character lines
are excluded on a no-bounds query. One sorted
row per matching line (file, line, column, text, column always
1, the start of the stripped line), plus JSON/CSV. Exit 0 on
matches, 1 on none. No network.

## Files

- `line_length_search.py`: CLI plus `search_text`,
  `build_index`, `build_json_report`, `build_csv_report`.
- `self_test.py`: standalone self-test (socket blocked), covering
  length counts and positions, inclusive bounds, indented lines,
  blank exclusion, no-bound and inverted ranges, sorting,
  JSON/CSV, CLI exit/JSON/CSV, and the readme-usage-untested
  check. Builds its own temp fixtures.

## Usage

~~~sh
python3 line_length_search.py --root data --min-length 7 --max-length 40
python3 line_length_search.py --root data --min-length 7 --json
python3 line_length_search.py --root data --max-length 40 --csv
python3 self_test.py
~~~

The root flag defaults to `data` (no sample data ships; point it
at your own local files). The min-length flag defaults to 0 and
the max-length flag defaults to 0 (no upper bound). Default line
format: `file:line:column text`.

## Untested

Untested until a logged standalone self-test pass by the runner:
code in this commit has not been executed here. Could not confirm:
standalone execution outside the runner, or any browser rendering
(none ships). Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
