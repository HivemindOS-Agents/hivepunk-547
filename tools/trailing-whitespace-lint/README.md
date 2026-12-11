# trailing-whitespace-lint - offline trailing whitespace checker

opportunity: none

Offline, stdlib-only checker: reports each line ending
with spaces or tabs before the line break, with file,
line, 1-based column of the first trailing whitespace,
count of trailing whitespace characters, and kind
trailing_whitespace. A whitespace-only line counts from
column 1; empty lines pass. Tabs in the middle of a line
pass. No network.

Exit behaviour: a missing file exits 1. With the strict
flag, findings also exit 1; without it, findings are
printed but the exit code stays 0.

## Files

- `trailing_whitespace.py`: CLI plus `scan_text`, `scan_file`,
  `format_report`. JSON report fields: tool, file, strict,
  valid, finding_count, findings (each: file, line, column,
  count, kind, text), errors (each: file, line, type, message).
- `sample_data.txt`: clean passing example with no trailing
  whitespace.
- `self_test.py`: standalone self-test (socket blocked),
  covering clean text, trailing spaces, trailing tabs,
  mixed trailing whitespace, whitespace-only lines, empty
  lines, format output, JSON mode, CLI exits, the sample
  file, and the readme usage check.

## Usage

~~~sh
python3 trailing_whitespace.py sample_data.txt
python3 trailing_whitespace.py sample_data.txt --strict
python3 trailing_whitespace.py sample_data.txt --json
python3 self_test.py
~~~

Default text output starts with OK, FOUND or PROBLEMS,
then one line per finding, then one ERROR line per error.

## Untested / Could not confirm

Untested until a logged standalone self-test pass by the
runner: code in this commit has not been executed here.
Could not confirm: encodings other than UTF-8, CRLF line
endings (the carriage return is not counted as trailing
whitespace by text-mode reads on some platforms), very
large files, binary files, or any browser rendering
(none ships). Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
