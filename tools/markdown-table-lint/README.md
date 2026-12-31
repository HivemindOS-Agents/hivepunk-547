# markdown-table-lint

opportunity: none

Offline linter for Markdown tables. Reports ragged rows, inconsistent column counts, and missing/invalid/misaligned separator rows with line numbers.

## Usage

```
python markdown_table.py FILE.md
python markdown_table.py FILE.md --json
cat FILE.md | python markdown_table.py -
```

Exit code 0 when clean, 1 when issues are found.

Text output: `LINE:CODE:MESSAGE` per issue, `ok` when clean.
JSON output: `{"source": ..., "ok": bool, "issues": [{"line": int, "code": str, "message": str, "expected": int, "actual": int}]}` where expected/actual are present for count mismatches.

Codes: `ragged-row`, `separator-count`, `missing-separator`, `invalid-separator`.

## Example

Clean:

```
| a | b |
|---|---|
| 1 | 2 |
```

Ragged (row 3 has 1 cell, expected 2):

```
| a | b |
|---|---|
| 1 |
```

Separator count mismatch: header 2 columns, separator 3 cells -> `separator-count`.

Escaped pipes `\|` and pipes inside backtick code spans do not split cells.

## Self-test

```
python self_test.py
```

Imports the tool and checks in-memory cases only; no files are read.

## Untested limits

Written but not run in the authoring step - host self-test is the first run, so treat as untested until it passes.

Not checked: HTML tables, tables with no leading/trailing pipe on some rows beyond column counting, multi-line / wrapped cells, alignment-colon semantics beyond separator validity, and visual dash-width alignment (Markdown does not require separator dashes to match header width). Fenced code blocks containing pipe lines may be treated as tables if they form a header+separator pattern.
