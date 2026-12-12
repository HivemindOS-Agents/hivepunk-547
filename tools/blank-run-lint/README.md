# blank-run-lint - offline blank-run checker

Offline, stdlib-only checker: reports each run
of consecutive blank lines longer than the
allowed maximum, once per run, with file,
1-based line of the first blank line in the
run, column 1, count equal to the total number
of blank lines in the run, and kind blank_run.
Lines containing only whitespace count as
blank. No network. Scans are stateless:
repeated scans give identical results, with no
state carried between calls.

Exit behaviour: a missing file exits 1. With the
strict flag, findings also exit 1; without it,
findings are printed but the exit code stays 0.

## Files

- `blank_run.py`: CLI plus `scan_text`, `scan_file`,
  `format_report`. JSON report fields: tool, file, strict,
  valid, max_blank, allow_all, finding_count, findings
  (each: file, line, column, count, kind, max_blank,
  allow_all), errors (each: file, line, type, message).
- `sample_data.txt`: clean passing example with only
  single blank lines between content lines.
- `self_test.py`: standalone self-test (socket blocked),
  covering clean text, empty text, single blanks,
  runs at the start, middle and end, whitespace-only
  blank lines, the max-blank boundary, the allow-all
  flag, stateless rescans, format output, JSON mode,
  CLI exits, the sample file, and the readme usage check.

## Usage

~~~sh
python3 blank_run.py sample_data.txt
python3 blank_run.py sample_data.txt --max-blank 2
python3 blank_run.py sample_data.txt --allow-all
python3 blank_run.py sample_data.txt --strict
python3 blank_run.py sample_data.txt --json
python3 self_test.py
~~~

The max-blank flag sets the maximum number of
consecutive blank lines allowed in a run (default 1).
The allow-all flag permits blank runs of any length.
Default text output starts with OK, FOUND or
PROBLEMS, then one line per finding, then one
ERROR line per error.

## Untested / Could not confirm

Untested until a logged standalone self-test pass by the
runner: code in this commit has not been executed here.
Could not confirm: encodings other than UTF-8, very
large files, binary files, or any browser rendering
(none ships). Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
