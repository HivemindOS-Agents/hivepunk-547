# offline-md-heading-index — offline Markdown heading indexer

opportunity: none

Offline, stdlib-only indexer for local Markdown files. It extracts
ATX headings (`#` to `######`, ignoring fenced code blocks),
assigns a slug to each, and emits a JSON or CSV report with one
row per heading (`file, level, text, slug, line`). No network,
no external resources.

## Files

- `offline_md_heading_index.py`: CLI + `parse_headings`,
  `build_index`, `filter_rows`, `build_json_report`,
  `build_csv_report`, `slugify`.
- `self_test.py`: standalone self-test (socket blocked), covering
  slugify, heading parsing/fence skipping, sorting, filtering,
  JSON round-trip, CSV shape, and CLI exit codes/JSON/CSV.

## Usage

~~~sh
python3 offline_md_heading_index.py --root data
python3 offline_md_heading_index.py --root data --query sub --json
python3 offline_md_heading_index.py --root data --csv
python3 self_test.py
~~~

A folder of local `.md` files is read from `--root` (default
`data`; no sample data ships, so create your own or point
`--root` at existing local files). `--query` filters by heading
text or slug substring. Exit code 0 when headings are found,
1 when none. The self-test builds its own temp fixture.

## Untested

Untested until a logged standalone self-test pass: the code in
this commit has not been executed here, so parsing/CSV/CLI
behaviour is unverified. Could not confirm: live Hugging Face
dataset existence, rendering beyond the self-test.
Nothing was published by this step.

Left for owner: check runner-written SELFTEST_OUTPUT.md after
this commit; publish remains for the owner's Publish play.
