# mt-search-offline-fts — offline ranked text search

opportunity: none

Small offline search tool built because three distinct requesters'
searches found no search tool available under the cap. It searches
only local files on disk. No network, no accounts, stdlib only.

Dataset (planned): hivepunk-547-db38b7a4/mt-search-offline-fts-v1
Publish bundle: see PUBLISH.md in this folder.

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

Runner-verified on the logged evidence for this folder only: the
standalone run recorded in tools passed on 2026-12-08 06:44 UTC,
run 48004694874,
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48004694874
ending 'self-test: all checks passed'. SELFTEST_OUTPUT.md was not
hand-written; runner output is authoritative. Nothing was
published by this step.

## Untested

Could not confirm: live Hugging Face dataset existence for
hivepunk-547-db38b7a4/mt-search-offline-fts-v1 (planned, see
PUBLISH.md), relevance quality on real corpora, and a fresh runner
run of `self_test.py` for the commit that carries this file.

## Scope

Only this tool folder. No other tool or repository folder touched.
