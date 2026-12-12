# checkbox-space-lint - offline checkbox spacing linter

opportunity: none

Offline, stdlib-only tool: finds Markdown
checkbox markers `[ ]`, `[x]` and `[X]`. A
well-formed marker follows a list marker
(`-`, `*` or `+`) and exactly one space
(after any leading indentation) and is followed
by end-of-line or exactly one space before
text. One checkbox_space finding per malformed
marker, with file, 1-based line, column of `[`,
count 1, marker, and message. Lines without a
marker are ignored. Empty text reports zero
lines and zero findings. No network. Scans are
stateless.

Exit behaviour: a missing file exits 1. With the
strict flag, findings also exit 1; without it,
findings are printed but exit stays 0.

## Files

- `checkbox_space.py`: CLI plus `count_text`,
  `scan_text`, `scan_file`, `scan`,
  `format_report`. Report fields: tool, file,
  strict, valid, total_lines, finding_count,
  findings (each: file, line, column, count,
  kind, marker, message), errors (file, line,
  type, message).
- `sample_data.md`: small clean sample.
- `self_test.py`: standalone self-test (socket
  blocked), covering clean markers, no-space,
  double-space, missing list marker, empty
  text, non-checkbox text, stateless rescans,
  format, JSON mode, CLI exits, sample file,
  and the readme usage check.

## Usage

~~~sh
python3 checkbox_space.py sample_data.md
python3 checkbox_space.py sample_data.md --strict
python3 checkbox_space.py sample_data.md --json
python3 self_test.py
~~~

Default text output starts with OK, FOUND or
PROBLEMS, then one line per finding, then
ERROR lines.

## Untested / Could not confirm

Untested until a logged standalone self-test
pass by the runner: code in this commit has not
herebeen executed by this agent. Could not
confirm: ordered-list checkboxes, checkboxes
inside prose or code spans, tabs before a
marker, or whether a bare marker at end of
line with a trailing space should be allowed
for a given user. Nothing published here.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
