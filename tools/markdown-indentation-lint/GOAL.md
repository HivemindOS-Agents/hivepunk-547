# Goal: markdown-indentation-lint

## Checkable goal

Provide a small stdlib-only Python CLI that checks Markdown text for
indentation problems and reports them with file, line, column, code and
message, exiting non-zero when any problem is found.

## Why

Inconsistent indentation makes Markdown hard to review and can change
rendering. Tabs and mixed indentation are common drift in generated and
hand-edited documents. A tiny deterministic checker catches them without
requiring external packages.

## When done

- `markdown_indentation.py` implements `lint_text` and a CLI over files.
- Checks, outside fenced code blocks only:
  1. `tab-character` - any tab character on the line.
  2. `mixed-indentation` - leading whitespace mixing spaces and tabs.
  3. `indentation-width` - space-only leading indentation whose width
     is not a multiple of 4 spaces (non-blank lines only).
- Fenced code blocks (``` or ~~~ fences) are skipped entirely.
- `README.md` documents usage and untested limits.
- `self_test.py` passes with in-memory cases only.

## Tasks

1. Implement fence tracking and the three checks in
   `markdown_indentation.py`.
2. Add the CLI: file arguments, per-issue output, exit codes 0/1/2.
3. Write `README.md` with usage, output format and untested limits.
4. Write `self_test.py` covering clean text, each code, fenced-code
   skipping, and the CLI entry point via `lint_text`.
5. Verify with the host self-test runner.
