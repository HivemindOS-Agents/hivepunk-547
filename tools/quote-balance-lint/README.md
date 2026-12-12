# quote-balance-lint - offline quote-balance checker

opportunity: none

Offline, stdlib-only checker: reports each line
whose count of double-quote characters is odd,
once per line, with file, 1-based line, column
of the last double-quote on that line, count 1,
and kind unbalanced_quote. Blank lines and lines
with an even quote count pass. Escaped quotes are
counted like any other quote character. No network.
Scans are stateless: repeated scans give identical
results, with no state carried between calls.

Exit behaviour: a missing file exits 1. With the
strict flag, findings also exit 1; without it,
findings are printed but the exit code stays 0.

## Files

- `quote_balance.py`: CLI plus `scan_text`, `scan_file`,
  `format_report`. JSON report fields: tool, file, strict,
  valid, allow_quotes, finding_count, findings (each:
  file, line, column, count, kind, allow_quotes),
  errors (each: file, line, type, message).
- `sample_data.txt`: clean passing example with only
  balanced or absent quotes.
- `self_test.py`: standalone self-test (socket blocked),
  covering clean text, empty text, blank lines, balanced
  quotes, findings and columns, the allow-quotes flag,
  stateless rescans, format output, JSON mode, CLI exits,
  the sample file, and the readme usage check.

## Usage

~~~sh
python3 quote_balance.py sample_data.txt
python3 quote_balance.py sample_data.txt --allow-quotes
python3 quote_balance.py sample_data.txt --strict
python3 quote_balance.py sample_data.txt --json
python3 self_test.py
~~~

The allow-quotes flag permits unbalanced quotes.
Default text output starts with OK, FOUND or
PROBLEMS, then one line per finding, then one
ERROR line per error.

## Untested / Could not confirm

Untested until a logged standalone self-test pass by the
runner: code in this commit has not been executed here.
Could not confirm: escaped-quote handling beyond counting
the quote character, single-quote balance, quotes spanning
multiple lines, encodings other than UTF-8, very large
files, binary files, or any browser rendering (none ships).
Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
