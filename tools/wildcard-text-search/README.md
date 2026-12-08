# wildcard-text-search - offline wildcard pattern search over local text

opportunity: none

Offline, stdlib-only search distinct from exact/phrase search:
patterns use `*` for any run of characters (greedy, as in a
regular-expression dot-star) and `?` for any single character;
every other character is literal (so `.` in a pattern matches
only a dot). Matching is case-insensitive and per line, so a
match cannot cross lines. Zero-length matches are skipped, so
a lone `*` on a non-empty line yields one match. One sorted
row per match (`file, line, column, text`, 1-based, column at
match start), plus JSON/CSV. No network.

Note on a prior check: the closed `opp-547-2002-artifact-link-lint`
folder's self_test.py was not available in this step, so its
`readme-usage-untested` check could not be reproduced verbatim;
this tool's self_test.py implements that check (documented
flags must equal the real CLI flags, Untested section present)
against its own README and CLI.

## Files

- `wildcard_text_search.py`: CLI + `pattern_to_regex`,
  `search_text`, `build_index`, `build_json_report`,
  `build_csv_report`.
- `self_test.py`: standalone self-test (socket blocked),
  covering `*`, `?`, literal dot, case, empty/missing pattern,
  cross-line, sorting, JSON/CSV, CLI exit/JSON/CSV, and the
  readme-usage-untested check. Builds its own temp fixtures.

## Usage

~~~sh
python3 wildcard_text_search.py --root data --pattern "c*t"
python3 wildcard_text_search.py --root data --pattern "c?t" --json
python3 wildcard_text_search.py --root data --pattern "c*t" --csv
python3 self_test.py
~~~

`--root` defaults to `data` (no sample data ships; point it at
your own local files). `--pattern` defaults to empty, which
matches nothing. Exit 0 on matches, 1 on none. Default line
format: `file:line:column text`.

## Untested

Untested until a logged standalone self-test pass by the
runner: code in this commit has not been executed here.
Could not confirm: the exact contents of the prior closed
folder's self_test.py, or any browser rendering (none ships).
Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit;
publish remains for owner's Publish play.
