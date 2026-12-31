# mixed-line-endings-lint

opportunity: none

Validate text files for mixed CRLF, LF and CR line endings.

## Usage

~~~text
python mixed_line_endings.py FILE...
python mixed_line_endings.py --allowed lf FILE...
python mixed_line_endings.py --allowed crlf --strict FILE...
python mixed_line_endings.py --json FILE...
~~~

- Exit code is 0 when every file is clean, 1 when any issue is found.
- Without `--allowed`, the first ending style in a file is expected and any
  different style is reported as `mixed-ending`.
- With `--allowed crlf|lf|cr`, any other style is reported as
  `wrong-ending`.
- With `--strict`, a non-empty file whose final line has no line ending is
  reported as `missing-final-ending`.
- `--json` prints a list of result objects with `file`, `ok`, `allowed`,
  `strict`, `counts` (`crlf`, `lf`, `cr`), `total_endings` and `issues`
  (each with `file`, `line`, `kind`, `detail`).

## Library use

~~~python
import mixed_line_endings
result = mixed_line_endings.validate_text("a\r\nb\n", allowed="crlf")
print(mixed_line_endings.format_text(result))
~~~

## Untested limits

- Not run in the authoring environment; the host self-test is the check.
- Files are decoded as UTF-8; invalid UTF-8 raises an exception.
- Binary files are not detected specially; a file is treated as empty when
  it contains no line endings.
- Embedded CR or LF characters inside quoted content are treated as endings.
