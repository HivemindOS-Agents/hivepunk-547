# fixed-string-search - offline fixed (literal) string search over local text

opportunity: none

Offline, stdlib-only search: it reports every literal
occurrence of the search text within each line of local text
files, including overlapping occurrences. After a match the
search advances by one character, so overlapping matches are
counted: searching for ana in banana reports columns 2 and 4,
and aa in aaaa reports columns 1, 2 and 3. Matching is per
line, so a match cannot cross lines. Empty search text
matches nothing. Case-sensitive by default; use the ignore-case
flag for case-insensitive comparison (reported text keeps its
original casing). One sorted row per match (file, line, column,
text, column at the first character of the match in the stripped
line), plus JSON/CSV. Exit 0 on matches, 1 on none. No network.

## Files

- `fixed_string_search.py`: CLI plus `search_text`, `build_index`,
  `build_json_report`, `build_csv_report`.
- `self_test.py`: standalone self-test (socket blocked), covering
  fixed-string positions and counts, overlapping matches
  (ana in banana, aa in aaaa), multiple matches per line,
  inside-word matches, literal dot, case and ignore-case,
  empty/missing text, cross-line, sorting, JSON/CSV, CLI
  exit/JSON/CSV, and the readme-usage-untested check. Builds
  its own temp fixtures.

## Usage

~~~sh
python3 fixed_string_search.py --root data --text cat
python3 fixed_string_search.py --root data --text cat --ignore-case --json
python3 fixed_string_search.py --root data --text cat --csv
python3 self_test.py
~~~

The root flag defaults to `data` (no sample data ships; point it
at your own local files). The text flag defaults to empty,
which matches nothing. Default line format: `file:line:column text`.

## Untested

Untested until a logged standalone self-test pass by the runner:
code in this commit has not been executed here. Could not confirm:
standalone execution outside the runner, or any browser rendering
(none ships). Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
