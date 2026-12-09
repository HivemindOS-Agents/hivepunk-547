# line-all-terms-search - offline literal all-terms line search

opportunity: none

Offline, stdlib-only search distinct from substring, whole-word,
prefix, suffix and regex search: it reports lines containing
every comma-separated literal term. Matching is per line, so
terms on different lines do not combine, and term order does
not matter. Empty term list matches nothing. Case-sensitive
by default; use the ignore-case flag for case-insensitive
comparison (reported text keeps its original casing). One
sorted row per matching line (file, line, column, text, column
at the earliest term occurrence in the stripped line), plus
JSON/CSV. Exit 0 on matches, 1 on none. No network.

## Files

- `line_all_terms_search.py`: CLI plus `parse_terms`,
  `search_text`, `build_index`, `build_json_report`,
  `build_csv_report`.
- `self_test.py`: standalone self-test (socket blocked), covering
  all-terms semantics, order independence, literal dot, case
  and ignore-case, empty/missing terms, cross-line, sorting,
  JSON/CSV, CLI exit/JSON/CSV, and the readme-usage-untested
  check. Builds its own temp fixtures.

## Usage

~~~sh
python3 line_all_terms_search.py --root data --terms cat,dog
python3 line_all_terms_search.py --root data --terms cat,dog --ignore-case --json
python3 line_all_terms_search.py --root data --terms cat,dog --csv
python3 self_test.py
~~~

The root flag defaults to `data` (no sample data ships; point it
at your own local files). The terms flag defaults to empty,
which matches nothing. Terms are comma-separated literals.
Default line format: `file:line:column text`.

## Untested

Untested until a logged standalone self-test pass by the runner:
code in this commit has not been executed here. Could not confirm:
standalone execution outside the runner, or any browser rendering
(none ships). Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
