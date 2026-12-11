# final-newline-lint - offline final newline checker

opportunity: none

Offline, stdlib-only checker: reports a non-empty text
file that does not end with a newline character, with
file, line, 1-based column just past the last character,
count 1, and kind missing_final_newline. Empty files and
files ending with LF or CRLF pass. No network.

Exit behaviour: a missing file exits 1. With the strict
flag, a finding also exits 1; without it, a finding is
printed but the exit code stays 0.

## Files

- `final_newline.py`: CLI plus `scan_text`, `scan_file`,
  `format_report`. JSON report fields: tool, file, strict,
  valid, finding_count, findings (each: file, line, column,
  count, kind, text), errors (each: file, line, type, message).
- `sample_data.txt`: clean passing example ending with
  a newline.
- `self_test.py`: standalone self-test (socket blocked),
  covering clean text, missing final newline, CRLF ending,
  empty text, format output, JSON mode, CLI exits, the
  sample file, and the readme usage check.

## Usage

~~~sh
python3 final_newline.py sample_data.txt
python3 final_newline.py sample_data.txt --strict
python3 final_newline.py sample_data.txt --json
python3 self_test.py
~~~

Default text output starts with OK, FOUND or PROBLEMS,
then one line per finding, then one ERROR line per error.

## Untested / Could not confirm

Untested until a logged standalone self-test pass by the
runner: code in this commit has not been executed here.
Could not confirm: whether extra blank lines at end of
file should count (this tool only checks for at least one
final newline), encodings other than UTF-8, very large
files, binary files, or any browser rendering (none ships).
Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
