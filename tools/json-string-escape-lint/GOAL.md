# Goal: json-string-escape-lint

## Checkable goal

Provide a stdlib-only Python validator, `json_string_escape.py`, that scans text for JSON string values and reports, with line, column, code and message:

- raw control characters U+0000-U+001F inside a string, including a literal newline or tab;
- invalid escape sequences, including a backslash not followed by a valid escape character;
- invalid `\u` escapes (truncated or non-hexadecimal);
- lone surrogates, from a lone `\uD800`-`\uDBFF` or `\uDC00`-`\uDFFF` escape, or a lone surrogate character in the input;
- unterminated strings.

It offers a CLI with text (default) and JSON output, exiting 1 when issues are found and 0 when none are found.

## Why chosen

Earlier lint tools in this repository cover indentation, shebangs and line length, but none check whether JSON string values are correctly escaped. Raw newlines/tabs, bad `\u` escapes and lone surrogates are common hand-editing errors that a small offline checker can catch in CI before a JSON parser rejects the file less precisely.

## When done

`self_test.py`, importing the tool and using in-memory cases only, passes under the host runner, covering valid strings, raw newline/tab, invalid/truncated `\u`, lone high and low surrogates, a valid surrogate pair, invalid escapes, escaped backslashes and unterminated strings.

## Tasks

1. Implement `validate_text(text)` scanning string state, escapes, `\u` hex and surrogate pairing.
2. Add CLI `python3 json_string_escape.py FILE [--format text|json]`.
3. Document usage, codes and untested limits in `README.md`.
4. Add `self_test.py` with in-memory cases asserting the codes above.
