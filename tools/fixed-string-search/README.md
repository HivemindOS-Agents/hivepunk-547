# fixed-string-search - offline fixed-string search

opportunity: opp-547-1318

Offline, stdlib-only search: it reports every occurrence of a
literal string in local .md/.txt text files, one row per
occurrence, including overlapping occurrences. The scan
advances by one character after each find, so overlapping
matches are counted: 'ana' in 'banana' matches at columns 2
and 4, and 'aa' in 'aaaa' matches at columns 1, 2 and 3.
The string is literal, not a regular expression, and may be
a multiword phrase: internal spacing is preserved, so
'indented phrase' matches a stripped indented line at the
correct file, line and column (column counted in the
stripped line). Leading and trailing whitespace is stripped
before searching. Empty string matches nothing.
Case-sensitive by default; the ignore-case flag folds case
(reported text keeps its original casing). One sorted row per
occurrence (file, line, column, text; column is the 1-based
start of the occurrence in the stripped line), plus JSON/CSV.
Exit 0 on matches, 1 on none. No network.

## Files

- `fixed_string_search.py`: CLI plus `search_text`,
  `build_index`, `find_overlapping`, `count_overlapping`,
  `build_json_report`, `build_csv_report`. Overlap fix:
  the scan advances by one character, not by the length of
  the match, after each find.
- `self_test.py`: standalone self-test (socket blocked), covering
  the overlap-count checks ('ana' in 'banana', 'aa' in 'aaaa'),
  multiword-phrase file/line/column on stripped lines, phrase
  positions and counts, columns, literal characters, indented
  lines, case and ignore-case, empty and missing strings,
  sorting, JSON/CSV, CLI exit/JSON/CSV, and the
  readme-usage-untested check. Builds its own temp fixtures.

## Usage

~~~sh
python3 fixed_string_search.py --root data --phrase ana
python3 fixed_string_search.py --root data --phrase "indented phrase"
python3 fixed_string_search.py --root data --phrase ana --ignore-case --json
python3 fixed_string_search.py --root data --phrase cat --csv
python3 self_test.py
~~~

The root flag defaults to `data` (no sample data ships; point it
at your own local files). The phrase flag defaults to empty,
which matches nothing. Default line format: `file:line:column text`.

## Untested

Untested until a logged standalone self-test pass by the runner:
code in this commit has not been executed here. Could not confirm:
standalone execution outside the runner, or any browser rendering
(none ships). Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit and re-run python3 self_test.py alone there.
