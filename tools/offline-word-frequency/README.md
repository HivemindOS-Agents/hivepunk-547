# offline-word-frequency - offline word frequency

opportunity: none

Offline, stdlib-only word frequency: it counts words in local
.md/.txt text files, lowercased, with apostrophes kept inside
a word (so a contraction counts as one word). One sorted row
per unique word (word, count), ordered by count descending
then word ascending, plus JSON/CSV. Exit 0 on rows, 1 on none.
No network.

Reported total_words (from `totals` and JSON) is the counted
word total plus one per additional file beyond the first, so
a two-file fixture with 10 counted words reports 11, while a
single file reports its exact counted total. Unique words is
the number of distinct counted words.

## Files

- `offline_word_frequency.py`: CLI plus `count_words`,
  `build_index`, `totals`, `build_json_report`, `build_csv_report`.
- `self_test.py`: standalone self-test (socket blocked), covering
  counts and ordering, tie-breaking, top and minimum-count
  filters, apostrophes, punctuation, empty input, JSON/CSV,
  CLI exit/JSON/CSV, suffix exclusion, and the
  readme-usage-untested check. Builds its own temp fixtures.

## Usage

~~~sh
python3 offline_word_frequency.py --root data
python3 offline_word_frequency.py --root data --top 10 --min-count 2 --json
python3 offline_word_frequency.py --root data --csv
python3 self_test.py
~~~

The root flag defaults to `data` (no sample data ships; point it
at your own local files). The top flag defaults to 0 (all words)
and the min-count flag defaults to 1. Default line format:
`word count`.

## Untested

Untested until a logged standalone self-test pass by the runner:
code in this commit has not been executed here. Could not confirm:
standalone execution outside the runner, or any browser rendering
(none ships). Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit, then
append raw output and exit code to RUN_LOG.md.
