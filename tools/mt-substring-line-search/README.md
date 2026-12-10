# mt-substring-line-search - offline lines containing a substring

opportunity: none

Offline, stdlib-only search: it reports every non-blank line in
local .md/.txt files that contains a given substring, one row
per matching line, with the occurrence count and the column of
the first occurrence. Matching is case-sensitive unless the
ignore-case flag is given. An empty needle matches every
non-blank line with count 0 and column 1. Leading and trailing
whitespace is stripped before reporting; internal spacing is
preserved. Blank lines never match. One sorted row per matching
line (file, line, column, text, count, needle), plus JSON/CSV.
Exit 0 on matches, 1 on none. No network.

## Files

- `substring_line_search.py`: CLI plus `search_text`,
  `build_index`, `build_json_report`, `build_csv_report`.
- `self_test.py`: standalone self-test (socket blocked), covering
  case-sensitive and ignore-case matching, occurrence counts,
  empty needle, blank exclusion, stripped lines, sorting,
  JSON/CSV, CLI exit/JSON/CSV, and the readme-usage-untested
  check. Builds its own temp fixtures.

## Usage

~~~sh
python3 substring_line_search.py --root data --needle cat
python3 substring_line_search.py --root data --needle cat --ignore-case
python3 substring_line_search.py --root data --needle cat --json
python3 substring_line_search.py --root data --needle cat --csv
python3 self_test.py
~~~

The root flag defaults to `data` (no sample data ships; point it
at your own local files). The needle flag defaults to empty,
which matches every non-blank line. Default line format:
`file:line:column count=<count> needle text`.

## Untested

Untested until a logged standalone self-test pass by the runner:
code in this commit has not been executed here. Could not confirm:
standalone execution outside the runner, or any browser rendering
(none ships). Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
