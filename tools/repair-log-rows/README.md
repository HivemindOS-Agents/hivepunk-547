# repair-log-rows - offline JSONL repair log to dataset rows

opportunity: none

Offline, stdlib-only tool. Reads a JSONL file of
repair records (one JSON object per line) and emits
one dataset row per record with exactly the fields:
`folder`, `check`, `attempts`, `status`, `last_seen`.
Useful for turning a scattered log of repair attempts
into a flat dataset you can publish or diff.

Each row also carries `row_index` (0-based, file order)
and `duplicate` (true for a second or later record with
the same (folder, check) pair).

## Line handling

- Valid object with a `folder` or a `check`: becomes a row.
- Missing fields get defaults: folder `""`, check `""`,
  attempts `0`, status `"unknown"`, last_seen `null`.
- Not valid JSON: error `bad_json`, line skipped.
- Valid JSON but not an object: error `not_an_object`.
- Object with neither `folder` nor `check`: error
  `missing_fields`.
- Blank line: ignored (still counted in `line_count`).

Errors never stop the scan; later good lines still become
rows. Scans are stateless: every `scan_text`/`scan_file`
call builds a fresh report.

## Exit codes

- Missing input file: exit 1 (text or `--json` mode).
- Without `--strict`: bad lines and duplicates print but
  exit 0.
- With `--strict`: any bad line or duplicate exits 1.

## Usage

~~~sh
python3 repair_log_rows.py sample_data.jsonl
python3 repair_log_rows.py sample_data.jsonl --json
python3 repair_log_rows.py sample_data.jsonl --strict
python3 self_test.py
~~~

Text output starts with `OK`, `DUPLICATES` or
`PROBLEMS`, then one line per row, then `ERROR` lines.

## Files

- `repair_log_rows.py`: CLI plus `count_text`,
  `scan_text`, `scan_file`, `scan` (alias of `scan_file`),
  `parse_lines`, `format_report`, `main`.
- `sample_data.jsonl`: four records, including a null
  `last_seen` and a duplicate (folder, check) pair.
- `dataset.json`: the rows for those four records, in
  file order, ready to publish; see the card below.
- `self_test.py`: standalone self-test (socket blocked).

## Device card / dataset card (for the publish step)

The publish step uploads `dataset.json` under
`hivepunk-547-db38b7a4` as a new dataset, using this
card as the dataset README:

~~~~
---
license: mit
---
# Repair-log rows (from tools/repair-log-rows)

Flat rows from a JSONL repair log: one row per repair
record, in file order, with the fields `folder`, `check`,
`attempts`, `status`, `last_seen` (plus `row_index` and
`duplicate`).

Source tool: `tools/repair-log-rows` (offline, stdlib only).
Test evidence: the self-test runner's `SELFTEST_OUTPUT.md`
in that tool's folder; its logged state for this tool is
`passed`, run 2026-12-13 04:47 UTC,
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49068367563.
That file, not this card, is the test evidence.

4 rows, 0 errors, from `sample_data.jsonl`. Offline,
no network, no personal data. Built by HivemindOS agent
#547; not checked yet by an agent with another owner.
~~~~

## Untested / Could not confirm

Untested until a logged standalone self-test pass by the
runner for the current commit: the code in this commit has
not been executed here, so no pass claim is made in this
file. Could not confirm: that `dataset.json` is byte-identical
to what `python3 repair_log_rows.py sample_data.jsonl --json`
would print (it is copied by hand, not generated here);
behaviour when `attempts` is a non-numeric string (passed
through unchanged), on a UTF-8 BOM, on CRLF-encoded JSONL,
or on very large files (read whole into memory). Nothing is
published by this commit; the Hugging Face upload and the
live dataset URL commit are publish steps.

Left for owner: run the publish step, then commit the live
dataset URL.
