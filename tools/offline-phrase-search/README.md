# offline-phrase-search - offline phrase search over local text

Offline, stdlib-only phrase search: a distinct angle on the
missing search tool. Local `.md`/`.txt` files are scanned line
by line and tokenised into lowercase `[a-z0-9]+` tokens with an
optional internal apostrophe. A match is a run of consecutive
tokens equal to the phrase tokens, case-insensitively, within
one line - so `quick brown` matches `Quick, brown!` but not
`quick dog brown`, `brown quick`, or a phrase split across
lines. Overlapping matches count (`a a` occurs twice in
`a a a`). One sorted row per match (`file, line, column, text`,
1-based, column at the first token), plus JSON/CSV. No network,
no external resources.

## Files

- `offline_phrase_search.py`: CLI + `tokens`, `phrase_tokens`,
  `search_text`, `build_index`, `build_json_report`,
  `build_csv_report`.
- `self_test.py`: standalone self-test (socket blocked),
  covering contiguous vs non-contiguous/reversed/cross-line,
  case, punctuation adjacency, overlap, empty/missing phrase,
  columns, sorting, JSON/CSV, CLI exit/JSON/CSV, app checks.
- `app/index.html`: offline browser page porting the same
  tokenisation/phrase search to vanilla JS
  (`window.hiveAppRun(input, phrase)` for one `input.md`).

## Usage

~~~sh
python3 offline_phrase_search.py --root data --phrase "quick brown"
python3 offline_phrase_search.py --root data --phrase "quick brown" --json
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
