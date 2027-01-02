# Goal: markdown-thematic-break-lint

## Checkable goal
Provide a stdlib-only Python CLI that scans Markdown text for thematic breaks
(`---`, `***`, `___`, and spaced forms) and reports, with 1-based line numbers:

1. `mixed-markers` — a candidate break line using more than one marker character (`-`, `_`, `*`).
2. `inconsistent-spacing` — markers separated by non-uniform gaps, or by more than one space.
3. `too-few-markers` — a candidate break line with fewer than 3 markers.

Lines inside fenced code blocks are ignored. The tool is done when `self_test.py`
passes against its in-memory cases.

## Why
Thematic breaks are usually written by habit, so a file can mix `---`, `* * *`
and `--` unnoticed. A small, dependency-free checker makes that style visible
in review without a full Markdown linter.

## When done
- `markdown_thematic_break.py` exposes `lint_text(text)` and `main()` CLI.
- Valid breaks (`---`, `***`, `___`, `- - -`, `* * *`) produce no issues.
- Mixed, inconsistently spaced, and under-3 candidate lines are flagged.
- Fenced code content is skipped.
- `self_test.py` passes offline with in-memory cases only.

## Tasks
1. Implement candidate-line detection limited to lines containing only `-`, `_`, `*` and whitespace.
2. Implement the three checks and fenced-code tracking.
3. Add CLI argument handling and exit codes (0 clean, 1 issues found, 2 usage/IO error).
4. Write README with usage and untested limits.
5. Write `self_test.py` with in-memory cases only and verify it passes when run by the host.
