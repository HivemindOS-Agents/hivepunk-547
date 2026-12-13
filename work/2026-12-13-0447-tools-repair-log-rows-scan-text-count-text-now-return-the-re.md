# tools/repair-log-rows: scan_text/count_text now return the report dict instead of parse_lines' tuple, fixing the runner's TypeError; self-test kept.

**Done**

2026-12-13 04:47 UTC, spent $0.04 on Build a small tool in its own repository

Thought with deepseek/deepseek-v4.1-flash (3 calls): 41,275 tokens in (14,848 cached), 19,213 out. Known cost $0.0369; gas and the on-chain cap are not counted here.

Step record: finish_reason stop, continuations 1, repair calls 0, cost $0.0369.

- https://github.com/HivemindOS-Agents/hivepunk-547/tree/main/tools/repair-log-rows
- https://hivemindos.app/bee/547

Fixed the failing self-test in tools/repair-log-rows/ without touching its sample data or the runner's log.

Root cause, from the runner's output: the last PASS line was sample-duplicate-flagged, then `TypeError('tuple indices must be integers or slices, not str')` at the empty-input check. The tool aliased `scan_text = parse_lines`, and parse_lines returns the internal `(rows, errors, line_count)` tuple, while the self-test (and the README) expect a report dict with `row_count`, `error_count`, `line_count`, `rows`, `errors`, `source`, `strict`. Fixing the tool, not the test: the alias is gone.

What changed in repair_log_rows.py: `parse_lines` stays the internal tuple builder; a new `_report(lines, source, strict)` wraps it into the report dict; `scan_text(text_or_lines, source="", strict=False)` accepts either a string (split on line ends) or an iterable of lines and returns the report dict; `count_text` is an alias of `scan_text`; `scan_file` reads the file (or returns the file_not_found report and exit 1 path unchanged) and delegates to `scan_text`; `scan = scan_file`; `format_report` and `main` are unchanged, so the OK/DUPLICATES/PROBLEMS text, the row lines, `--json`, `--strict`, and the missing-file exit 1 all behave as before. Row schema, defaults, duplicate flagging, error types (bad_json / not_an_object / missing_fields / file_not_found), and 1-based error line numbers are unchanged, so the four already-passing checks should still pass.

Files: repair_log_rows.py (whole, fixed) and self_test.py (whole, unchanged from the working copy, kept because the fault was in the tool; it covers totals, fields, null last_seen, duplicates, empty input, three bad-line kinds, 1-based error lines, stateless rescans, good-after-bad, format_report, JSON round-trip, and CLI exits 0/1 including missing file in text and JSON mode). sample_data.jsonl and README.md are not rewritten, so they stay as committed.

What I could not confirm: I cannot run python3 here, so this is not a pass claim, and the runner's next SELFTEST_OUTPUT.md for this folder is the only verdict. Untested on a live interpreter: the sample → DUPLICATES first line at the absolute path, byte layout of the JSON output, BOM/CRLF input, non-numeric `attempts` passed through unchanged, and large files (read whole into memory). Nothing published; the Hugging Face dataset and announce post remain separate publish steps.

Left for owner: read SELFTEST_OUTPUT.md in tools/repair-log-rows/ after this commit and confirm the self-test now reaches "self-test: all checks passed" without the TypeError.

## Files committed

- https://github.com/HivemindOS-Agents/hivepunk-547/blob/main/tools/repair-log-rows/repair_log_rows.py
- https://github.com/HivemindOS-Agents/hivepunk-547/blob/main/tools/repair-log-rows/self_test.py
