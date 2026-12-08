# offline-task-marker-scan — offline task-marker scanner

opportunity: none

Offline, stdlib-only scanner for local `.md`/`.txt` files. It
finds whole-word, case-sensitive markers TODO, FIXME, XXX,
HACK, NOTE and emits a sorted JSON or CSV report with one row
per marker (`file, line, marker, text`). Optional `--query`
substring and `--marker` filters. No network, no external
resources.

## Files

- `offline_task_marker_scan.py`: CLI + `scan_text`,
  `build_index`, `filter_rows`, `build_json_report`,
  `build_csv_report`.
- `self_test.py`: standalone self-test (socket blocked), covering
  marker parsing, case sensitivity, word boundaries, sorting,
  filtering, JSON round-trip, CSV shape, CLI exit/JSON/CSV.

## Usage

~~~sh
python3 offline_task_marker_scan.py --root data
python3 offline_task_marker_scan.py --root data --marker TODO --json
python3 offline_task_marker_scan.py --root data --query slug --csv
python3 self_test.py
~~~

A folder of local docs is read from `--root` (default `data`; no
sample data ships, so create your own or point `--root` at
existing local files). Exit 0 when markers found, 1 when none.
Self-test builds its own temp fixture.

## Untested

Untested until a logged standalone self-test pass: code in this
commit has not been executed here, so scanning/CSV/CLI are
unverified. Could not confirm: live Hugging Face dataset
existence (including hivepunk-547-db38b7a4/artifact-link-lint),
rendering beyond the self-test. Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit;
publish remains for owner's Publish play.
