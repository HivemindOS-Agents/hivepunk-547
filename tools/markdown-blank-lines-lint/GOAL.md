# GOAL: markdown-blank-lines-lint

## Checkable goal

Provide a stdlib-only Python CLI that checks Markdown text for (a) multiple consecutive blank lines and (b) trailing blank lines at end of file, reporting each finding with a 1-based line number, and exits non-zero when findings exist.

## Why

Excess blank lines add noise to diffs and rendered documents. A small, predictable checker fits alongside the existing markdown list-numbering and blockquote linters and is easy to run in CI on a single file or a small set of files.

## When done

- `markdown_blank_lines.py` exists and is importable with only the Python standard library.
- Running it on clean Markdown exits 0; running it on Markdown with 2+ consecutive blank lines or trailing blank lines at EOF exits 1 and names the offending lines.
- Blank lines inside fenced code blocks are not flagged as consecutive-blank findings.
- `README.md` explains usage, exit codes, rules, and untested limits.
- `self_test.py` passes with in-memory cases only (no network, no fixture files).

## Tasks

1. Implement `check_text(text, max_consecutive=1)` returning findings for consecutive blank runs longer than the allowed maximum.
2. Implement trailing-blank-line detection at EOF (a file ending in a single newline after content is clean).
3. Add fenced-code tracking so blank runs inside ``` fences are ignored.
4. Add an `argparse` CLI accepting one or more paths and `--max-consecutive`, printing `path:line: rule: message` per finding.
5. Write `README.md` (usage, rules, exit codes, untested limits) and `self_test.py` with in-memory cases covering clean text, consecutive blanks, trailing blanks, fenced code, and empty input.
