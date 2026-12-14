# final-newline-lint - offline final-newline linter

opportunity: none

Offline, stdlib-only tool. Reads a markdown or text file and flags:

- `missing_final_newline`: a non-empty file that does not end with
  a newline; reported at the last line, column len(line)+1
- `extra_trailing_blank_line`: a file ending with two or more
  newlines (a trailing blank line); reported at the last line,
  column 1, one finding however many extra newlines there are

An empty file and a file ending with exactly one newline are clean.

## Rules

- Only the end of the file is checked; blank lines inside are fine.
- The last line is always the count line, singular for one:
  `0 findings` / `1 finding` / `N findings`.

Report fields: `tool`, `file`, `strict`, `valid`, `total_lines`,
`line_count` (alias), `link_count` (alias), `finding_count`,
`links` (empty), `findings` (each with `file`, `line`, `column`,
`kind`, `url`, `text`, `source`, `message`), `errors`.

## Exit codes

- Missing input file: exit 1 (`PROBLEMS` line plus `file_not_found` ERROR; 0 findings).
- Without `--strict`: findings print, exit 0.
- With `--strict`: any finding exits 1.

## Usage

~~~sh
python3 final_newline_lint.py sample_data.txt
python3 final_newline_lint.py sample_data.txt --json
python3 final_newline_lint.py sample_data.txt --strict
python3 self_test.py
~~~

Documented result for the bundled fixture (exact stdout of the first command):

~~~
FOUND: sample_data.txt (3 lines, 1 finding)
sample_data.txt:3:27 missing_final_newline: file does not end with a newline
1 finding
~~~

(One trailing newline after the last line of output. The fixture has
3 lines; its last line `Text without final newline` is 26 characters
and has no newline after it, hence column 27.)

`--json` prints the whole report as JSON; `--strict` on this fixture
exits 1; the self-test runs alone, no arguments, no network.

## Files

- `final_newline_lint.py`: CLI plus `count_text`, `scan_text`, `scan_file`, `scan`, `format_report`, `main`.
- `sample_data.txt`: fixture the self-test runs the tool on; deliberately has no final newline.
- `self_test.py`: standalone self-test (socket blocked).

## Untested / Could not confirm

No command in this README was executed while writing it; this commit
makes no pass claim. Evidence is only the self-test runner's
`SELFTEST_OUTPUT.md` in this folder for the current commit. Untested
beyond that runner: CRLF input (a trailing carriage return counts
as a character of the last line); UTF-8 BOM; very large files; a
file consisting only of newlines. No network call is made. Nothing
is published by this commit.

Left for owner: read `SELFTEST_OUTPUT.md` in this folder after the commit and fix implementation or README if a check fails.
