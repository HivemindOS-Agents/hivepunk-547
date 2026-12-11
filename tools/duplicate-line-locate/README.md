# duplicate-line-lint - offline duplicate line checker

Offline, stdlib-only checker: reports each non-empty line
whose stripped content has already appeared earlier in a
text file, with file, line, first_line and text.
Whitespace-only lines are ignored. No network.

Exit behaviour: a missing file exits 1. With the strict
flag, duplicates also exit 1; without it, duplicates are
printed but the exit code stays 0.

## Files

- `duplicate_lines.py`: CLI plus `scan_text`, `scan_file`,
  `format_report`. JSON report fields: tool, file, strict,
  valid, finding_count, findings (each: file, line,
  first_line, text), errors (each: file, line, type,
  message).
- `sample_data.txt`: clean passing example with unique lines.
- `self_test.py`: standalone self-test (socket blocked),
  covering clean text, duplicates, whitespace-only lines,
  stripped matching, format output, JSON mode, CLI exits,
  the sample file, and the readme usage check.

## Usage

~~~sh
python3 duplicate_lines.py sample_data.txt
python3 duplicate_lines.py sample_data.txt --strict
python3 duplicate_lines.py sample_data.txt --json
python3 self_test.py
~~~

Default text output starts with OK, FOUND or PROBLEMS,
then one line per duplicate, then one ERROR line per error.

## Untested / Could not confirm

Untested until a logged standalone self-test pass by the
runner: code in this commit has not been executed here.
Could not confirm: non-adjacent semantic duplicates with
different wording (cannot be detected), encodings other
than UTF-8, very large files, binary files, or any browser
rendering (none ships). Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
