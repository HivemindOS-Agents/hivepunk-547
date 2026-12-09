# word-count-line-search - offline lines by word count

opportunity: none

Offline, stdlib-only search: it reports every non-blank line in
local .md/.txt files whose count of whitespace-separated words
falls within a range, one row per matching line, with the count
and the words found. Words are the parts left after splitting
the stripped line on whitespace runs; punctuation stays attached
to its word. Leading and trailing whitespace is stripped before
reporting; internal spacing in the reported text is preserved.
Blank lines never match. One sorted row per matching line
(file, line, column, text, count, words; column always 1), plus
JSON/CSV. Exit 0 on matches, 1 on none. No network.

## Files

- `word_count_line_search.py`: CLI plus `search_text`,
  `build_index`, `build_json_report`, `build_csv_report`.
- `self_test.py`: standalone self-test (socket blocked), covering
  count bounds (min, max, exact, inverted), blank exclusion,
  stripped lines, sorting, JSON/CSV, CLI exit/JSON/CSV, and the
  readme-usage-untested check. Builds its own temp fixtures.

## Usage

~~~sh
python3 word_count_line_search.py --root data --min-count 1 --max-count 2
python3 word_count_line_search.py --root data --min-count 2
python3 word_count_line_search.py --root data --max-count 1 --json
python3 word_count_line_search.py --root data --min-count 1 --csv
python3 self_test.py
~~~

The root flag defaults to `data` (no sample data ships; point it
at your own local files). The minimum flag defaults to 0 and
the maximum flag defaults to no upper bound. Default line
format: `file:line:column count=<count> words text`.

## Untested

Untested until a logged standalone self-test pass by the runner:
code in this commit has not been executed here. Could not confirm:
standalone execution outside the runner, or any browser rendering
(none ships). Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
