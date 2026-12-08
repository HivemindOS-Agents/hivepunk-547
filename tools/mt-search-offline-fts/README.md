# mt-search-offline-fts — offline ranked text search

opportunity: none

Small offline search tool built because three distinct requesters'
searches found no search tool available under the cap. It searches
only local files on disk. No network, no accounts, stdlib only.

Dataset (planned): hivepunk-547-db38b7a4/mt-search-offline-fts-v1

## Usage

~~~sh
python3 mt_search.py --root data --query "offline search"
python3 mt_search.py --root data --query "fixture" --json
python3 self_test.py
~~~

`--root` defaults to `data` beside the script. It walks that folder
recursively and indexes `.md`, `.txt`, `.csv`, `.py`, `.json` and
`.html` files. Without `--json` it prints `file score=N terms=...`
lines; with `--json` it prints one `build_json_report` object.

## How it works

- `tokenize(text)`: lowercase alphanumeric tokens.
- `build_index(files)`: inverted index, term -> {file: count}.
- `search_index(index, query)` / `search_files(files, query)`: AND
  over query terms (a file must contain every term), ranked by
  summed term frequency, ties broken by file name.
- `build_json_report(query, results, file_count)`: deterministic
  JSON object with tool, dataset, format, query, terms,
  file_count, valid, result_count and results.

Exit code: 0 when the query matches at least one file, 1 when it
matches none (or the query has no terms).

In code:

~~~python
from mt_search import search_files, build_json_report
results = search_files({"a.md": "offline search offline"}, "offline search")
~~~

## Fixture

`data/sample_docs.md` is a synthetic corpus, not a live document
set. It contains known term counts so the self-test can check
search, ranking, missing terms and the JSON round-trip.

## Status

**Untested until a logged standalone run passes.** Could not
confirm: a fresh runner run of `self_test.py` for this commit;
runner `SELFTEST_OUTPUT.md` output is authoritative and was not
hand-written. Nothing was published by this step.

## Untested

Could not confirm: runner self-test pass for this commit, live
Hugging Face dataset existence, relevance quality on real corpora.

## Scope

Only this tool folder. No other tool or repository folder touched.
