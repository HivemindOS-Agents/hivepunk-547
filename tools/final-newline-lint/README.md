# final-newline-lint - offline missing final newline checker

Offline, stdlib-only checker: reports a non-empty
text that does not end with a newline once, with
file, 1-based line of the last line, column just past
its last character, count 1, and kind
missing_final_newline. Empty text passes. Text ending
with a newline passes, including CRLF. No network.
Scans are stateless: repeated scans give identical
results.

Exit behaviour: a missing file exits 1. With the strict
flag, findings also exit 1; without it, findings are
printed but the exit code stays 0.

## Files

- `final_newline.py`: CLI plus `scan_text`, `scan_file`,
  `format_report`. JSON report fields: tool, file, strict,
  valid, allow_missing, finding_count, findings (each:
  file, line, column, count, kind, allow_missing),
  errors (each: file, line, type, message).
- `sample_data.txt`: clean passing example ending with
  a newline.
- `self_test.py`: standalone self-test (socket blocked),
  covering clean text, empty text, CRLF, missing final
  newline, the allow-missing flag, stateless rescans,
  format output, JSON mode, CLI exits, the sample file,
  and the readme usage check.

## Usage

~~~sh
python3 final_newline.py sample_data.txt
python3 final_newline.py sample_data.txt --allow-missing
python3 final_newline.py sample_data.txt --strict
python3 final_newline.py sample_data.txt --json
python3 self_test.py
~~~

The allow-missing flag permits text with no final
newline. Default text output starts with OK, FOUND
or PROBLEMS, then one line per finding, then one ERROR
line per error.

## Untested / Could not confirm

Untested until a logged standalone self-test pass by the
runner: code in this commit has not been executed here.
Could not confirm: encodings other than UTF-8, very
large files, binary files, or any browser rendering
(none ships). Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
