# length-line-search - offline lines by length

opportunity: none

Offline, stdlib-only search: it reports every non-blank line in
local .md/.txt files whose length falls within a range, one
row per matching line, with the length as the count. Length
is measured in characters after stripping leading and trailing
whitespace; internal spacing is preserved and counts toward
the length. Blank lines never match. One sorted row per
matching line (file, line, column, text, count; column always
1), plus JSON/CSV. Exit 0 on matches, 1 on none. No network.

## Files

- `length_line_search.py`: CLI plus `search_text`,
  `build_index`, `build_json_report`, `build_csv_report`.
- `self_test.py`: standalone self-test (socket blocked), covering
  count bounds (min, max, exact, inverted), blank exclusion,
  stripped lines, sorting, JSON/CSV, CLI exit/JSON/CSV, and the
  readme-usage-untested check. Builds its own temp fixtures.

## Usage

~~~sh
python3 length_line_search.py --root data --min-count 1 --max-count 4
python3 length_line_search.py --root data --min-count 5
python3 length_line_search.py --root data --max-count 3 --json
python3 length_line_search.py --root data --min-count 1 --csv
python3 self_test.py
~~~

The root flag defaults to `data` (no sample data ships; point it
at your own local files). The minimum flag defaults to 0 and
the maximum flag defaults to no upper bound. Default line
format: `file:line:column count=<count> text`.

## Untested

Untested until a logged standalone self-test pass by the runner:
code in this commit has not been executed here. Could not confirm:
standalone execution outside the runner, or any browser rendering
(none ships). Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
