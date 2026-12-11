# mt-other-fixed-phrase-search - literal fixed-string phrase search

opportunity: none

Offline, stdlib-only search: the phrase is matched literally as
a single contiguous fixed string, never split into words and
never treated as a regex, so a multiword phrase matches only
when its words appear together, in order, on one line. Matching
is case-insensitive unless --case-sensitive is given. It prints
one row per occurrence (file, line, column, text), sorted by
file then line then column, plus JSON/CSV. Exit 0 when at least
one match is found, else 1. An empty phrase matches nothing.
No network.

## Files

- `fixed_phrase_search.py`: CLI plus `find_in_line`,
  `search_text`, `search_files`, `build_json_report`,
  `build_csv_report`.
- `self_test.py`: standalone self-test (socket blocked),
  covering multiword-phrase contiguity, literal punctuation/
  regex characters, case handling, columns, empty phrase,
  sorting, JSON/CSV, CLI exits, and the readme usage check.
  Builds its own temp fixtures.

## Usage

~~~sh
python3 fixed_phrase_search.py --root data --phrase "quick brown"
python3 fixed_phrase_search.py --root data --phrase "quick brown" --case-sensitive
python3 fixed_phrase_search.py --root data --phrase "quick brown" --json
python3 fixed_phrase_search.py --root data --phrase "quick brown" --csv
python3 self_test.py
~~~

The root flag defaults to `data` (no sample data ships; point it
at your own local .md/.txt files). Default line format:
`file:line:column text`.

## Untested / Could not confirm

Untested until a logged standalone self-test pass by the
runner: code in this commit has not been executed here.
Could not confirm: standalone execution outside the runner,
phrases spanning multiple lines (by design each line is searched
separately), binary files, overlapping occurrences (columns are
non-overlapping), or any browser rendering (none ships).
Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
