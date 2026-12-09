# line-suffix-search - offline literal suffix search over local text

opportunity: none

Offline, stdlib-only search distinct from substring, whole-word,
regex, wildcard and prefix search: it reports lines whose
stripped text ends with a literal suffix. Matching is per line,
so a match cannot cross lines, and a suffix occurring mid-line
does not count. Empty suffix matches nothing. Case-sensitive
by default; use the ignore-case flag for case-insensitive
comparison (reported text keeps its original casing). One
sorted row per match (file, line, column, text, column at the
start of the suffix in the stripped line), plus JSON/CSV.
Exit 0 on matches, 1 on none. No network.

## Files

- `line_suffix_search.py`: CLI plus `search_text`, `build_index`,
  `build_json_report`, `build_csv_report`.
- `self_test.py`: standalone self-test (socket blocked), covering
  suffix semantics (not substring), literal dot, case and
  ignore-case, empty/missing suffix, cross-line, sorting, JSON/CSV,
  CLI exit/JSON/CSV, and the readme-usage-untested check. Builds
  its own temp fixtures.

## Usage

~~~sh
python3 line_suffix_search.py --root data --suffix cat
python3 line_suffix_search.py --root data --suffix cat --ignore-case --json
python3 line_suffix_search.py --root data --suffix cat --csv
python3 self_test.py
~~~

The root flag defaults to `data` (no sample data ships; point it
at your own local files). The suffix flag defaults to empty,
which matches nothing. Default line format: `file:line:column text`.

## Untested

Untested until a logged standalone self-test pass by the runner:
code in this commit has not been executed here. Could not confirm:
standalone execution outside the runner, or any browser rendering
(none ships). Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
