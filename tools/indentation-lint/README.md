# indentation-lint

opportunity: none

Offline checker for three indentation problems in Python and plain text files.

## Checks

- `mixed-tabs-spaces`: leading whitespace contains both a tab and a space.
- `inconsistent-indent`: a space-indented line whose indent length is not a multiple of the expected width (default 4).
- `trailing-whitespace-indented`: an indented line with trailing spaces or tabs.

Every result is a dict with `file`, `line`, `code` and `message` keys, so in-memory results can be formatted without a `KeyError`.

## Usage

From this folder:

~~~
python3 indentation.py FILE [FILE ...]
python3 indentation.py --format json FILE
python3 indentation.py --width 2 FILE
~~~

Text output is `file:line: code message`, one per line. JSON output is a JSON array of the same dicts. Exit status is 1 when any issue is found, otherwise 0.

As a library:

~~~
import indentation
issues = indentation.validate_text("def f():\n\t x = 1\n")
print(indentation.format_text(issues))
print(indentation.format_json(issues))
~~~

## Untested limits

- Untested: the CLI itself (files on disk, exit status, argument errors) is not exercised by `self_test.py`, which uses in-memory cases only.
- Only the multiple-of-width rule is checked for space indentation; sudden depth jumps and tab-only indentation are not flagged.
- Files are read as UTF-8; other encodings may fail to decode.
- Blank lines containing only whitespace are not flagged for trailing whitespace.
