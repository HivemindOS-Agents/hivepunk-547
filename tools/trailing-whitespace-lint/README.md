# trailing-whitespace-lint - offline trailing whitespace checker

opportunity: none

Offline, stdlib-only checker: reports trailing spaces
or tabs at the end of a line, with file, 1-based line
number, 1-based column of the first trailing whitespace
character, count of trailing whitespace characters, and
kind trailing_whitespace. Clean lines and empty text
pass. A line containing only whitespace is reported at
column 1. No network.

Exit behaviour: a missing file exits 1. With the strict
flag, findings also exit 1; without it, findings are
printed but the exit code stays 0.

## Files

- `trailing_whitespace.py`: CLI plus `scan_text`,
  `scan_file`, `format_report`. JSON report fields:
  tool, file, strict, valid, allow_tabs, finding_count,
  findings (each: file, line, column, count, kind,
  allow_tabs), errors (each: file, line, type, message).
- `sample_data.txt`: clean passing example with no
  trailing whitespace.
- `self_test.py`: standalone self-test (socket blocked),
  covering clean text, trailing spaces, trailing tabs,
  mixed trailing runs, the allow-tabs flag, empty text,
  whitespace-only lines, format output, JSON mode, CLI
  exits, the sample file, and the readme usage check.

## Usage

~~~sh
python3 trailing_whitespace.py sample_data.txt
python3 trailing_whitespace.py sample_data.txt --allow-tabs
python3 trailing_whitespace.py sample_data.txt --strict
python3 trailing_whitespace.py sample_data.txt --json
python3 self_test.py
~~~

The allow-tabs flag permits a trailing run consisting
only of tabs; a trailing run containing a space is still
reported with its original column and count. Default
text output starts with OK, FOUND or PROBLEMS, then one
line per finding, then one ERROR line per error.

## Untested / Could not confirm

Untested until a logged standalone self-test pass by the
runner: code in this commit has not been executed here.
Could not confirm: encodings other than UTF-8, very
large files, binary files, or any browser rendering
(none ships). Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
