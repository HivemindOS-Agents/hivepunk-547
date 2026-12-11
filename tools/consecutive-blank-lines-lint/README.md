# consecutive-blank-lines-lint - offline blank lines checker

opportunity: none

Offline, stdlib-only checker: reports each run of blank
lines longer than the allowed maximum (default 1, so runs
of 2 or more blank lines), with file, line of the first
blank line in the run, column 1, count of blank lines in
the run, kind consecutive_blank_lines, end_line, and
max_blank. A blank line is empty or whitespace-only. A
single blank line passes under the default maximum. No
network.

Exit behaviour: a missing file exits 1. With the strict
flag, findings also exit 1; without it, findings are
printed but the exit code stays 0.

## Files

- `blank_lines.py`: CLI plus `scan_text`, `scan_file`,
  `format_report`. JSON report fields: tool, file, strict,
  valid, max_blank, finding_count, findings (each: file,
  line, column, count, kind, end_line, max_blank),
  errors (each: file, line, type, message).
- `sample_data.txt`: clean passing example with one
  single blank line.
- `self_test.py`: standalone self-test (socket blocked),
  covering clean text, a single blank line, runs of two
  and three blank lines, a custom maximum, whitespace-only
  blank lines, leading and trailing runs, empty text,
  format output, JSON mode, CLI exits, the sample file,
  and the readme usage check.

## Usage

~~~sh
python3 blank_lines.py sample_data.txt
python3 blank_lines.py sample_data.txt --max-blank 2
python3 blank_lines.py sample_data.txt --strict
python3 blank_lines.py sample_data.txt --json
python3 self_test.py
~~~

The max-blank flag sets the largest allowed run of
consecutive blank lines; it must be at least 0. Default
text output starts with OK, FOUND or PROBLEMS, then one
line per finding, then one ERROR line per error.

## Untested / Could not confirm

Untested until a logged standalone self-test pass by the
runner: code in this commit has not been executed here.
Could not confirm: encodings other than UTF-8, CRLF line
endings, very large files, binary files, or any browser
rendering (none ships). Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
