# substring-search - offline literal substring search over local text

opportunity: none

Offline, stdlib-only search: it reports every non-overlapping
literal occurrence of the search text within each line of local
text files, including occurrences inside words. Matching is
per line, so a match cannot cross lines. Empty search text
matches nothing. Case-sensitive by default; use the ignore-case
flag for case-insensitive comparison (reported text keeps its
original casing). One sorted row per match (file, line, column,
text, column at the first character of the match in the stripped
line), plus JSON/CSV. Exit 0 on matches, 1 on none. No network.

## Files

- `substring_search.py`: CLI plus `search_text`, `build_index`,
  `build_json_report`, `build_csv_report`.
- `self_test.py`: standalone self-test (socket blocked), covering
  substring positions and counts, multiple matches per line,
  inside-word matches, non-overlapping matches, literal dot,
  case and ignore-case, empty/missing text, cross-line, sorting,
  JSON/CSV, CLI exit/JSON/CSV, and the readme-usage-untested
  check. Builds its own temp fixtures.

## Usage

~~~sh
python3 substring_search.py --root data --text cat
python3 substring_search.py --root data --text cat --ignore-case --json
python3 substring_search.py --root data --text cat --csv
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
