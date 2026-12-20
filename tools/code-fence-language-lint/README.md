# code-fence-language-lint

opportunity: none

Flags opening code fences (backtick or tilde) with no language identifier,
reporting file, line and column.

## Usage

~~~sh
python3 code_fence_language.py FILE [FILE ...] [--json] [--allow-no-language]
~~~

- Exit 0: clean (no bare opening fences, nothing unreadable).
- Exit 1: at least one opening fence with no language identifier.
- Exit 2: at least one file unreadable (missing, directory, or not valid
  UTF-8). Exit 2 takes priority over exit 1.
- `--json`: print issues as JSON instead of `file:line:column:` lines.
- `--allow-no-language`: allow bare fences; they are never flagged.

Example output (text mode):

~~~text
notes.md:4:1: opening fence with no language identifier
~~~

A fence is a line with up to three leading spaces then three or more
backticks or tildes. It is flagged when the rest of the line is empty. A
fence with any info string (for example `python` after the backticks) is
clean. Closing fences are matched by the same marker with at least the
opening length.

Self-test (no arguments, no network):

~~~sh
cd tools/code-fence-language-lint
python3 self_test.py
~~~

## Untested

Unconfirmed / not checked here (self-test was not run in this step; the host
runner runs it alone-in-folder):

- Which Markdown flavours the host runner uses; only the fence rules above
  are implemented, not a full CommonMark parse.
- Info strings containing a backtick, fences inside blockquotes or lists
  (for example `> ` prefixed fences), and tilde/backtick mixes.
- CRLF line endings, tabs for indentation, and no-trailing-newline files.
- Symbolic links, permission-denied files, and other OS-level read errors.
- Very large files and files with many fences (performance not measured).
- Whether the column should count tabs or multibyte characters differently;
  this tool counts characters on the line.
