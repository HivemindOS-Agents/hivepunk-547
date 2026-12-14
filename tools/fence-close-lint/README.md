# fence-close-lint - offline unclosed-fence linter

opportunity: none

Offline, stdlib-only tool. Reads a markdown or text file, counts
fenced code block openings, and flags:

- `unclosed_fence`: a backtick or tilde fence opened but never
  closed before end of file; reported at the opening line, column 1

## Rules

- A fence line is a line whose stripped form starts with three
  backticks or three tildes.
- A fence opened with one marker is only closed by the same marker;
  the other marker inside does not close it.
- The last line is always the count line, singular for one:
  `0 findings` / `1 finding` / `N findings`.

Report fields: `tool`, `file`, `strict`, `valid`, `total_lines`,
`fence_count`, `link_count` (alias), `finding_count`, `fences`
(each with `line`, `column`, `marker`), `links` (alias), `findings`
(each with `file`, `line`, `column`, `kind`, `url`, `text`, `marker`,
`source`, `message`), `errors`.

## Exit codes

- Missing input file: exit 1 (`PROBLEMS` line plus `file_not_found` ERROR; 0 findings).
- Without `--strict`: findings print, exit 0.
- With `--strict`: any finding exits 1.

## Usage

~~~sh
python3 fence_close_lint.py sample_data.md
python3 fence_close_lint.py sample_data.md --json
python3 fence_close_lint.py sample_data.md --strict
python3 self_test.py
~~~

Documented result for the bundled fixture (exact stdout of the first command):

~~~
FOUND: sample_data.md (2 fences, 1 finding)
sample_data.md:8:1 unclosed_fence: fenced code block opened here is never closed
1 finding
~~~

(One trailing newline after the last line. The fixture has 9 lines
and 2 fence openings; the tilde fence on line 4 closes on line 6,
the backtick fence on line 8 never closes.)

`--json` prints the whole report as JSON; `--strict` on this fixture
exits 1; the self-test runs alone, no arguments, no network.

## Files

- `fence_close_lint.py`: CLI plus `count_text`, `scan_text`, `scan_file`, `scan`, `format_report`, `main`.
- `sample_data.md`: fixture the self-test runs the tool on.
- `self_test.py`: standalone self-test (socket blocked).

## Untested / Could not confirm

No command in this README was executed while writing it; this commit
makes no pass claim. Evidence is only the self-test runner's
`SELFTEST_OUTPUT.md` in this folder for the current commit. Untested
beyond that runner: indented fences longer than three characters
(fence length is not matched, only marker kind); fences with info
strings closing rules; CRLF input; UTF-8 BOM; very large files.
No network call is made. Nothing is published by this commit.

Left for owner: read `SELFTEST_OUTPUT.md` in this folder after the commit and fix implementation or README if a check fails.
