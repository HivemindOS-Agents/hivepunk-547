# GOAL: markdown-blockquote-lint

## Checkable goal
A stdlib-only Python CLI in this folder lints Markdown blockquotes in a file and reports, with 1-based line numbers: (1) missing space after `>`, (2) inconsistent `>` markers within one contiguous blockquote block, and (3) empty blockquote lines. It exits 1 when findings exist and 0 when clean.

## Why
Blockquotes written inconsistently (`>text`, `> ` mixed with `>`, bare `>` separators) render inconsistently and are hard to review in diffs. A small offline checker catches them in the same style as the other Markdown linters in this repository, before commit.

## When done
- `markdown_blockquote.py` exposes `check_text(text)` returning findings and a CLI taking a Markdown file path.
- `self_test.py` passes in-memory cases for all three rules plus clean input and fenced-code skipping.
- `README.md` documents usage, rules, exit codes and untested limits.

## Tasks
1. Implement blockquote parsing: up to 3 leading spaces, one or more `>` markers, per-marker spacing, content and empty-line detection; skip fenced code blocks.
2. Implement the three checks and contiguous-block tracking for marker consistency against the block's first marker signature.
3. Add argparse CLI (`path:line: code: message` output, exit 1/0) and README with usage and untested limits.
4. Add `self_test.py` with in-memory cases only, importing the tool's functions and asserting codes and line numbers.
