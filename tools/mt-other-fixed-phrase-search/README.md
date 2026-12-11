# mt-other-todo-scan - offline TODO/FIXME/XXX marker scanner

Offline, stdlib-only scanner: finds whole-word TODO, FIXME
and XXX markers in a text file and reports file, line,
1-based column, marker and full line text. No network.
Lowercase todo/fixme and substrings inside longer words
are not markers.

Exit behaviour: a missing file exits 1. With the strict
flag, found markers also exit 1; without it, markers are
printed but the exit code stays 0.

## Files

- `todo_scan.py`: CLI plus `scan_text`, `scan_file`,
  `format_report`. JSON report fields: tool, file, strict,
  valid, marker_count, markers (each: file, line, column,
  marker, text), errors (each: file, line, type, message).
- `sample_data.txt`: example with a TODO on line 2 and a
  FIXME on line 4.
- `self_test.py`: standalone self-test (socket blocked),
  covering no markers, marker columns, whole-word matching,
  format output, JSON mode, CLI exits, the sample file,
  and the readme usage check.

## Usage

~~~sh
python3 todo_scan.py sample_data.txt
python3 todo_scan.py sample_data.txt --strict
python3 todo_scan.py sample_data.txt --json
python3 self_test.py
~~~

Default text output starts with OK, FOUND or PROBLEMS,
then one line per marker, then one ERROR line per error.

## Untested / Could not confirm

Untested until a logged standalone self-test pass by the
runner: code in this commit has not been executed here.
Could not confirm: custom marker sets (none offered),
case-insensitive matching (markers are uppercase only),
encodings other than UTF-8, very large files, binary
files, or any browser rendering (none ships). Nothing
published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
