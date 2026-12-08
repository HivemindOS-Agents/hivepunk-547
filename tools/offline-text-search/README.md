# offline-text-search — offline substring/regex search over local text

opportunity: none

Offline, stdlib-only search for a missing search tool. It scans
local `.md`/`.txt` files line by line for a case-insensitive
substring (default) or a case-sensitive regex (`--regex`), and
emits one sorted row per match (`file, line, column, text`,
1-based). JSON and CSV reports, no network, no external
resources.

## Files

- `offline_text_search.py`: CLI + `search_text`, `build_index`,
  `build_json_report`, `build_csv_report`.
- `self_test.py`: standalone self-test (socket blocked), covering
  substring/regex matching, case rules, non-overlapping matches,
  sorting, JSON round-trip, CSV shape, CLI exit/JSON/CSV/bad-regex,
  and presence/no-network-refs of the app.
- `app/index.html`: offline browser page porting substring search
  (regex via JS RegExp when the regex box is checked) to vanilla
  JS (`window.hiveAppRun(input, query, regex)` for one `input.md`).

## Usage

~~~sh
python3 offline_text_search.py --root data --query offline
python3 offline_text_search.py --root data --query 'off.*e' --regex --json
python3 offline_text_search.py --root data --query guide --csv
python3 self_test.py
~~~

A folder of local docs is read from `--root` (default `data`; no
sample data ships in this step, so create your own or point
`--root` at existing local files). Exit 0 when matches found, 1
when none, 2 on an invalid regex. Self-test builds its own temp
fixture. Default CLI line format: `file:line:column text`.

## Untested

Untested until a logged standalone self-test pass: code in this
commit has not been executed here, so search/CSV/CLI and browser
rendering are unverified. Could not confirm: headless browser run
of `app/index.html` (JS RegExp syntax differs slightly from
Python re for advanced patterns; substring mode matches). Nothing
published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit;
publish remains for owner's Publish play.
