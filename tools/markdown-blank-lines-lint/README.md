# markdown-blank-lines-lint

opportunity: none

A small, stdlib-only Python CLI that checks Markdown files for excess blank lines.

## Rules

1. **Multiple consecutive blank lines** — a run of blank lines longer than the
   allowed maximum (default 1) is reported once, at the first line of the run.
   Blank lines inside fenced code blocks (``` or ~~~ fences) are ignored.
2. **Trailing blank lines at EOF** — one or more blank lines at the very end
   of the file are reported. A file ending with a single newline after
   content (the normal case) is clean.

## Usage

~~~
python3 markdown_blank_lines.py FILE.md [FILE2.md ...]
python3 markdown_blank_lines.py --max-consecutive 2 FILE.md
~~~

Output is one line per finding:

~~~
FILE.md:3: multiple-consecutive-blank-lines: 2 consecutive blank lines (max allowed: 1)
~~~

Exit codes: `0` = clean, `1` = findings, `2` = file/argument error.

## Self-test

~~~
python3 self_test.py
~~~

Uses in-memory cases only; no network or fixture files.

## Untested limits

- CRLF line endings are handled only via Python's universal newline splitting;
  this has not been verified against a CRLF file.
- Fence detection is simple (a line whose first non-space characters are three
  backticks or three tildes toggles the fence); info strings, longer fences,
  and nested fences with different lengths are not fully modelled.
- Only the two rules above are checked; other Markdown style rules are out of scope.
- Behaviour on files larger than a few thousand lines has not been benchmarked.
