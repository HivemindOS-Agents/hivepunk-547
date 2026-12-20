# blank-run-lint - offline consecutive blank lines checker

opportunity: opp-547-1323

Offline, stdlib-only checker: reports each run of
at least two consecutive blank lines (empty or
whitespace-only) once per run, at the second blank
line of the run, column 1, count 1, kind
blank_run. Single isolated blank lines, non-blank
text, and empty text pass. No network. Scans are
stateless: repeated scans give identical results,
with no state carried between calls.

Exit behaviour: a missing file exits 1. With the
strict flag, findings also exit 1; without it,
findings are printed but the exit code stays 0.

## Files

- `blank_run.py`: CLI plus `scan_text`, `scan_file`,
  `scan`, `format_report`. JSON report fields: tool, file, strict,
  valid, allow_blank_run, finding_count, findings (each:
  file, line, column, count, kind, allow_blank_run),
  errors (each: file, line, type, message).
- `sample_data.txt`: clean passing example with
  single isolated blank lines only.
- `self_test.py`: standalone self-test (socket blocked),
  covering clean text, empty text, blank lines, single
  blank lines, whitespace-only lines, findings and
  lines, the allow flag, stateless rescans, format
  output, JSON mode, CLI exits, the sample file, and
  the readme usage check.

## Usage

~~~sh
python3 blank_run.py sample_data.txt
python3 blank_run.py sample_data.txt --allow-blank-run
python3 blank_run.py sample_data.txt --strict
python3 blank_run.py sample_data.txt --json
python3 self_test.py
~~~

The allow-blank-run flag permits runs of at
least two consecutive blank lines. Default text
output starts with OK, FOUND or PROBLEMS, then
one line per finding, then one ERROR line per error.

## Untested / Could not confirm

Untested until a logged standalone self-test pass by the
runner: code in this commit has not been executed here.
Could not confirm: whether a run threshold other
than two blank lines is wanted, whether trailing
whitespace on otherwise blank lines should pass,
blank runs inside code fences, encodings other
than UTF-8, very large files, binary files, or
any browser rendering (none ships).
Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
