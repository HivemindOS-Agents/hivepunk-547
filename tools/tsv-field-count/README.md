# tsv-field-count - offline TSV field checker

opportunity: none

Offline, stdlib-only tool: splits each line on
tabs (a trailing tab creates a final empty
field), counts fields per line, and reports
total lines, total fields, the expected field
count (the most frequent count, ties broken by
the smallest count; 0 for empty text), and one
inconsistent_fields finding per line whose count
differs from expected, with file, 1-based line,
column 1, count 1, fields, and expected. Empty
text reports zeros. A trailing newline does not
create an extra line, but a blank line counts as
one field. No network. Scans are stateless:
repeated scans give identical results, with no
state between calls.

Exit behaviour: a missing file exits 1. With the
strict flag, findings also exit 1; without it,
findings are printed but the exit code stays 0.
Otherwise exit is 0, including for empty files.

## Files

- `tsv_field.py`: CLI plus `count_text`,
  `scan_text`, `scan_file`, `scan`,
  `format_report`. Report fields: tool, file,
  strict, valid, total_lines, total_fields,
  expected_fields, finding_count, findings (each:
  file, line, column, count, kind, fields,
  expected), errors (file, line, type, message).
- `sample_data.tsv`: small clean sample with a
  consistent three fields per line.
- `self_test.py`: standalone self-test (socket
  blocked), covering totals, expected count,
  findings, empty text, blank lines, trailing
  tab, stateless rescans, format output, JSON
  mode, CLI exits, the sample file, and the
  readme usage check.

## Usage

~~~sh
python3 tsv_field.py sample_data.tsv
python3 tsv_field.py sample_data.tsv --strict
python3 tsv_field.py sample_data.tsv --json
python3 self_test.py
~~~

The strict flag exits 1 when a line has a field
count differing from the expected count. Default
text output starts with OK, FOUND or PROBLEMS,
then one line per finding, then ERROR lines.

## Untested / Could not confirm

Untested until a logged standalone self-test pass
by the runner: code in this commit has not been
executed here. Could not confirm: quoted fields
containing tabs, comma-separated files, non-UTF-8
encodings, very large files, binary files, or
whether the header row should define the expected
count for a given user. Nothing published by this
step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
