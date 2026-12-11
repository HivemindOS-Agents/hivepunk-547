# word-frequency-count - offline word frequency

opportunity: none

Offline, stdlib-only counter: text is lowercased and tokens are
maximal alphanumeric sequences, so punctuation, hyphens and
apostrophes separate tokens. It reports total words, unique
words, and a per-word count, sorted by count descending then
word ascending, plus JSON/CSV. Exit 0 when at least one word
is found, else 1. No network.

## Files

- `word_frequency.py`: CLI plus `tokenize`, `count_words`,
  `count_files`, `sorted_rows`, `build_json_report`,
  `build_csv_report`.
- `self_test.py`: standalone self-test (socket blocked),
  covering tokenizing, case folding, punctuation/hyphen/
  apostrophe splitting, total and unique counting, sorting,
  JSON/CSV, CLI exit/JSON/CSV, and the readme usage check.
  Builds its own temp fixtures.

## Usage

~~~sh
python3 word_frequency.py --root data
python3 word_frequency.py --root data --top 10
python3 word_frequency.py --root data --json
python3 word_frequency.py --root data --csv
python3 self_test.py
~~~

The root flag defaults to `data` (no sample data ships; point
it at your own local .md/.txt files). Default line format:
`word count`.

## Untested / Could not confirm

Untested until a logged standalone self-test pass by the
runner: code in this commit has not been executed here.
Could not confirm: standalone execution outside the runner,
non-ASCII/Unicode word characters (tokens are ASCII
[a-z0-9] after lowercasing), or any browser rendering (none
ships). Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
