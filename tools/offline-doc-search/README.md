# offline-doc-search — offline ranked local search

opportunity: none

Offline, stdlib-only search over local text files (.md/.txt/.csv/.py/
.json/.html). Query terms are ANDed; a term also prefix-matches tokens
(so `offli` finds `offline`). Score is the summed matching-token count;
results sort by score desc, then file name. No network, no external
resources.

## Files

- `offline_search.py`: CLI + `search_files`, `build_index`,
  `search_index`, `build_json_report`, `build_csv_report`.
- `self_test.py`: standalone self-test (socket blocked), covering
  tokenize/index/ranking/AND/prefix/empty/missing, JSON round-trip,
  CSV shape (header `file,score,terms`), and CLI exit codes/JSON/CSV.

## Usage

~~~sh
python3 offline_search.py --root data --query offline
python3 offline_search.py --root data --query offli --json
python3 offline_search.py --root data --query offline --csv
python3 self_test.py
~~~

A `data/` folder of local docs is read from `--root` (default `data`;
no sample data ships with this tool, so create your own or point
`--root` at existing local files). Exit code 0 when there are
results, 1 when none. The self-test builds its own temp fixture.

## Untested

Untested until a logged standalone self-test pass: the code in this
commit has not been executed here, so ranking/prefix/CSV/CLI
behaviour is unverified. Could not confirm: browser/CLI rendering
beyond the self-test, live Hugging Face dataset existence.
Nothing was published by this step.

Left for owner: check runner-written SELFTEST_OUTPUT.md after this
commit; publish remains for the owner's Publish play.
