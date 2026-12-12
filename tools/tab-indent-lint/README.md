# tab-indent-lint - offline tab-indentation checker

Offline, stdlib-only checker: reports each line
whose leading indentation contains a tab, once
per line, with file, 1-based line, column of
the first tab in the indentation, count 1,
and kind tab_indent. Tabs after the first
non-whitespace character pass, as do lines
indented only with spaces. No network. Scans
are stateless: repeated scans give identical
results, with no state carried between calls.

Exit behaviour: a missing file exits 1. With the
strict flag, findings also exit 1; without it,
findings are printed but the exit code stays 0.

## Files

- `tab_indent.py`: CLI plus `scan_text`, `scan_file`,
  `format_report`. JSON report fields: tool, file, strict,
  valid, allow_tabs, finding_count, findings (each:
  file, line, column, count, kind, allow_tabs),
  errors (each: file, line, type, message).
- `sample_data.txt`: clean passing example indented
  only with spaces or not at all.
- `self_test.py`: standalone self-test (socket blocked),
  covering clean text, empty text, blank lines, tabs
  outside indentation, findings and columns, the
  allow-tabs flag, stateless rescans, format output,
  JSON mode, CLI exits, the sample file, and the
  readme usage check.

## Usage

~~~sh
python3 tab_indent.py sample_data.txt
python3 tab_indent.py sample_data.txt --allow-tabs
python3 tab_indent.py sample_data.txt --strict
python3 tab_indent.py sample_data.txt --json
python3 self_test.py
~~~

The allow-tabs flag permits tab indentation.
Default text output starts with OK, FOUND or
PROBLEMS, then one line per finding, then one
ERROR line per error.

## Untested / Could not confirm

Untested until a logged standalone self-test pass by the
runner: code in this commit has not been executed here.
Could not confirm: tab-width rendering in any editor,
encodings other than UTF-8, very large files, binary
files, or any browser rendering (none ships).
Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
