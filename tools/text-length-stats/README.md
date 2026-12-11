# text-length-stats - offline text length analyser

opportunity: none

Offline, stdlib-only analyser: reports total characters,
characters without whitespace, total lines, total words,
unique word count, longest word length, reading time at
200 words per minute, and per-word frequencies. Tokens are
lowercase alphanumeric sequences with an optional
apostrophe suffix, so case and surrounding punctuation do
not create separate tokens. total_words is derived from
the frequency Counter, so totals always match frequencies.
No network.

Exit behaviour: a missing file exits 1; otherwise 0.

## Files

- `text_stats.py`: CLI plus `analyze_text`, `analyze_file`,
  `tokenize`, `format_report`. JSON report fields: tool,
  file, total_characters, characters_without_whitespace,
  total_lines, total_words, unique_words,
  longest_word_length, reading_time_minutes, frequencies,
  errors (each: file, line, type, message).
- `sample_data.txt`: small example text (the fox appears
  most often; 11 words, 9 unique).
- `self_test.py`: standalone self-test (socket blocked),
  covering empty text, punctuation, apostrophes, case
  folding, totals against a Counter, format output, JSON
  mode, CLI exits, the sample file, and the readme usage
  check.

## Usage

~~~sh
python3 text_stats.py sample_data.txt
python3 text_stats.py sample_data.txt --json
python3 self_test.py
~~~

Default text output starts with OK or PROBLEMS, then one
line per word in descending frequency order, then one
ERROR line per error.

## Untested / Could not confirm

Untested until a logged standalone self-test pass by the
runner: code in this commit has not been executed here.
Could not confirm: words containing non-ASCII letters
(token pattern is ASCII), hyphenated compounds (split into
separate tokens), encodings other than UTF-8, very large
files, binary files, reading speeds other than 200 wpm,
or any browser rendering (none ships). Nothing published
by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
