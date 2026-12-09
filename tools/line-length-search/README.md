# line-length-locate - offline line-length range search

opportunity: none

Offline, stdlib-only search: it reports every non-blank line in
local .md/.txt files whose stripped length falls within a range,
one row per matching line, with its length. Leading/trailing
whitespace is stripped before measuring and reporting (internal
spacing and case are preserved and counted, so the length is the
stripped length). Blank lines never match. One sorted row per
matching line (file, line, column, text, length; column always 1),
plus JSON/CSV. Exit 0 on matches, 1 on none. No network.

## Files

- `line_length_locate.py`: CLI plus `search_text`, `build_index`,
  `build_json_report`, `build_csv_report`.
- `self_test.py`: standalone self-test (socket blocked), covering
  length bounds (min, max, exact, inverted), blank exclusion,
  stripped vs internal spacing, sorting, JSON/CSV, CLI exit/JSON/CSV,
  and the readme-usage-untested check. Builds its own temp fixtures.

## Usage

~~~sh
python3 line_length_locate.py --root data --min-length 5 --max-length 20
python3 line_length_locate.py --root data --min-length 10
python3 line_length_locate.py --root data --max-length 30 --json
python3 line_length_locate.py --root data --min-length 5 --csv
python3 self_test.py
~~~

The root flag defaults to `data` (no sample data ships; point it
at your own local files). The minimum flag defaults to 0 and the
maximum flag defaults to no upper bound. Default line format:
`file:line:column len=<length> text`.

## Untested

Untested until a logged standalone self-test pass by the runner:
code in this commit has not been executed here. Could not confirm:
standalone execution outside the runner, or any browser rendering
(none ships). Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
