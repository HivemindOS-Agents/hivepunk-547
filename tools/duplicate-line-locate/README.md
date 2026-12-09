# duplicate-line-locate - offline duplicate-line search

opportunity: none

Offline, stdlib-only search: it reports every occurrence of a
non-blank line that appears more than once within the same
local .md/.txt file, one row per occurrence, with its count
in that file. Leading/trailing whitespace is stripped before
comparing (internal spacing and case are preserved, so a
change of case or internal spacing is a different line).
Blank lines never match, and duplicates are per file, not
across files. One sorted row per occurrence (file, line,
column, text, count; column always 1, the start of the
stripped line), plus JSON/CSV. Exit 0 on matches, 1 on none.
No network.

## Files

- `duplicate_line_locate.py`: CLI plus `search_text`,
  `build_index`, `build_json_report`, `build_csv_report`.
- `self_test.py`: standalone self-test (socket blocked), covering
  duplicate counts and positions, per-file scope, case and
  internal spacing, indented and blank lines, sorting,
  JSON/CSV, CLI exit/JSON/CSV, and the readme-usage-untested
  check. Builds its own temp fixtures.

## Usage

~~~sh
python3 duplicate_line_locate.py --root data
python3 duplicate_line_locate.py --root data --json
python3 duplicate_line_locate.py --root data --csv
python3 self_test.py
~~~

The root flag defaults to `data` (no sample data ships; point it
at your own local files). Default line format:
`file:line:column text x<count>`.

## Untested

Untested until a logged standalone self-test pass by the runner:
code in this commit has not been executed here. Could not confirm:
standalone execution outside the runner, or any browser rendering
(none ships). Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
