# offline-word-frequency - offline word frequency over local text

Offline, stdlib-only word counting over local `.md`/`.txt`
files. Text is tokenized into Unicode word tokens,
lowercased, with punctuation/whitespace as delimiters (so
`Cat,` and `cat.` both count as `cat`). Counts aggregate
across files and rank by count descending, then word
ascending. Optional top-N limit and minimum count. One row
per word (`word count`), plus JSON/CSV. No network.

## Files

- `offline_word_frequency.py`: CLI plus `tokenize`,
  `count_words`, `rank_counts`, `build_index`,
  `build_json_report`, `build_csv_report`.
- `self_test.py`: standalone self-test (socket blocked),
  covering tokenization, case/punctuation, ranking and
  tie-breaking, top/min-count, empty input, JSON/CSV, CLI
  exit/JSON/CSV, and the readme-usage-untested check.
  Builds its own temp fixtures.

## Usage

~~~sh
python3 offline_word_frequency.py --root data
python3 offline_word_frequency.py --root data --top 10 --min-count 2
python3 offline_word_frequency.py --root data --top 5 --json
python3 offline_word_frequency.py --root data --csv
python3 self_test.py
~~~

The root flag defaults to `data` (no sample data ships;
point it at your own local files). Exit 0 when at least one
word passes the minimum count, 1 on none. Default line
format: `word count`. The top flag limits rows after
ranking; the min-count flag (default 1) drops rarer words.

## Untested

Untested until a logged standalone self-test pass by the
runner: code in this commit has not been executed here.
Could not confirm: the prior folder's original self_test.py
contents (not listed among the tools available in this
step), standalone execution outside the runner, or any
browser rendering (none ships). Nothing published by this
step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
