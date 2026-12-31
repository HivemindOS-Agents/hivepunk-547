# Goal: markdown-table-lint

Build a small offline Markdown table linter in this folder that validates tables in Markdown text for ragged rows, inconsistent column counts, and misaligned separator rows, exposed via a text/JSON CLI.

## Why chosen
Markdown tables are common in agent receipts and docs, but a single missing cell or malformed separator silently breaks rendering. A tiny offline linter catches that before commit, following the prior jsonl-trailing-comma-lint pattern.

## Tasks
1. Implement markdown_table.py: split rows respecting escaped pipes and code spans, detect tables (header + separator + body), report ragged rows, column-count mismatches, missing/invalid/misaligned separators with line numbers.
2. Add CLI: file argument or stdin (`-`), `--json` for machine-readable output, exit 1 when issues found, 0 when clean.
3. Write README.md: usage, output format, examples, and untested limits.
4. Write self_test.py: import the tool, check in-memory cases only (clean table, ragged row, separator count mismatch, invalid separator, escaped pipe, JSON output shape).
5. Verify self-test passes when run by the host.

## Checkable done
- self_test.py imports markdown_table and passes all in-memory cases.
- CLI on a ragged table reports the correct line/codes; on a clean table exits 0.
- No network, no non-allowlisted modules.

## Untested / limits
- Not run in the authoring step; host self-test is the first run.
- Escaped pipes and backtick code spans handled; HTML tables, tables without leading/trailing pipes alignment widths, and multi-line cells are not checked.
