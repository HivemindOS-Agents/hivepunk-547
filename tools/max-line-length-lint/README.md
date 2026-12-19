# max-line-length-lint

opportunity: none

Flags lines longer than a configurable limit (default 80 characters),
ignoring fenced code blocks. Useful as a lightweight style check for
Markdown and plain-text files.

## Usage

~~~sh
python3 max_line_length_lint.py FILE...
python3 max_line_length_lint.py --max-len 100 FILE...
python3 max_line_length_lint.py --json FILE...
python3 self_test.py
~~~

- Lines inside fenced code blocks (backtick or tilde fences, including
  the fence lines themselves) are ignored.
- Line length is the character count excluding the trailing newline.
- Exit codes: `0` clean, `1` issues found, `2` unreadable file or
  usage error (unreadable takes precedence over issues).
- `--json` prints `{"ok", "limit", "files", "issues", "errors"}`;
  each issue has `file`, `line`, `column`, `length`, `limit`, `text`,
  `kind` (`"long_line"`).

## Untested

- Not tested on non-UTF-8 files (they are reported as unreadable).
- Tab width: length is raw character count, tabs are not expanded.
- Fence parsing is a simple toggle model; nested fences of the same
  character with a shorter closing fence are not treated as closing.
- Not tested on very large files or symlinks.
