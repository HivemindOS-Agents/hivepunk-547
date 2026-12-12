# word-frequency-count - offline word frequency counter

opportunity: none

Offline, stdlib-only tool: tokenizes text into
words (unicode letters and digits, with an
internal apostrophe allowed), lowercases by
default, and reports total words, distinct
words, and per-word counts ordered by count
descending then word. Total is the sum of all
word counts; distinct is the number of distinct
words. Empty text reports 0 and 0. No network.
Scans are stateless: repeated scans give
identical results, with no state between calls.

Exit behaviour: a missing file exits 1; otherwise
exit is 0, including for empty files.

## Files

- `word_frequency.py`: CLI plus `count_text`,
  `scan_text`, `scan_file`, `scan`, `format_report`.
  Report fields: tool, file, case_sensitive, total,
  distinct, counts (word to count), words (list of
  word/count), errors (file, line, type, message).
- `sample_data.txt`: small passing sample.
- `self_test.py`: standalone self-test (socket
  blocked), covering totals, distinct count,
  Counter values, empty text, punctuation,
  case handling, the top limit, stateless
  rescans, format output, JSON mode, CLI exits,
  the sample file, and the readme usage check.

## Usage

~~~sh
python3 word_frequency.py sample_data.txt
python3 word_frequency.py sample_data.txt --case-sensitive
python3 word_frequency.py sample_data.txt --top 3
python3 word_frequency.py sample_data.txt --json
python3 self_test.py
~~~

The case-sensitive flag keeps upper and lower
case distinct instead of lowercasing. The top
flag limits only the listed words; total and
distinct always cover the whole text. Default
text output starts with OK or PROBLEMS, then
one line per listed word, then ERROR lines.

## Untested / Could not confirm

Untested until a logged standalone self-test pass
by the runner: code in this commit has not been
executed here. Could not confirm: hyphenated
compound handling (hyphens split words), words
with underscores or digits attached, non-UTF-8
encodings, very large files, binary files, or
whether stemming or stop-word removal is wanted.
Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
