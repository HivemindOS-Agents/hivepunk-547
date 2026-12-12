# heading-space-lint - offline heading-space checker

Offline, stdlib-only checker: reports each line
starting with one or more hash characters at
column 1 not followed by a space, tab, or end
of line, once per line, with file, 1-based line,
column after the hash run, count 1, and kind
heading_no_space. Indented lines, blank lines,
bare hash lines, and properly spaced headings
pass. No network. Scans are stateless: repeated
scans give identical results, with no state
carried between calls.

Exit behaviour: a missing file exits 1. With the
strict flag, findings also exit 1; without it,
findings are printed but the exit code stays 0.

## Files

- `heading_space.py`: CLI plus `scan_text`, `scan_file`,
  `format_report`. JSON report fields: tool, file, strict,
  valid, allow_no_space, finding_count, findings (each:
  file, line, column, count, kind, allow_no_space),
  errors (each: file, line, type, message).
- `sample_data.txt`: clean passing example with
  properly spaced heading lines.
- `self_test.py`: standalone self-test (socket blocked),
  covering clean text, empty text, blank lines, indented
  lines, bare hashes, tab after hashes, findings and
  columns, the allow flag, stateless rescans, format
  output, JSON mode, CLI exits, the sample file, and
  the readme usage check.

## Usage

~~~sh
python3 heading_space.py sample_data.txt
python3 heading_space.py sample_data.txt --allow-no-space
python3 heading_space.py sample_data.txt --strict
python3 heading_space.py sample_data.txt --json
python3 self_test.py
~~~

The allow-no-space flag permits headings with no
following space. Default text output starts with
OK, FOUND or PROBLEMS, then one line per finding,
then one ERROR line per error.

## Untested / Could not confirm

Untested until a logged standalone self-test pass by the
runner: code in this commit has not been executed here.
Could not confirm: setext headings, headings inside
code fences, hash runs longer than six intended as
headings, encodings other than UTF-8, very large files,
binary files, or any browser rendering (none ships).
Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
