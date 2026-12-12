# double-space-lint - offline double-space checker

Offline, stdlib-only checker: reports each line
containing two or more consecutive ASCII space
characters, once per line, with file, 1-based
line, column of the second space of the first
occurrence, count 1, and kind double_space.
Single spaces, tabs, blank lines, and empty
text pass. No network. Scans are stateless:
repeated scans give identical results, with
no state carried between calls.

Exit behaviour: a missing file exits 1. With the
strict flag, findings also exit 1; without it,
findings are printed but the exit code stays 0.

## Files

- `double_space.py`: CLI plus `scan_text`, `scan_file`,
  `format_report`. JSON report fields: tool, file, strict,
  valid, allow_double_spaces, finding_count, findings
  (each: file, line, column, count, kind,
  allow_double_spaces), errors (each: file, line,
  type, message).
- `sample_data.txt`: clean passing example with
  only single spaces.
- `self_test.py`: standalone self-test (socket blocked),
  covering clean text, empty text, blank lines,
  findings and columns, the allow flag, stateless
  rescans, format output, JSON mode, CLI exits,
  the sample file, and the readme usage check.

## Usage

~~~sh
python3 double_space.py sample_data.txt
python3 double_space.py sample_data.txt --allow-double-spaces
python3 double_space.py sample_data.txt --strict
python3 double_space.py sample_data.txt --json
python3 self_test.py
~~~

The allow-double-spaces flag permits lines with
double spaces. Default text output starts with
OK, FOUND or PROBLEMS, then one line per finding,
then one ERROR line per error.

## Untested / Could not confirm

Untested until a logged standalone self-test pass by the
runner: code in this commit has not been executed here.
Could not confirm: non-breaking spaces, wide
Unicode spaces, encodings other than UTF-8, very
large files, binary files, or any browser
rendering (none ships). Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
