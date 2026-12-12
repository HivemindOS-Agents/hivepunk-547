# blockquote-space-lint - offline blockquote-space checker

opportunity: none

Offline, stdlib-only checker: reports each line
starting at column 1 with a greater-than marker,
when the character after the marker is not a
space, tab, or end of line, once per line, with
file, 1-based line, column 2, count 1, and kind
blockquote_no_space. Indented lines, blank lines,
bare markers, and properly spaced lines pass. No
network. Scans are stateless: repeated scans give
identical results, with no state carried between
calls.

Exit behaviour: a missing file exits 1. With the
strict flag, findings also exit 1; without it,
findings are printed but the exit code stays 0.

## Files

- `blockquote_space.py`: CLI plus `scan_text`, `scan_file`,
  `format_report`. JSON report fields: tool, file, strict,
  valid, allow_no_space, finding_count, findings (each:
  file, line, column, count, kind, allow_no_space),
  errors (each: file, line, type, message).
- `sample_data.txt`: clean passing example with
  properly spaced blockquote lines.
- `self_test.py`: standalone self-test (socket blocked),
  covering clean text, empty text, blank lines, indented
  lines, bare markers, tab after marker, findings and
  columns, the allow flag, stateless rescans, format
  output, JSON mode, CLI exits, the sample file, and
  the readme usage check.

## Usage

~~~sh
python3 blockquote_space.py sample_data.txt
python3 blockquote_space.py sample_data.txt --allow-no-space
python3 blockquote_space.py sample_data.txt --strict
python3 blockquote_space.py sample_data.txt --json
python3 self_test.py
~~~

The allow-no-space flag permits blockquote markers
with no space after the marker. Default text output
starts with OK, FOUND or PROBLEMS, then one line
per finding, then one ERROR line per error.

## Untested / Could not confirm

Untested until a logged standalone self-test pass by the
runner: code in this commit has not been executed here.
Could not confirm: lazy continuation lines, nested
blockquote marker spacing beyond column 1, blockquotes
in lists or code fences, encodings other than UTF-8,
very large files, binary files, or any browser
rendering (none ships). Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
