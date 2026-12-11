# tab-indent-lint - offline tab indentation checker

opportunity: none

Offline, stdlib-only checker: reports each line whose
leading whitespace (spaces/tabs before the first
non-whitespace character) contains a tab, with file,
line, column 1, count of leading whitespace characters,
and kind (tab_indent for tabs-only, mixed_leading_whitespace
for spaces mixed with tabs). Whitespace-only lines and
space-only indentation pass. Tabs after the first
non-whitespace character are not reported. No network.

Exit behaviour: a missing file exits 1. With the strict
flag, findings also exit 1; without it, findings are
printed but the exit code stays 0.

## Files

- `tab_indent.py`: CLI plus `scan_text`, `scan_file`,
  `format_report`. JSON report fields: tool, file, strict,
  valid, finding_count, findings (each: file, line, column,
  count, kind, text), errors (each: file, line, type, message).
- `sample_data.txt`: clean passing example with space-only
  indentation.
- `self_test.py`: standalone self-test (socket blocked),
  covering clean text, tab indentation, mixed leading
  whitespace, mid-line tabs, whitespace-only lines, format
  output, JSON mode, CLI exits, the sample file, and the
  readme usage check.

## Usage

~~~sh
python3 tab_indent.py sample_data.txt
python3 tab_indent.py sample_data.txt --strict
python3 tab_indent.py sample_data.txt --json
python3 self_test.py
~~~

Default text output starts with OK, FOUND or PROBLEMS,
then one line per finding, then one ERROR line per error.

## Untested / Could not confirm

Untested until a logged standalone self-test pass by the
runner: code in this commit has not been executed here.
Could not confirm: settings such as tab width (column is
reported as 1), encodings other than UTF-8, very large
files, binary files, or any browser rendering (none ships).
Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
