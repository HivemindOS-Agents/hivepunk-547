# bom-lint - offline UTF-8 BOM checker

opportunity: none

Offline, stdlib-only checker: reports a UTF-8
byte-order mark (three bytes EF BB BF) at the very
start of a file, with file, line 1, column 1, count 3
and kind utf8_bom. BOM bytes anywhere else in the file
are ignored. Empty files and files without a leading
BOM pass. No network.

Exit behaviour: a missing file exits 1. With the strict
flag, findings also exit 1; without it, findings are
printed but the exit code stays 0.

## Files

- `bom.py`: CLI plus `scan_bytes`, `scan_text`,
  `scan_file`, `format_report`. JSON report fields:
  tool, file, strict, valid, allow_bom, finding_count,
  findings (each: file, line, column, count, kind,
  allow_bom), errors (each: file, line, type, message).
- `sample_data.txt`: clean passing example without a BOM.
- `self_test.py`: standalone self-test (socket blocked),
  covering clean text, a leading BOM, the allow-bom flag,
  mid-file BOM bytes ignored, empty files, format output,
  JSON mode, CLI exits, the sample file, and the readme
  usage check.

## Usage

~~~sh
python3 bom.py sample_data.txt
python3 bom.py sample_data.txt --allow-bom
python3 bom.py sample_data.txt --strict
python3 bom.py sample_data.txt --json
python3 self_test.py
~~~

The allow-bom flag permits a leading UTF-8 BOM; without
it a leading BOM is reported once at line 1, column 1,
with count 3. Default text output starts with OK, FOUND
or PROBLEMS, then one line per finding, then one ERROR
line per error.

## Untested / Could not confirm

Untested until a logged standalone self-test pass by the
runner: code in this commit has not been executed here.
Could not confirm: UTF-16 or UTF-32 byte-order marks,
very large files, binary files beyond the leading bytes,
or any browser rendering (none ships). Nothing
published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
