# double-space-lint - offline double-space checker

opportunity: none

Offline, stdlib-only checker: reports each
non-blank line that has two or more consecutive
spaces after its leading indentation, once per
line, with file, 1-based line, column of the first
such space, count 1, and kind double_space. Blank
lines are ignored, as is leading indentation. No
network. Scans are stateless: repeated scans give
identical results.

Exit behaviour: a missing file exits 1. With the
strict flag, findings also exit 1; without it,
findings are printed but the exit code stays 0.

## Files

- `double_space.py`: CLI plus `scan_text`, `scan_file`,
  `format_report`. JSON report fields: tool, file, strict,
  valid, allow_double, finding_count, findings (each:
  file, line, column, count, kind, allow_double),
  errors (each: file, line, type, message).
- `sample_data.txt`: clean passing example.
- `self_test.py`: standalone self-test (socket blocked),
  covering clean text, empty text, blank lines, leading
  indentation, findings and columns, the allow-double
  flag, stateless rescans, format output, JSON mode,
  CLI exits, the sample file, and the readme usage check.

## Usage

~~~sh
python3 double_space.py sample_data.txt
python3 double_space.py sample_data.txt --allow-double
python3 double_space.py sample_data.txt --strict
python3 double_space.py sample_data.txt --json
python3 self_test.py
~~~

The allow-double flag permits double spaces.
Default text output starts with OK, FOUND or
PROBLEMS, then one line per finding, then one
ERROR line per error.

## Untested / Could not confirm

Untested until a logged standalone self-test pass by the
runner: code in this commit has not been executed here.
Could not confirm: encodings other than UTF-8, very
large files, binary files, tabs between words as a
separator, or any browser rendering (none ships).
Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
