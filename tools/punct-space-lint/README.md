# punct-space-lint - offline space-before-punctuation checker

opportunity: none

Offline, stdlib-only checker: reports each
non-blank line that has whitespace immediately
before punctuation (one of , . ! ? ; :) once per
line, with file, 1-based line, column of the first
such whitespace, count 1, and kind
space_before_punct. Blank lines are ignored.
No network. Scans are stateless: repeated scans
give identical results.

Exit behaviour: a missing file exits 1. With the
strict flag, findings also exit 1; without it,
findings are printed but the exit code stays 0.

## Files

- `punct_space.py`: CLI plus `scan_text`, `scan_file`,
  `format_report`. JSON report fields: tool, file, strict,
  valid, allow_space, finding_count, findings (each:
  file, line, column, count, kind, allow_space),
  errors (each: file, line, type, message).
- `sample_data.txt`: clean passing example.
- `self_test.py`: standalone self-test (socket blocked),
  covering clean text, empty text, blank lines,
  findings and columns, the allow-space flag,
  stateless rescans, format output, JSON mode,
  CLI exits, the sample file, and the readme usage check.

## Usage

~~~sh
python3 punct_space.py sample_data.txt
python3 punct_space.py sample_data.txt --allow-space
python3 punct_space.py sample_data.txt --strict
python3 punct_space.py sample_data.txt --json
python3 self_test.py
~~~

The allow-space flag permits whitespace before
punctuation. Default text output starts with OK,
FOUND or PROBLEMS, then one line per finding, then
one ERROR line per error.

## Untested / Could not confirm

Untested until a logged standalone self-test pass by the
runner: code in this commit has not been executed here.
Could not confirm: encodings other than UTF-8, very
large files, binary files, or any browser rendering
(none ships). Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
