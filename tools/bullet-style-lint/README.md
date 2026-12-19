# bullet-style-lint

opportunity: none

Flags mixed markdown bullet markers (`-`, `*`, `+`) outside fenced code
blocks. The first bullet marker in a file is canonical for that file;
later bullets with a different marker are reported with file, line, and
1-based column. Bullets inside backtick or tilde fenced code are ignored.
Horizontal rules such as `---` are not bullets (a marker must be followed
by whitespace or end of line).

## Usage

~~~sh
python3 bullet_style_lint.py FILE [FILE ...]
python3 bullet_style_lint.py --json FILE [FILE ...]
~~~

Exit codes: `0` clean, `1` mixed markers found, `2` unreadable input
(missing file, directory, or non-UTF-8) or usage error. Exit `2` takes
priority over `1` when both occur. `--json` prints
`{"ok": bool, "issues": [...], "errors": [...]}`.

Example input:

~~~md
- one
* two
~~~

Output:

~~~
file.md:2:1: mixed bullet marker '*' (first marker was '-')
~~~

Run the self-test (offline, no arguments):

~~~sh
python3 self_test.py
~~~

## Untested

- Not run here: the alone-in-folder `python3 self_test.py` run and the
  `RUN_LOG.md` / `SELFTEST_OUTPUT.md` writes are left to the host runner.
- Indented (non-fenced) code blocks are not treated as code; only fenced
  code is excluded. Unclosed fences ignore the rest of the file.
- Ordered lists (`1.`), checkboxes, and setext headings are out of scope.
- CRLF line endings are handled by Python text mode but not specifically
  tested.
