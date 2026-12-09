# whole-word-search - offline literal whole-word search

opportunity: none

Offline, stdlib-only search: it reports, per line, the first
whole-word occurrence of a literal query in local text files.
A whole word means the characters immediately before and after
the match (if any) are not letters, digits or underscore, so
substring, prefix-only and suffix-only hits inside a longer word
do not count. Leading/trailing whitespace is stripped before
searching, and the reported column is the 1-based position of
the first whole-word match in the stripped line. Query
punctuation is literal. Empty query matches nothing.
Case-sensitive by default; use the ignore-case flag for
case-insensitive comparison (reported text keeps its original
casing). One sorted row per matching line (file, line, column,
text), plus JSON/CSV. Exit 0 on matches, 1 on none. No network.

## Files

- `whole_word_search.py`: CLI plus `search_text`, `build_index`,
  `build_json_report`, `build_csv_report`.
- `self_test.py`: standalone self-test (socket blocked), covering
  whole-word positions and counts, substring non-matches,
  punctuation boundaries, first occurrence, indented lines,
  literal dot, case and ignore-case, empty/missing word,
  sorting, JSON/CSV, CLI exit/JSON/CSV, and the
  readme-usage-untested check. Builds its own temp fixtures.

## Usage

~~~sh
python3 whole_word_search.py --root data --word cat
python3 whole_word_search.py --root data --word cat --ignore-case --json
python3 whole_word_search.py --root data --word cat --csv
python3 self_test.py
~~~

The root flag defaults to `data` (no sample data ships; point it
at your own local files). The word flag defaults to empty,
which matches nothing. Default line format: `file:line:column text`.

## Untested

Untested until a logged standalone self-test pass by the runner:
code in this commit has not been executed here. Could not confirm:
standalone execution outside the runner, or any browser rendering
(none ships). Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
