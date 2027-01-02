# Goal: markdown-list-numbering-lint

## Checkable goal
A stdlib-only Python CLI, `markdown_list_numbering.py`, that checks Markdown
ordered lists for non-sequential numbering and reports, per finding:
file, line, code (`jump`, `duplicate`, or `reset`) and a message.
Exit code is 1 when any finding exists, 0 when clean, 2 on unreadable input.

## Why
Ordered lists that jump (1, 2, 4), repeat a number (1, 2, 2), or silently
reset (1, 2, 1) are usually editing mistakes. GitHub/CommonMark renderers
renumber them away, so the source drifts from what the author typed.
This linter surfaces the drift at check-in time.

## When done
- Sequential lists (including nested lists at deeper indents) pass clean.
- A jump, a duplicate and a reset each produce exactly one finding at the
  offending line, in a dedicated in-memory test.
- Lists separated by a top-level heading or a bullet list do not inherit
  numbering from the previous list.
- Ordered-looking lines inside fenced code blocks are ignored.
- `self_test.py` (in-memory cases only) passes.

## Tasks
1. Implement `markdown_list_numbering.py`: `check_text(text, source)` +
   argparse CLI over one or more files/stdin.
2. Handle nested indents, delimiter changes (`.` vs `)`), blank lines,
   list-ending lines and fenced code blocks.
3. Write `self_test.py` with in-memory cases for clean, jump, duplicate,
   reset, nested, separated and fenced cases.
4. Write `README.md` with usage, exit codes, output format and untested
   limits (see there).
