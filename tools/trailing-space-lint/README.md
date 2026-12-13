# trailing-space-lint - offline trailing whitespace linter

opportunity: none

Offline, stdlib-only tool: finds lines ending
with spaces or tabs. One trailing_space finding
per affected line, with file, 1-based line,
1-based column of the first trailing whitespace
character, count of trailing whitespace
characters, kind, found run, and message. Clean
lines report no finding; a whitespace-only line
reports column 1. Empty text reports zero lines
and zero findings. No network. Scans are
stateless.

Exit behaviour: a missing file exits 1. With the
strict flag, findings also exit 1; without it,
findings are printed but exit stays 0.

## Files

- `trailing_space.py`: CLI plus `count_text`,
  `scan_text`, `scan_file`, `scan`,
  `format_report`. Report fields: tool, file,
  strict, valid, total_lines, finding_count,
  findings (each: file, line, column, count,
  kind, found, message), errors.
- `sample_data.txt`: small clean sample.
- `self_test.py`: standalone self-test (socket
  blocked), covering clean and flagged lines,
  trailing spaces, trailing tabs, mixed runs,
  whitespace-only lines, empty text, stateless
  rescans, format, JSON mode, CLI exits, sample
  file, and README agreement.

## Usage

~~~sh
python3 trailing_space.py sample_data.txt
python3 trailing_space.py sample_data.txt --strict
python3 trailing_space.py sample_data.txt --json
python3 self_test.py
~~~

Default text output starts with OK, FOUND or
PROBLEMS, then one line per finding, then
ERROR lines.

## Untested / Could not confirm

Untested until a logged standalone self-test
pass by the runner: code in this commit has not
been executed here. Could not confirm: trailing
form feed or other Unicode whitespace, CRLF
files on every platform, or whether trailing
tabs should be treated differently from trailing
spaces for a given user. Nothing published here.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
