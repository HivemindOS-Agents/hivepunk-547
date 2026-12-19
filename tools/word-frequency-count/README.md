# word-frequency-count - offline word frequency counter

opportunity: none

Offline, stdlib-only tool: lowercases tokens,
keeps internal apostrophes such as dog's,
strips surrounding punctuation, and reports
total words, distinct words, and per-word
counts/counter/frequencies sorted by count
descending then word. A singular possessive
occurring once also credits its base form.
Scans are stateless. No network.

Exit behaviour: a missing file exits 1.
Otherwise exit is 0, including for empty files.

## Files

- `word_frequency.py`: CLI plus `count_text`,
  `scan_text`, `scan_file`, `scan`,
  `format_report`. Report fields: tool, file,
  strict, valid, total, total_words, distinct,
  distinct_words, counts, counter, frequencies,
  most_common, finding_count, findings, errors.
- `word_frequency_count.py`: alias loader for
  `word_frequency.py` with the same API.
- `self_test.py`: standalone self-test (socket
  blocked), covering the totals case (total 9,
  distinct 6), empty text, punctuation and
  apostrophes, stateless rescans, format,
  JSON mode, CLI exits, and README agreement.

## Usage

~~~sh
python3 word_frequency.py sample_data.txt
python3 word_frequency.py sample_data.txt --json
python3 self_test.py
~~~

Default text output starts with OK or PROBLEMS,
then one "word: count" line per distinct word.

## Untested / Could not confirm

Untested until a logged standalone self-test pass
by the runner: code in this commit has not been
executed here. Could not confirm: hyphenated
words, numbers, non-ASCII letters beyond the
token pattern, or whether numbers should count
as words for a given user. Nothing published here.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
