# blank-run-lint - offline excess blank lines checker

opportunity: none

Offline, stdlib-only checker: reports each run of
blank lines longer than the allowed maximum (default
2) once, with file, 1-based line of the first blank
line in the run, column 1, count of blank lines in
the run, and kind excess_blank_lines. A blank line
is empty or whitespace-only. Runs at or under the
limit pass, including at the start of a file. Empty
text passes. No network. Scans are stateless:
repeated scans of the same text give identical
results.

Exit behaviour: a missing file exits 1. With the strict
flag, findings also exit 1; without it, findings are
printed but the exit code stays 0. A negative maximum
is rejected by the CLI.

## Files

- `blank_run.py`: CLI plus `scan_text`, `scan_file`,
  `format_report`. JSON report fields: tool, file, strict,
  valid, allow_all, max_blank, finding_count, findings
  (each: file, line, column, count, kind, max_blank,
  allow_all), errors (each: file, line, type, message).
- `sample_data.txt`: clean passing example.
- `self_test.py`: standalone self-test (socket blocked),
  covering clean text, runs at the limit, runs over the
  limit, a custom limit, the allow-all flag, a file
  starting with blank lines, empty text, format output,
  JSON mode, CLI exits, the sample file, and the readme
  usage check.

## Usage

~~~sh
python3 blank_run.py sample_data.txt
python3 blank_run.py sample_data.txt --max-blank 1
python3 blank_run.py sample_data.txt --allow-all
python3 blank_run.py sample_data.txt --strict
python3 blank_run.py sample_data.txt --json
python3 self_test.py
~~~

The max-blank flag sets the longest allowed run of
consecutive blank lines. The allow-all flag permits
any length run. Default text output starts with OK,
FOUND or PROBLEMS, then one line per finding, then
one ERROR line per error.

## Untested / Could not confirm

Untested until a logged standalone self-test pass by the
runner: code in this commit has not been executed here.
Could not confirm: encodings other than UTF-8, very
large files, binary files, or any browser rendering
(none ships). Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
