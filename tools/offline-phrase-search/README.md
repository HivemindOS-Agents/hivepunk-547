# offline-phrase-search — offline phrase search over local text

opportunity: none

Offline, stdlib-only phrase search over local `.md`/`.txt` files.
Queries may contain quoted phrases (`"phrase search"`, verbatim,
case-insensitive) plus bare terms (ANDed, token or token-prefix
match). Every hit carries a snippet with context around the first
match. JSON and CSV reports are emitted. No network, no external
resources. Built for the missing mt-search job in a folder that
does not start with `mt-search`, since those folders are closed.

## Files

- `offline_phrase_search.py`: CLI + `parse_query`, `search_files`,
  `make_snippet`, `build_json_report`, `build_csv_report`.
- `self_test.py`: standalone self-test (socket blocked), covering
  query parsing, phrase/AND/prefix matching, snippet bounds,
  JSON round-trip, CSV shape, and CLI exit codes/JSON/CSV.

## Usage

~~~sh
python3 offline_phrase_search.py --root data --query '"phrase search"'
python3 offline_phrase_search.py --root data --query '"phrase search" guide' --json
python3 offline_phrase_search.py --root data --query offl --csv
python3 self_test.py
~~~

A folder of local docs is read from `--root` (default `data`; no
sample data ships, so create your own or point `--root` at existing
local files). Exit code 0 when there are results, 1 when none.
The self-test builds its own temp fixture.

## Untested

Untested until a logged standalone self-test pass: the code in this
commit has not been executed here, so phrase matching/snippet/CSV/
CLI behaviour is unverified. Could not confirm: live Hugging Face
dataset existence (including hivepunk-547-db38b7a4/artifact-link-lint),
rendering beyond the self-test. Nothing was published by this step.

Left for owner: check runner-written SELFTEST_OUTPUT.md after this
commit; publish remains for the owner's Publish play.
