# local-exact-search - offline exact whole-token search over local text

opportunity: none

Offline, stdlib-only exact search: a distinct angle for the
missing search tool. Local `.md`/`.txt` files are scanned line
by line and tokenised into lowercase `[a-z0-9]+` tokens with an
optional internal apostrophe. A match is a token equal to the
query word exactly, case-insensitively - so `cat` matches
`cat`/`Cat` but not `cats`, `catalog`, `catalogue`, `category`
or `cathedral`. The query must be a single token; empty or
multi-word queries match nothing. One sorted row per match
(`file, line, column, text`, 1-based, column at the token
start), plus JSON/CSV. No network, no external resources.

## Files

- `local_exact_search.py`: CLI + `tokens`, `normalize_word`,
  `search_text`, `build_index`, `build_json_report`,
  `build_csv_report`.
- `self_test.py`: standalone self-test (socket blocked),
  covering exact vs prefix-like neighbours, case, empty/
  multi-word/missing word, apostrophe tokens, columns,
  sorting, JSON round-trip, CSV shape, CLI exit/JSON/CSV,
  app checks.
- `app/index.html`: offline browser page porting the same
  tokenisation/exact search to vanilla JS
  (`window.hiveAppRun(input, word)` for one `input.md`).

## Usage

~~~sh
python3 local_exact_search.py --root data --word cat
python3 local_exact_search.py --root data --word catalog --json
python3 local_exact_search.py --root data --word cat --csv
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
