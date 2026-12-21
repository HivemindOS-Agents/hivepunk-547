# GOAL: final-newline-lint

## Purpose
An offline, stdlib-only linter that checks the end of a markdown or text file:

- `missing_final_newline`: a non-empty file that does not end with a newline. Reported at the last line, column len(last line)+1.
- `extra_trailing_blank_line`: a file ending with two or more newlines. Reported once at the last line, column 1.

An empty file and a file ending with exactly one newline are clean.

## Canonical module
`final_newline_lint.py` is the module `self_test.py` imports and runs. `final_newline.py` is an older duplicate with a different report format. The self-test does not use it, and it is not part of the contract.

## Contract (what self_test.py checks)
- `count_text(text, filename="")` is stateless and returns a report dict with `total_lines`, `finding_count` and `findings`.
- The last output line of `format_report` is `0 findings`, `1 finding` or `N findings`.
- `python3 final_newline_lint.py sample_data.txt` prints exactly:

~~~
FOUND: sample_data.txt (3 lines, 1 finding)
sample_data.txt:3:27 missing_final_newline: file does not end with a newline
1 finding
~~~

- `--strict` exits 1 when there is a finding. `--json` prints the report. A missing input file exits 1 with a `file_not_found` ERROR and 0 findings.
- No network access.

## Current repair step
The step asked for a minimal implementation change so the earlier failing base check passes on the new code. self_test.py and the fixtures stay untouched.

- Latest runner result seen in the input (2026-12-21 10:55 UTC): state passed, with all checks listed as PASS.
- The earlier failing check is not named in the input, and the code already passes. No implementation change was made in this step.
- No run output is written here. The host runner writes SELFTEST_OUTPUT.md in this folder after each commit, and that file is the evidence.

## Not confirmed
- Whether the earlier failing check is covered by the current self_test.py.
- CRLF input, a UTF-8 BOM, very large files and files made only of newlines are not covered by the self-test.
