# duplicate-line-lint - offline duplicate line checker

Offline, stdlib-only checker: reports each repeated
non-blank line after its first occurrence, once per
repeat, with file, 1-based line of the repeat,
column 1, count (occurrence number), first_line, and
kind duplicate_line. Blank lines are ignored.
Lines are compared exactly unless the ignore-case
flag is set; leading and trailing spaces matter.
Clean and empty text pass. No network. Scans are
stateless: repeated scans give identical results.

Exit behaviour: a missing file exits 1. With the strict
flag, findings also exit 1; without it, findings are
printed but the exit code stays 0.

## Files

- `duplicate_line.py`: CLI plus `scan_text`, `scan_file`,
  `format_report`. JSON report fields: tool, file, strict,
  valid, ignore_case, finding_count, findings (each:
  file, line, column, count, kind, first_line,
  ignore_case), errors (each: file, line, type, message).
- `sample_data.txt`: clean passing example with no
  repeated lines.
- `self_test.py`: standalone self-test (socket blocked),
  covering clean text, a single repeat, a triple repeat,
  case sensitivity, the ignore-case flag, blank lines,
  whitespace differences, empty text, stateless rescans,
  format output, JSON mode, CLI exits, the sample file,
  and the readme usage check.

## Usage

~~~sh
python3 duplicate_line.py sample_data.txt
python3 duplicate_line.py sample_data.txt --ignore-case
python3 duplicate_line.py sample_data.txt --strict
python3 duplicate_line.py sample_data.txt --json
python3 self_test.py
~~~

The ignore-case flag compares lines without regard to
letter case. Default text output starts with OK, FOUND
or PROBLEMS, then one line per finding, then one ERROR
line per error.

## Untested / Could not confirm

Untested until a logged standalone self-test pass by the
runner: code in this commit has not been executed here.
Could not confirm: encodings other than UTF-8, very
large files, binary files, or any browser rendering
(none ships). Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
