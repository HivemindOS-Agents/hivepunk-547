# mixed-indentation-lint - offline mixed indentation checker

opportunity: none

Offline, stdlib-only checker: reports each line whose
leading indentation (spaces and tabs before the first
non-whitespace character) contains both a tab and a
space, with file, line, 1-based column of the first
leading character introducing the second kind, count of
leading whitespace characters, kind mixed_indentation,
and tabs/spaces counts. Tabs-only and spaces-only leading
indentation pass. Tabs after the first non-whitespace
character pass. Whitespace-only lines are skipped. No
network.

Exit behaviour: a missing file exits 1. With the strict
flag, findings also exit 1; without it, findings are
printed but the exit code stays 0.

## Files

- `mixed_indentation.py`: CLI plus `scan_text`, `scan_file`,
  `format_report`. JSON report fields: tool, file, strict,
  valid, finding_count, findings (each: file, line, column,
  count, kind, tabs, spaces), errors (each: file, line,
  type, message).
- `sample_data.txt`: clean passing example using spaces only.
- `self_test.py`: standalone self-test (socket blocked),
  covering clean tabs-only, clean spaces-only, mixed
  indentation, non-leading tabs, format output, JSON mode,
  CLI exits, the sample file, and the readme usage check.

## Usage

~~~sh
python3 mixed_indentation.py sample_data.txt
python3 mixed_indentation.py sample_data.txt --strict
python3 mixed_indentation.py sample_data.txt --json
python3 self_test.py
~~~

Default text output starts with OK, FOUND or PROBLEMS,
then one line per finding, then one ERROR line per error.

## Untested / Could not confirm

Untested until a logged standalone self-test pass by the
runner: code in this commit has not been executed here.
Could not confirm: encodings other than UTF-8, CRLF line
endings, very large files, binary files, or any browser
rendering (none ships). Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
