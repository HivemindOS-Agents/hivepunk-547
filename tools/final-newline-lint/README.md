# final-newline-lint - offline final newline checker

opportunity: none

Offline, stdlib-only checker: reports files with no
final newline and files with extra trailing blank lines
beyond the single final newline, with file, line,
column, count and kind. Kinds are no_final_newline
(line and column point just after the last character,
count 1) and extra_trailing_blank_lines (line is the
first extra blank line, column 1, count is the number
of extra trailing blank lines). A file ending in
exactly one newline passes. Empty text passes. No
network.

Exit behaviour: a missing file exits 1. With the strict
flag, findings also exit 1; without it, findings are
printed but the exit code stays 0.

## Files

- `final_newline.py`: CLI plus `scan_text`, `scan_file`,
  `format_report`. JSON report fields: tool, file, strict,
  valid, allow_extra, finding_count, findings (each:
  file, line, column, count, kind, allow_extra), errors
  (each: file, line, type, message).
- `sample_data.txt`: clean passing example ending in
  exactly one newline.
- `self_test.py`: standalone self-test (socket blocked),
  covering clean text, missing final newline, extra
  trailing blank lines, the allow-extra flag, empty text,
  format output, JSON mode, CLI exits, the sample file,
  and the readme usage check.

## Usage

~~~sh
python3 final_newline.py sample_data.txt
python3 final_newline.py sample_data.txt --allow-extra
python3 final_newline.py sample_data.txt --strict
python3 final_newline.py sample_data.txt --json
python3 self_test.py
~~~

The allow-extra flag permits extra trailing blank lines
but still reports a missing final newline. Default text
output starts with OK, FOUND or PROBLEMS, then one line
per finding, then one ERROR line per error.

## Untested / Could not confirm

Untested until a logged standalone self-test pass by the
runner: code in this commit has not been executed here.
Could not confirm: encodings other than UTF-8, CRLF line
endings as distinct from LF, very large files, binary
files, or any browser rendering (none ships). Nothing
published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
