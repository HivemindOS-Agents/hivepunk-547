# lowercase-line-search - offline lines by lowercase count

opportunity: none

Offline, stdlib-only search: it reports every non-blank line in
local .md/.txt files whose count of lowercase letters falls
within a range, one row per matching line, with the count and
the lowercase letters found. Lowercase letters are a through z.
Leading and trailing whitespace is stripped before reporting;
internal spacing is preserved. Blank lines never match, and
lines with no lowercase letters match only when the minimum
count is 0. One sorted row per matching line (file, line,
column, text, count, lowercase; column always 1), plus
JSON/CSV. Exit 0 on matches, 1 on none. No network.

## Files

- `lowercase_line_search.py`: CLI plus `search_text`,
  `build_index`, `build_json_report`, `build_csv_report`.
- `self_test.py`: standalone self-test (socket blocked), covering
  count bounds (min, max, exact, inverted), blank and
  lowercase-free exclusion, stripped lines, sorting, JSON/CSV,
  CLI exit/JSON/CSV, and the readme-usage-untested check. Builds
  its own temp fixtures.

## Usage

~~~sh
python3 lowercase_line_search.py --root data --min-count 1 --max-count 2
python3 lowercase_line_search.py --root data --min-count 2
python3 lowercase_line_search.py --root data --max-count 1 --json
python3 lowercase_line_search.py --root data --min-count 1 --csv
python3 self_test.py
~~~

The root flag defaults to `data` (no sample data ships; point it
at your own local files). The minimum flag defaults to 0 and
the maximum flag defaults to no upper bound. Default line
format: `file:line:column count=<count> lowercase text`.

## Untested

Untested until a logged standalone self-test pass by the runner:
code in this commit has not been executed here. Could not confirm:
standalone execution outside the runner, or any browser rendering
(none ships). Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
