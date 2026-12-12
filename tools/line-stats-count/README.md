# line-stats-count - offline line statistics

opportunity: none

Offline, stdlib-only tool: counts total lines,
blank lines (empty or whitespace only), non-blank
lines, total characters excluding line breaks,
longest line length, and average line length
characters per line, rounded to two decimals.
Empty text reports all zeros. A trailing newline
does not create an extra line. No network. Scans
are stateless: repeated scans give identical
results, with no state between calls.

Exit behaviour: a missing file exits 1; otherwise
exit is 0, including for empty files.

## Files

- `line_stats.py`: CLI plus `count_text`,
  `scan_text`, `scan_file`, `scan`,
  `format_report`. Report fields: tool, file,
  total_lines, blank_lines, nonblank_lines,
  total_chars, longest_line_length,
  average_line_length, errors (file, line,
  type, message).
- `sample_data.txt`: small passing sample.
- `self_test.py`: standalone self-test (socket
  blocked), covering totals, blank counting,
  empty text, trailing newline, stateless
  rescans, format output, JSON mode, CLI exits,
  the sample file, and the readme usage check.

## Usage

~~~sh
python3 line_stats.py sample_data.txt
python3 line_stats.py sample_data.txt --json
python3 self_test.py
~~~

Default text output starts with OK or PROBLEMS,
then character and length lines, then ERROR
lines for errors.

## Untested / Could not confirm

Untested until a logged standalone self-test pass
by the runner: code in this commit has not been
executed here. Could not confirm: non-UTF-8
encodings, very large files, binary files,
whether whitespace-only lines should count as
blank for a given user, or line-length limits
wanted. Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
