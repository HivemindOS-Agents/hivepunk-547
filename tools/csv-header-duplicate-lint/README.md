# csv-header-duplicate-lint

opportunity: none

Scans the first non-empty line of a CSV file for duplicate header names.
Comparison is trimmed and case-insensitive; empty headers are ignored.
Each duplicate after the first is reported with its 1-based column and
the column where the name was first seen.

## Usage

~~~sh
python3 csv_header_duplicate.py fixtures/sample.csv
python3 csv_header_duplicate.py fixtures/sample.csv --json
~~~

Text output example:

~~~
line:1 duplicate_header: 'name' at column 3 (first seen at column 2)
~~~

Clean files print an OK line with the number of non-empty headers checked:

~~~
OK: 0 duplicate headers (3 headers checked)
~~~

Exit code is 0 when clean and 1 when duplicates are found. With `--json`
the output is an object with `file`, `ok`, `count`, `duplicates` and
`findings` (each finding has `line`, `column`, `kind`, `header` and
`first_seen_column`).

Run the self-test (no arguments, no network):

~~~sh
python3 self_test.py
~~~

## Untested

- Quoted headers spanning multiple lines and headers on lines after leading blanks beyond simple non-empty detection.
- Non-comma delimiters, semicolon/TSV files, and files with a UTF-8 BOM.
- Invalid UTF-8, very large files, and CSV dialects other than the default comma dialect.
- Duplicate detection in data rows (only the header line is checked).
