# trailing-whitespace-lint - offline trailing whitespace checker

opportunity: none

Offline, stdlib-only checker: reports each line that ends
with spaces or tabs in a text file, with file, line,
1-based column of the first trailing character, and the
number of trailing characters. A line that is entirely
whitespace counts too. No network.

Exit behaviour: a missing file exits 1. With the strict
flag, findings also exit 1; without it, findings are
printed but the exit code stays 0.

## Files

- `trailing_whitespace.py`: CLI plus `scan_text`,
  `scan_file`, `format_report`. JSON report fields: tool,
  file, strict, valid, finding_count, findings (each:
  file, line, column, count, text), errors (each: file,
  line, type, message).
- `sample_data.txt`: clean passing example with no
  trailing whitespace.
- `self_test.py`: standalone self-test (socket blocked),
  covering clean text, trailing spaces and tabs, columns,
  whitespace-only lines, format output, JSON mode, CLI
  exits, the sample file, and the readme usage check.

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
Could not confirm: lines with other trailing characters
such as carriage returns or non-breaking spaces (only
space and tab count), encodings other than UTF-8, very
large files, binary files, or any browser rendering
(none ships). Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
