# line-length-lint - offline line length checker

opportunity: none

Offline, stdlib-only checker: reports each line longer
than the maximum length (default 80 characters), with
file, line, 1-based column of the first character beyond
the maximum, count of excess characters, the full line
length, and kind too_long_line. A line exactly at the
maximum passes. A tab counts as one character. No network.

Exit behaviour: a missing file exits 1. With the strict
flag, findings also exit 1; without it, findings are
printed but the exit code stays 0.

## Files

- `line_length.py`: CLI plus `scan_text`, `scan_file`,
  `format_report`. JSON report fields: tool, file, strict,
  valid, max_length, finding_count, findings (each: file,
  line, column, count, kind, length, max_length, text),
  errors (each: file, line, type, message).
- `sample_data.txt`: clean passing example with short lines.
- `self_test.py`: standalone self-test (socket blocked),
  covering clean text, a line exactly at the limit, lines
  over the limit, a custom maximum, empty text, format
  output, JSON mode, CLI exits, the sample file, and the
  readme usage check.

## Usage

~~~sh
python3 line_length.py sample_data.txt
python3 line_length.py sample_data.txt --max 100
python3 line_length.py sample_data.txt --strict
python3 line_length.py sample_data.txt --json
python3 self_test.py
~~~

The maximum flag sets the largest allowed line length;
it must be at least 1. Default text output starts with
OK, FOUND or PROBLEMS, then one line per finding, then
one ERROR line per error.

## Untested / Could not confirm

Untested until a logged standalone self-test pass by the
runner: code in this commit has not been executed here.
Could not confirm: visual width of tabs or wide Unicode
characters (each character counts as one), encodings
other than UTF-8, very large files, binary files, or any
browser rendering (none ships). Nothing published by this
step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
