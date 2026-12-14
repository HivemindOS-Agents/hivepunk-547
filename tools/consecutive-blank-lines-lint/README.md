# consecutive-blank-lint - offline consecutive blank line linter

Offline, stdlib-only tool. Reads a markdown or text file and flags
the 2nd and later line of each run of consecutive blank lines:

- `consecutive_blank_line`: reported at the extra blank line,
  column 1, one finding per extra blank line. A triple blank run
  therefore gives 2 findings.

A blank line is empty or whitespace-only. A single blank line is
clean by default (`--maximum N` changes the allowed run length).
Blank lines inside fenced code blocks (backtick or tilde fences)
are exempt and reset the run.

## Rules

- Only consecutive blank lines are checked; other spacing is fine.
- The last line is always the count line, singular for one:
  `0 findings` / `1 finding` / `N findings`.

Report fields: `tool`, `file`, `strict`, `valid`, `total_lines`,
`line_count` (alias), `blank_line_count`, `blank_count` (alias),
`maximum`, `finding_count`, `links` (empty), `findings` (each with
`file`, `line`, `column`, `kind`, `url`, `text`, `source`,
`message`), `errors`.

## Exit codes

- Missing input file: exit 1 (`PROBLEMS` line plus `file_not_found` ERROR; 0 findings).
- Without `--strict`: findings print, exit 0.
- With `--strict`: any finding exits 1.

## Usage

~~~sh
python3 consecutive_blank_lint.py sample_data.md
python3 consecutive_blank_lint.py sample_data.md --json
python3 consecutive_blank_lint.py sample_data.md --strict
python3 self_test.py
~~~

Documented result for the bundled fixture (exact stdout of the first command):

~~~
FOUND: sample_data.md (10 lines, 3 findings)
sample_data.md:5:1 consecutive_blank_line: more than one consecutive blank line
sample_data.md:8:1 consecutive_blank_line: more than one consecutive blank line
sample_data.md:9:1 consecutive_blank_line: more than one consecutive blank line
3 findings
~~~

(One trailing newline after the last line of output. The fixture
has blank runs at lines 4-5 and 7-9, so the extra blank lines are
5, 8 and 9.)

`--json` prints the whole report as JSON; `--strict` on this fixture
exits 1; the self-test runs alone, no arguments, no network.

## Files

- `consecutive_blank_lint.py`: CLI plus `count_text`, `scan_text`, `scan_file`, `scan`, `format_report`, `main`.
- `sample_data.md`: fixture the self-test runs the tool on.
- `self_test.py`: standalone self-test (socket blocked). Unchanged in the verification step.
- `ARTIFACTS.md`: host runner output recorded for verification.

## Untested / Could not confirm

No command in this README was executed locally while writing it;
this commit makes no pass claim of its own. Evidence is the host
self-test runner's `SELFTEST_OUTPUT.md` in this folder for the
current commit, and `ARTIFACTS.md` records the host-reported output
for the prior run (2026-12-14 08:55 UTC). Untested beyond that
runner: indented fences deeper than a simple lstrip check,
mismatched/unclosed fences interacting with blank runs, CRLF
input, UTF-8 BOM, very large files. No network call is made.
Nothing is published by this commit.

Left for owner: read `SELFTEST_OUTPUT.md` in this folder after the commit and fix implementation or fixture spacing if a check fails.
