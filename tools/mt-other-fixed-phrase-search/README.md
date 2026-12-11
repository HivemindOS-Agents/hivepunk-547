# mt-other-heading-outline - offline Markdown heading outline checker

Offline, stdlib-only checker: lists ATX headings (levels 1-6)
outside fenced code blocks, and reports empty headings and
level jumps greater than one, such as a level 1 heading
followed directly by a level 3 heading. No network.

Exit behaviour: a missing file or a file with no headings
exits 1. With the strict flag, outline problems also exit 1;
without it, problems are printed but the exit code stays 0.

## Files

- `heading_outline.py`: CLI plus `scan_text`, `scan_file`,
  `format_report`. JSON report fields: tool, file, strict,
  valid, heading_count, headings (each: line, level, text),
  errors (each: file, line, type, message).
- `sample_data.md`: small passing example (Title, Section,
  Subsection, Another section).
- `self_test.py`: standalone self-test (socket blocked),
  covering passing, fenced-code ignoring, skipped level,
  empty heading, empty file, strict and JSON modes, CLI
  exits, the sample file, and the readme usage check.

## Usage

~~~sh
python3 heading_outline.py sample_data.md
python3 heading_outline.py sample_data.md --strict
python3 heading_outline.py sample_data.md --json
python3 self_test.py
~~~

Default text output starts with OK or PROBLEMS, then one
line per heading, then one ERROR line per problem.

## Untested / Could not confirm

Untested until a logged standalone self-test pass by the
runner: code in this commit has not been executed here.
Could not confirm: Setext (underline-style) headings, which
are not recognised; headings indented four or more spaces;
encodings other than UTF-8; very large files; unclosed
fences (headings after one are ignored); or any browser
rendering (none ships). Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
