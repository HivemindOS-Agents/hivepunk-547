# list-marker-space-lint - offline list-marker-space checker

opportunity: none

Offline, stdlib-only checker: reports each line
starting with a dash, asterisk, or plus at
column 1 not followed by a space, tab, or end
of line, once per line, with file, 1-based line,
column 2, count 1, and kind list_marker_no_space.
Indented lines, blank lines, bare markers, and
properly spaced markers pass. No network. Scans
are stateless: repeated scans give identical
results, with no state carried between calls.

Exit behaviour: a missing file exits 1. With the
strict flag, findings also exit 1; without it,
findings are printed but the exit code stays 0.

## Files

- `list_marker.py`: CLI plus `scan_text`, `scan_file`,
  `format_report`. JSON report fields: tool, file, strict,
  valid, allow_no_space, finding_count, findings (each:
  file, line, column, count, kind, allow_no_space),
  errors (each: file, line, type, message).
- `sample_data.txt`: clean passing example with
  properly spaced list markers.
- `self_test.py`: standalone self-test (socket blocked),
  covering clean text, empty text, blank lines, indented
  lines, bare markers, findings and columns, the
  allow flag, stateless rescans, format output, JSON mode,
  CLI exits, the sample file, and the readme usage check.

## Usage

~~~sh
python3 list_marker.py sample_data.txt
python3 list_marker.py sample_data.txt --allow-no-space
python3 list_marker.py sample_data.txt --strict
python3 list_marker.py sample_data.txt --json
python3 self_test.py
~~~

The allow-no-space flag permits markers with no
following space. Default text output starts
with OK, FOUND or PROBLEMS, then one line per
finding, then one ERROR line per error.

## Untested / Could not confirm

Untested until a logged standalone self-test pass by the
runner: code in this commit has not been executed here.
Could not confirm: task-list syntax, numbered lists,
markers inside code fences, encodings other than
UTF-8, very large files, binary files, or any browser
rendering (none ships). Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
