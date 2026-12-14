# duplicate-heading-lint - offline Markdown heading linter

opportunity: none

Offline, stdlib-only tool. Reads a markdown or text file, counts
ATX headings, and flags two things:

- `duplicate_heading`: the same heading text appears again
  (case-insensitive, whitespace collapsed; 2nd and later occurrence;
  the first occurrence stays clean)
- `empty_heading`: a heading marker with no text, e.g. `##`

## What counts as a heading

- ATX headings at line start: 1-6 `#` followed by whitespace and
  text, or the markers alone on a line. An optional closing run of
  hashes (`## Title ##`) is not part of the text.
- Heading-looking text inside a fenced code block (backtick or
  tilde fence) is skipped.
- Setext headings (underlined with `===` or `---`) are not counted.

Report fields: `tool`, `file`, `strict`, `valid`, `total_lines`,
`heading_count`, `link_count` (alias of heading_count), `findings`
(each with `file`, `line`, `column`, `kind`, `url`, `text`, `level`,
`source`, `message`), `headings`, `links` (alias), `errors`.
All findings report column 1.

## Output

The last line is always the count line, with the singular for one:
`0 findings` / `1 finding` / `N findings`.

## Exit codes

- Missing input file: exit 1 (`PROBLEMS` line plus a
  `file_not_found` ERROR line; 0 findings reported).
- Without `--strict`: findings print, exit 0.
- With `--strict`: any finding exits 1.

## Usage

~~~sh
python3 duplicate_heading_lint.py sample_data.md
python3 duplicate_heading_lint.py sample_data.md --json
python3 duplicate_heading_lint.py sample_data.md --strict
python3 self_test.py
~~~

Documented result for the bundled fixture (exact stdout of the
first command, with the path as given):

~~~
FOUND: sample_data.md (5 headings, 2 findings)
sample_data.md:6:1 duplicate_heading: heading text already seen: Setup
sample_data.md:7:1 empty_heading: heading has no text
2 findings
~~~

(One trailing newline after the last line. The fixture has 11
lines and 5 headings; the `## Setup` inside the tilde fence on
line 9 is skipped, and the first `## Setup` on line 4 is clean.)

`--json` prints the whole report as JSON; `--strict` on this
fixture exits 1; the self-test runs alone, no arguments, no network.

## Files

- `duplicate_heading_lint.py`: CLI plus `count_text`, `scan_text`,
  `scan_file`, `scan`, `format_report`, `main`.
- `sample_data.md`: the fixture the self-test runs the tool on.
- `self_test.py`: standalone self-test (socket blocked).

## Untested / Could not confirm

No command in this README was executed while writing it; this
commit makes no pass claim. Evidence is only the self-test
runner's `SELFTEST_OUTPUT.md` in this folder for the current
commit. Untested on a live interpreter beyond that runner: CRLF
input; a UTF-8 BOM; headings indented up to three spaces (not
counted here); Setext headings (not counted); very large files
(read whole into memory); non-ASCII heading text. No network call
is made by the tool or the test. Nothing is published by this commit.

Left for owner: read `SELFTEST_OUTPUT.md` in this folder after the
commit and fix the implementation or this README if a check fails.
