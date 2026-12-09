# whole-word-search - offline literal whole-word search over local text

opportunity: none

Offline, stdlib-only search distinct from substring, prefix,
suffix and regex search: it reports literal words only when
they are not preceded or followed by a word character, so
catalog and hotcat do not count for cat, while a word followed
by a comma or full stop does count. Matching is per line, so
a match cannot cross lines. Empty word matches nothing.
Case-sensitive by default; use the ignore-case flag for
case-insensitive comparison (reported text keeps its original
casing). One sorted row per match (file, line, column, text,
column at the first character of the word in the stripped
line), plus JSON/CSV. Exit 0 on matches, 1 on none. No network.

## Files

- `whole_word_search.py`: CLI plus `whole_word_pattern`,
  `search_text`, `build_index`, `build_json_report`,
  `build_csv_report`.
- `self_test.py`: standalone self-test (socket blocked), covering
  whole-word semantics (not substring), punctuation boundaries,
  underscore handling, literal dot, case and ignore-case,
  empty/missing word, cross-line, sorting, JSON/CSV, CLI
  exit/JSON/CSV, and the readme-usage-untested check. Builds
  its own temp fixtures.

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
