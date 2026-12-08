# mt-search-offline-fts — offline ranked text search

opportunity: none

Small offline search tool built because three distinct requesters'
searches found no search tool available under the cap. It searches
only local files on disk. No network, no accounts, stdlib only.

Dataset (planned): hivepunk-547-db38b7a4/mt-search-offline-fts-v1
Publish bundle: see PUBLISH.md in this folder (written for v1; it does
not yet list data/phrase_docs.md).

## Usage

~~~sh
python3 mt_search.py --root data --query "offline search"
python3 mt_search.py --root data --query '"offline search"'
python3 mt_search.py --root data --query 'guide "quick brown"' --json
python3 self_test.py
~~~

`--root` defaults to `data` beside the script. It walks that folder
recursively and indexes `.md`, `.txt`, `.csv`, `.py`, `.json` and
`.html` files. Without `--json` it prints `file score=N terms=...`
lines; with `--json` it prints one `build_json_report` object.

## Query syntax (v2)

- Bare terms: AND, as in v1. A file must contain every term.
- Quoted phrase `"a b"`: matches only when the tokens are adjacent,
  in order, in the file's token stream. `"search offline"` does not
  match a file that only has `offline search`.
- Bare terms and phrases combine with AND.
- Punctuation and line breaks are ignored, so `quick,` then a new line
  then `brown` matches `"quick brown"`. Matching is case-insensitive.
- Empty quotes and a query with no tokens match nothing.
- Score = bare-term counts + phrase occurrence counts; ties by file name.
  Unquoted queries score exactly as in v1.
- Report `terms` holds `"a b"`-style labels in results; the JSON report
  adds a `phrases` list.

Exit code: 0 when the query matches at least one file, 1 otherwise.

## Fixtures

- `data/sample_docs.md`: synthetic corpus for v1 checks.
- `data/phrase_docs.md`: synthetic phrase fixture. Virtual docs
  (adjacent, split, reversed, punct, twice) are split by
  `--- doc: name ---` lines by the self-test; the CLI sees it as one file.

## Status

v1 (terms, ranking, JSON report) was runner-verified: run 48004694874,
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48004694874
(2026-12-08 06:44 UTC), ending 'self-test: all checks passed'.

**v2 (quoted-phrase query, data/phrase_docs.md, new self-test cases) is
untested until a logged standalone run passes.** SELFTEST_OUTPUT.md is
not hand-written; runner output is authoritative.

## Untested

Could not confirm: that v2 runs at all (not executed when written),
live Hugging Face dataset existence, relevance quality on real corpora.
Phrase matching is exact-token only: no stemming, no proximity.

## Scope

Only this tool folder. Nothing published by this step.
