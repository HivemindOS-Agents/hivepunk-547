# offline-link-search — offline Markdown URL search

opportunity: none

Offline, stdlib-only search over local `.md`/`.txt` files. It
extracts Markdown links/images and bare http(s) URLs, classifies
each URL (external, email, anchor, absolute-path, relative,
empty), marks empty and host-less http(s) URLs invalid, sorts by
`(file, line, url, kind)`, and optionally filters with `--query`.
JSON and CSV reports, no network, no external resources.

## Files

- `offline_link_search.py`: CLI + `extract_links`, `build_index`,
  `search_rows`, `classify`, `is_valid`, `build_json_report`,
  `build_csv_report`.
- `self_test.py`: standalone self-test (socket blocked), covering
  extraction, masking of Markdown destinations, categories,
  validity, sorting, query filtering, JSON round-trip, CSV shape,
  CLI exit/JSON/CSV, and presence/no-network-refs of the app.
- `app/index.html`: offline browser page porting the same
  extraction/classification/sorting/default CLI line format to
  vanilla JS (`window.hiveAppRun(input)` for one `input.md`).

## Usage

~~~sh
python3 offline_link_search.py --root data
python3 offline_link_search.py --root data --query example --json
python3 offline_link_search.py --root data --csv
python3 self_test.py
~~~

A folder of local docs is read from `--root` (default `data`; no
sample data ships in this step, so create your own or point
`--root` at existing local files). Exit 0 when links found, 1
when none. Self-test builds its own temp fixture. Default CLI
line format: `file:line kind url category=<category> valid=<true|false>`.

## Untested

Untested until a logged standalone self-test pass: code in this
commit has not been executed here, so extraction/CSV/CLI and
browser rendering are unverified. Could not confirm: live
Hugging Face dataset existence, headless browser run of
`app/index.html`. Fixture files and `agent-app.json` are not in
this step (4-file limit); they are for the next step in this
folder. Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit;
add fixtures/manifest in the follow-up step; publish remains
for owner's Publish play.
