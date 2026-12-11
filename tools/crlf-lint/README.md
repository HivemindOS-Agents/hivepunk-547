# crlf-lint - offline CRLF/CR line ending checker

opportunity: none

Offline, stdlib-only checker: reports CRLF (carriage
return plus line feed) and lone CR line endings with
file, 1-based line number, 1-based column of the
carriage return, count (2 for CRLF, 1 for CR) and kind.
Kinds are crlf_line_ending and cr_line_ending. LF-only
text and empty text pass. Files are read without
universal-newline translation. No network.

Exit behaviour: a missing file exits 1. With the strict
flag, findings also exit 1; without it, findings are
printed but the exit code stays 0.

## Files

- `crlf.py`: CLI plus `scan_text`, `scan_file`,
  `format_report`. JSON report fields: tool, file, strict,
  valid, allow_crlf, allow_cr, finding_count, findings
  (each: file, line, column, count, kind, allow_crlf,
  allow_cr), errors (each: file, line, type, message).
- `sample_data.txt`: clean passing example using LF only.
- `self_test.py`: standalone self-test (socket blocked),
  covering clean LF, CRLF, CR, mixed endings, allowances,
  empty text, format output, JSON mode, CLI exits, the
  sample file, and the readme usage check.

## Usage

~~~sh
python3 crlf.py sample_data.txt
python3 crlf.py sample_data.txt --allow-crlf
python3 crlf.py sample_data.txt --allow-cr
python3 crlf.py sample_data.txt --strict
python3 crlf.py sample_data.txt --json
python3 self_test.py
~~~

The allow-crlf flag permits CRLF endings but still
reports lone CR endings; the allow-cr flag permits lone
CR endings but still reports CRLF endings. Default text
output starts with OK, FOUND or PROBLEMS, then one line
per finding, then one ERROR line per error.

## Untested / Could not confirm

Untested until a logged standalone self-test pass by the
runner: code in this commit has not been executed here.
Could not confirm: encodings other than UTF-8, very
large files, binary files, or any browser rendering
(none ships). Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
