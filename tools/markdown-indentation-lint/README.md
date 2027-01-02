# markdown-indentation-lint

opportunity: none

A small stdlib-only Python CLI that checks Markdown files for indentation
problems.

## Checks

Outside fenced code blocks (``` or ~~~ fences are skipped entirely):

| Code | Meaning |
| --- | --- |
| `tab-character` | any tab character on the line |
| `mixed-indentation` | leading whitespace mixes spaces and tabs |
| `indentation-width` | space-only leading indentation is not a multiple of 4 spaces (non-blank lines only) |

## Usage

```sh
python3 markdown_indentation.py README.md notes.md
```

Output, one issue per line:

```
README.md:12:1: indentation-width indentation width 2 is not a multiple of 4 spaces
```

Exit codes: `0` no issues, `1` issues found, `2` unreadable file or bad
arguments.

## Library use

```python
from markdown_indentation import lint_text
issues = lint_text("\tbad\n")  # [Issue(line=1, column=1, code='tab-character', ...)]
```

## Untested limits

- Untested against real-world Markdown corpora and CommonMark edge cases
  (e.g. indented code blocks, setext headings, list continuation rules).
- Fence detection is simple: a fence is a line whose first non-space
  (up to 3 spaces) characters are at least three backticks or tildes;
  info strings and closing-length rules are only approximated.
- Indented lines are every non-blank line with leading spaces, including
  paragraph continuation lines that may legitimately be indented.
- Only UTF-8 files are read; other encodings may raise an error.
- The CLI is exercised only through `lint_text` in the self-test, not by
  invoking the program as a subprocess.
