# markdown-list-numbering-lint

opportunity: none

Stdlib-only Python CLI that checks Markdown ordered lists for
non-sequential numbering: jumps, duplicates and resets.

## Usage

```
python markdown_list_numbering.py FILE.md [FILE2.md ...]
python markdown_list_numbering.py - < FILE.md   # stdin
python markdown_list_numbering.py               # stdin
```

Output, one finding per line:

```
FILE.md:4: jump: expected 3, found 5
FILE.md:7: duplicate: number 2 repeats previous item
FILE.md:9: reset: number resets from 3 to 1
```

Exit codes: `0` clean, `1` findings, `2` unreadable input.

## What it checks

- Jump: `1, 2, 4` reports `expected 3, found 4` at the `4.` line.
- Duplicate: `1, 2, 2` reports the repeated number.
- Reset: `1, 2, 1` reports numbering going backwards.
- Nested lists are tracked independently by indent width.
- A delimiter change (`.` to `)`) or a shallower item starts a fresh list.
- Blank lines do not end a list; a top-level heading or plain text, or a
  bullet item at the same indent, ends the list.
- Lines inside fenced code blocks (``` or ~~~) are ignored.
- The first number of a list is never flagged (lists may start at 3).

## Tests

```
python self_test.py   # in-memory cases only, no files read
```

## Untested limits

- Not run against a real Markdown parser; CommonMark edge cases (setext
  headings, HTML blocks, indented code blocks, lists inside blockquotes,
  lazy continuation lines, tabs in odd positions) are approximated by
  indent-width heuristics and may false-positive or miss findings.
- No `--fix` mode; findings are report-only.
- Files are decoded as UTF-8 with replacement for bad bytes.
