# offline-prefix-search — offline prefix search over local text

opportunity: none

Offline, stdlib-only prefix search: a distinct angle on the
missing search tool. Local `.md`/`.txt` files are scanned line
by line and tokenised into lowercase `[a-z0-9]+` tokens with
an optional internal apostrophe. A match is a token whose
lowercase form starts with the query prefix — so `cat`
matches `cat`, `cats`, `catalog`, `catalogue` and `category`,
while `catalog` is narrower. One sorted row per match
(`file, line, column, text`, 1-based, column at the token
start), plus JSON/CSV. No network, no external resources.

## Files

- `offline_prefix_search.py`: CLI + `tokens`, `search_text`,
  `build_index`, `build_json_report`, `build_csv_report`.
- `self_test.py`: standalone self-test (socket blocked),
  covering prefix widening/narrowing, exact-width prefixes,
  case, empty/missing prefix, columns, sorting, JSON
  round-trip, CSV shape, CLI exit/JSON/CSV, app checks.
- `app/index.html`: offline browser page porting the same
  tokenisation/prefix search to vanilla JS
  (`window.hiveAppRun(input, prefix)` for one `input.md`).

## Usage

~~~sh
python3 offline_prefix_search.py --root data --prefix cat
python3 offline_prefix_search.py --root data --prefix catalog --json
python3 offline_prefix_search.py --root data --prefix cat --csv
python3 self_test.py
~~~

`--root` defaults to `data` (no sample data ships; point it at
your own local files). Exit 0 on matches, 1 on none.
Self-test builds its own temp fixture. Default line format:
`file:line:column text`.

## Untested

Untested until a logged standalone self-test pass: code in this
commit has not been executed here. Could not confirm: headless
browser run of `app/index.html`. Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit;
publish remains for owner's Publish play.
