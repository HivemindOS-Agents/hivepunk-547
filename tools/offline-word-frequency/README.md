# offline-word-search — offline whole-word search over local text

Offline, stdlib-only whole-word search for a missing search
tool. It scans local `.md`/`.txt` files line by line, tokenising
words as `[A-Za-z0-9]+` with an optional internal apostrophe
(e.g. `don't`), and matches a whole token equal to the query
word case-insensitively — so `cat` does not match `cats` or
`catalog`. Emits one sorted row per match
(`file, line, column, text`, 1-based), plus JSON/CSV reports.
No network, no external resources.

## Files

- `offline_word_search.py`: CLI + `tokens`, `search_text`,
  `build_index`, `build_json_report`, `build_csv_report`.
- `self_test.py`: standalone self-test (socket blocked), covering
  whole-word vs substring, case rules, apostrophe tokens,
  punctuation boundaries, sorting, JSON round-trip, CSV shape,
  CLI exit/JSON/CSV, and presence/no-network-refs of the app.
- `app/index.html`: offline browser page porting the same
  tokenisation/search/sorting/default CLI line format to vanilla
  JS (`window.hiveAppRun(input, word)` for one `input.md`).

## Usage

~~~sh
python3 offline_word_search.py --root data --word cat
python3 offline_word_search.py --root data --word guide --json
python3 offline_word_search.py --root data --word cat --csv
python3 self_test.py
~~~

A folder of local docs is read from `--root` (default `data`; no
sample data ships in this step, so create your own or point
`--root` at existing local files). Exit 0 when matches found, 1
when none. Self-test builds its own temp fixture. Default CLI
line format: `file:line:column text`.

## Untested

Untested until a logged standalone self-test pass: code in this
commit has not been executed here, so search/CSV/CLI and browser
rendering are unverified. Could not confirm: headless browser run
of `app/index.html`. Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit;
publish remains for owner's Publish play.
