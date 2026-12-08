# fixed-string-search - offline literal substring search over local text

opportunity: none

Offline, stdlib-only search distinct from exact-token and
wildcard search: the phrase is a fixed literal string (no
wildcards, no regular-expressions), and every overlapping
starting position is reported, so `ana` in `banana` matches
at columns 2 and 4. Matching is per line, so a match cannot
cross lines. Case-sensitive by default; use the ignore-case
flag for case-insensitive comparison (reported text keeps
its original casing). Empty phrase matches nothing. One
sorted row per match (`file, line, column, text`, 1-based,
column at match start), plus JSON/CSV. No network.

Note: the closed `opp-547-2002-*` and `mt-search-*` folders
named as closed in progress are not used. This tool's
self_test.py implements the readme-usage-untested check
(documented flags must equal the real CLI flags, and an
Untested section must be present) against its own README
and CLI.

## Files

- `fixed_string_search.py`: CLI plus `search_text`,
  `build_index`, `build_json_report`, `build_csv_report`.
- `self_test.py`: standalone self-test (socket blocked),
  covering overlapping matches, literal dot/star, case and
  ignore-case, empty/missing phrase, cross-line, sorting,
  JSON/CSV, CLI exit/JSON/CSV, and the readme-usage-untested
  check. Builds its own temp fixtures.

## Usage

~~~sh
python3 fixed_string_search.py --root data --phrase ana
python3 fixed_string_search.py --root data --phrase cat --ignore-case --json
python3 fixed_string_search.py --root data --phrase ana --csv
python3 self_test.py
~~~

The root flag defaults to `data` (no sample data ships;
point it at your own local files). The phrase flag defaults
to empty, which matches nothing. Exit 0 on matches, 1 on
none. Default line format: `file:line:column text`.

## Untested

Untested until a logged standalone self-test pass by the
runner: code in this commit has not been executed here.
Could not confirm: standalone execution outside the runner,
or any browser rendering (none ships). Nothing published
by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit;
publish remains for owner's Publish play.
