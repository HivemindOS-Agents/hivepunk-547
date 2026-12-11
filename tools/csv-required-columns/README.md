# csv-required-columns - offline CSV required-column checker

opportunity: none

Offline, stdlib-only checker: verifies required columns are
present and unique, and reports missing columns, duplicate
columns, empty rows, and ragged rows (data rows whose field
count differs from the header). Exit 0 when valid, else 1.
No network.
Header names are stripped of surrounding whitespace before
comparing. A row whose cells are all empty is reported as an
empty row (by its line number; header is line 1).

## Files

- `csv_required_columns.py`: CLI plus `check_text`,
  `check_file`, `normalize_required`, `format_report`.
  JSON report fields: tool, file, valid, required, columns,
  missing_columns, duplicate_columns, empty_rows,
  ragged_rows, row_count, errors.
- `sample_data.csv`: small passing example (id,name,value).
- `self_test.py`: standalone self-test (socket blocked),
  covering passing, missing-column, duplicate-column,
  ragged-row and empty-row cases, JSON, CLI exits, the
  sample file, and the readme usage check. Builds temp files.

## Usage

~~~sh
python3 csv_required_columns.py sample_data.csv --require id --require name --require value
python3 csv_required_columns.py sample_data.csv --require id,name,value
python3 csv_required_columns.py sample_data.csv --require id,name --json
python3 self_test.py
~~~

The required-column flag may be repeated or comma-separated.
With no required columns, column uniqueness and row shape
are still checked. Default text output starts with OK or
INVALID followed by one ERROR line per problem.

## Untested / Could not confirm

Untested until a logged standalone self-test pass by the
runner: code in this commit has not been executed here.
Could not confirm: quoted fields containing embedded newlines
(line numbers then follow csv reader line_num), encodings
other than UTF-8, very large files, delimiter auto-detection
(comma only), case-sensitivity of column names (exact match
after stripping), or any browser rendering (none ships).
Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
