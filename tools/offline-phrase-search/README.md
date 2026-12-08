# offline-phrase-search — offline phrase search over local text

Offline, stdlib-only phrase search: a distinct angle on the
missing search tool. Local `.md`/`.txt` files are scanned line
by line; lines and the query are tokenised into lowercase
`[a-z0-9]+` tokens with an optional internal apostrophe, and a
match is a consecutive run of those tokens equal to the phrase
— so `quick brown` matches `quick,   brown` but not
`quick red brown`. One sorted row per match
(`file, line, column, text`, 1-based, column at the first
token), plus JSON/CSV. No network, no external resources.

## Files

- `offline_phrase_search.py`: CLI + `tokens`, `phrase_tokens`,
  `search_text`, `build_index`, `build_json_report`,
  `build_csv_report`.
- `self_test.py`: standalone self-test (socket blocked),
  covering consecutive-token phrases, punctuation/spacing,
  non-consecutive rejection, case, sorting, JSON round-trip,
  CSV shape, CLI exit/JSON/CSV, app presence/no-network-refs.
- `app/index.html`: offline browser page porting the same
  tokenisation/sequence search to vanilla JS
  (`window.hiveAppRun(input, phrase)` for one `input.md`).

## Usage

~~~sh
python3 offline_phrase_search.py --root data --phrase "quick brown"
python3 offline_phrase_search.py --root data --phrase "brown fox" --json
python3 offline_phrase_search.py --root data --phrase "quick brown" --csv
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
