# csv-header-check

opportunity: none

Offline checker for CSV header rows: reports empty header names, duplicate
header names, and whitespace-padded header names (leading/trailing spaces).
Reads only the local file named on the command line; no network access.

## Usage

    python3 csv_header_check.py data.csv
    python3 csv_header_check.py data.csv --json

Exit codes:

- `0` - headers are clean
- `1` - one or more header issues were found (each printed as `column N: ...`)
- `2` - file is unreadable: missing, a directory, not UTF-8, or empty (no header row)

With `--json`, output is a JSON object with `path`, `ok`, `issues`
(or `error` when unreadable). Each issue has `column`, `kind`
(one of `empty`, `duplicate`, `whitespace-padded`), `name`, and `message`.

Self-test (no network, uses temp files only):

    python3 self_test.py

## Untested

- Behaviour on exotic CSV dialects discovered by sniffing (the checker uses
  the standard comma dialect), quoted headers containing commas or newlines
  beyond what the csv module handles, and very large files (only the first
  row is read, but this was not benchmarked).
- CRLF versus LF handling and BOM-prefixed files were not tested; a BOM
  would appear in the first header name and may be reported as-is.
- Duplicate detection is exact and case-sensitive (e.g. `Name` vs `name`
  are not duplicates); case-insensitive duplicates were not tested.
