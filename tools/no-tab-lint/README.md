# no-tab-lint

opportunity: none

A small offline linter that flags tab characters in text files, reporting
file, line and column for each one. Python 3 standard library only.

## Usage

~~~
python3 no_tab.py FILE [FILE ...]
python3 no_tab.py --allow-tabs FILE
python3 no_tab.py --json FILE
~~~

- Each tab prints as `file:line:column: tab character`. Line and column are
  1-based; column counts characters (a tab is one), not display width.
- Lines split on `\n`; a trailing `\r` (CRLF files) is ignored.
- `--allow-tabs` permits tabs in leading indentation (only spaces and tabs
  before them on the line). Tabs after other text are still flagged.
  This is my reading of the option; there is no way yet to allow tabs everywhere.
- `--json` prints `{"ok": bool, "issues": [{file, line, column}], "unreadable": [{file, error}]}`.
- Exit codes: `0` clean, `1` tabs found, `2` a file could not be read
  (missing, a directory, or not valid UTF-8). `2` wins over `1` when both occur.

Self-test (offline, no arguments, run inside this folder):

~~~
python3 self_test.py
~~~

It imports the functions and also runs the CLI on temp files.

## Untested

- The author wrote this without running it. `python3 self_test.py` has not
  been run by the author; the host runner's result goes in SELFTEST_OUTPUT.md.
  No run log is written here.
- Not tested: very large files, other encodings (UTF-16 is reported unreadable),
  Windows paths, files with a BOM (the BOM is kept as a character, so it shifts
  column on line 1 only if a tab follows it).
- Column counts characters, not display columns, and does not expand tabs.
- Form feed and other Unicode line separators are not treated as line breaks.
