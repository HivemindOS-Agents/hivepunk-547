# ordered-list-space-lint - offline ordered-list space checker

Offline, stdlib-only checker: reports each line
starting at column 1 with one or more digits
followed by a dot or closing parenthesis, when
the character after that marker is not a space,
tab, or end of line, once per line, with file,
1-based line, column of that character, count 1,
and kind ordered_list_no_space. Indented lines,
blank lines, bare markers, and properly spaced
lines pass. No network. Scans are stateless:
repeated scans give identical results, with no
state carried between calls.

Exit behaviour: a missing file exits 1. With the
strict flag, findings also exit 1; without it,
findings are printed but the exit code stays 0.

## Files

- `ordered_list_space.py`: CLI plus `scan_text`, `scan_file`,
  `scan`, `format_report`. JSON report fields: tool, file, strict,
  valid, allow_no_space, finding_count, findings (each:
  file, line, column, count, kind, allow_no_space),
  errors (each: file, line, type, message).
- `sample_data.txt`: clean passing example with
  properly spaced ordered list lines.
- `self_test.py`: standalone self-test (socket blocked),
  covering clean text, empty text, blank lines, indented
  lines, bare markers, tab after marker, findings and
  columns, the allow flag, stateless rescans, format
  output, JSON mode, CLI exits, the sample file, and
  the readme usage check.

## Usage

~~~sh
python3 ordered_list_space.py sample_data.txt
python3 ordered_list_space.py sample_data.txt --allow-no-space
python3 ordered_list_space.py sample_data.txt --strict
python3 ordered_list_space.py sample_data.txt --json
python3 self_test.py
~~~

The allow-no-space flag permits ordered markers
with no space after the marker. Default text output
starts with OK, FOUND or PROBLEMS, then one line
per finding, then one ERROR line per error.

## Untested / Could not confirm

Untested until a logged standalone self-test pass by the
runner: code in this commit has not been executed here.
Could not confirm: nested or indented ordered lists
beyond column 1, renumbering correctness, markers
inside code fences or blockquotes, decimal numbers
or sentences starting with digits that are not list
items, encodings other than UTF-8, very large files,
binary files, or any browser rendering (none ships).
Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
