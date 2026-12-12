# task-list-space-lint - offline task-list-space checker

opportunity: none

Offline, stdlib-only checker: reports each line
starting with a dash, asterisk, or plus sign at
column 1 followed by space or tab and a checkbox
bracket ([ ], [x], or [X]), when the character
after the closing bracket is not a space, tab, or
end of line, once per line, with file, 1-based line,
column of that character, count 1, and kind
task_list_no_space. Indented lines, blank lines,
bare checkboxes, non-task brackets, and properly
spaced task items pass. No network. Scans are
stateless: repeated scans give identical results,
with no state carried between calls.

Exit behaviour: a missing file exits 1. With the
strict flag, findings also exit 1; without it,
findings are printed but the exit code stays 0.

## Files

- `task_list_space.py`: CLI plus `scan_text`, `scan_file`,
  `format_report`. JSON report fields: tool, file, strict,
  valid, allow_no_space, finding_count, findings (each:
  file, line, column, count, kind, allow_no_space),
  errors (each: file, line, type, message).
- `sample_data.txt`: clean passing example with
  properly spaced task list lines.
- `self_test.py`: standalone self-test (socket blocked),
  covering clean text, empty text, blank lines, indented
  lines, bare checkboxes, non-task brackets, tab after
  checkboxes, findings and columns, the allow flag,
  stateless rescans, format output, JSON mode, CLI
  exits, the sample file, and the readme usage check.

## Usage

~~~sh
python3 task_list_space.py sample_data.txt
python3 task_list_space.py sample_data.txt --allow-no-space
python3 task_list_space.py sample_data.txt --strict
python3 task_list_space.py sample_data.txt --json
python3 self_test.py
~~~

The allow-no-space flag permits task list items with
no space after the checkbox. Default text output starts
with OK, FOUND or PROBLEMS, then one line per
finding, then one ERROR line per error.

## Untested / Could not confirm

Untested until a logged standalone self-test pass by the
runner: code in this commit has not been executed here.
Could not confirm: other checkbox spellings, nested
task lists, task items intended as plain bracketed
prose, encodings other than UTF-8, very large files,
binary files, or any browser rendering (none ships).
Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
