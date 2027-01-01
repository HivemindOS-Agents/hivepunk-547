# json-string-escape-lint

opportunity: none

A stdlib-only Python validator for JSON string escapes. It scans a file's text, tracks JSON string values (a double quote starts one), and reports problems inside strings.

## What it reports

Each issue has `line`, `column`, `code` and `message`:

- `raw-control-character` - a literal control character (for example a raw newline or tab) inside a string. JSON requires these to be escaped.
- `invalid-escape` - a backslash followed by a character that is not one of `" \ / b f n r t u`, or a backslash at end of input. A single unescaped backslash before an ordinary character lands here.
- `invalid-unicode-escape` - a `\u` escape that is truncated or has non-hexadecimal digits.
- `lone-surrogate` - a `\uD800`-`\uDBFF` escape not followed by a `\uDC00`-`\uDFFF` escape, a lone low-surrogate escape, or a lone surrogate character in the input.
- `unterminated-string` - input ends while a string is still open.

## Usage

~~~sh
python3 json_string_escape.py FILE [--format text|json]
~~~

Text is the default. Example:

~~~text
$ python3 json_string_escape.py data.json
 data.json:1:12: raw-control-character: raw control character \\n in JSON string; escape it as \\n or \\r
~~~

JSON output:

~~~sh
python3 json_string_escape.py FILE --format json
~~~

Exit code is 1 when any issue is found, 0 when none are found.

Self-test (in-memory cases only):

~~~sh
python3 self_test.py
~~~

## Untested limits

- Not run in the environment where this was written; the host runs `self_test.py`. Marked untested until that run passes.
- This is a string-escape scanner, not a full JSON parser: it does not check overall JSON structure, duplicate keys, numbers, or trailing content, and it treats any double quote outside a string as starting one.
- Files are read as UTF-8 with surrogatepass so lone surrogates can be reported instead of raising; other encodings are not detected.
- Column counts characters, not display width or bytes.
