# sentence-space-lint - offline sentence spacing linter

opportunity: none

Offline, stdlib-only tool: finds a sentence
terminator (. ! ?) immediately followed by a
capital letter. Well-formed spacing is exactly
one space. None, a tab, or two or more spaces
yield one sentence_space finding per occurrence,
with file, 1-based line, 1-based column of the
terminator, count 1, kind, found spacing, and
message. Terminators at end of line or followed
by lowercase text are ignored. Empty text reports
zero lines and zero findings. No network. Scans
are stateless.

Exit behaviour: a missing file exits 1. With the
strict flag, findings also exit 1; without it,
findings are printed but exit stays 0.

## Files

- `sentence_space.py`: CLI plus `count_text`,
  `scan_text`, `scan_file`, `scan`,
  `format_report`. Report fields: tool, file,
  strict, valid, total_lines, finding_count,
  findings (each: file, line, column, count,
  kind, found, message), errors.
- `sample_data.txt`: small clean sample.
- `self_test.py`: standalone self-test (socket
  blocked), covering clean, double-space,
  no-space and tab spacing, multiple findings,
  empty text, lowercase and end-of-line cases,
  stateless rescans, format, JSON mode, CLI
  exits, sample file, and README agreement.

## Usage

~~~sh
python3 sentence_space.py sample_data.txt
python3 sentence_space.py sample_data.txt --strict
python3 sentence_space.py sample_data.txt --json
python3 self_test.py
~~~

Default text output starts with OK, FOUND or
PROBLEMS, then one line per finding, then
ERROR lines.

## Untested / Could not confirm

Untested until a logged standalone self-test
pass by the runner: code in this commit has not
been executed here. Could not confirm: abbreviations
such as e.g. before a capital, decimal points,
quotations after a terminator, multiple sentences
per line conventions for a given user, or non-ASCII
capitals. Nothing published here.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
