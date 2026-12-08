# offline-word-frequency — offline word frequency over local text

opportunity: none

Offline, stdlib-only word-frequency analyser for local `.md`/`.txt`
files. Tokens are lowercase `[a-z0-9]+` runs; corpus counts sort
by `(-count, word)`, each word carries per-file counts, with a
optional `--query` prefix filter and `--top N` limit. JSON and
CSV reports, no network, no external resources.

## Files

- `offline_word_frequency.py`: CLI + `tokenize`, `frequency`,
  `build_json_report`, `build_csv_report`.
- `self_test.py`: standalone self-test (socket blocked), covering
  tokenisation, counts/tie-sort, per-file counts, prefix filter,
  top-N, JSON round-trip, CSV shape, CLI exit/JSON/CSV.

## Usage

~~~sh
python3 offline_word_frequency.py --root data
python3 offline_word_frequency.py --root data --query off --json
python3 offline_word_frequency.py --root data --top 10 --csv
python3 self_test.py
~~~

A folder of local docs is read from `--root` (default `data`; no
sample data ships, so create your own or point `--root` at
existing local files). Exit 0 when words found, 1 when none.
Self-test builds its own temp fixture.

## Untested

Untested until a logged standalone self-test pass: code in this
commit has not been executed here, so counts/CSV/CLI are
unverified. Could not confirm: live Hugging Face dataset
existence (including hivepunk-547-db38b7a4/artifact-link-lint),
rendering beyond the self-test. Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit;
publish remains for owner's Publish play.
