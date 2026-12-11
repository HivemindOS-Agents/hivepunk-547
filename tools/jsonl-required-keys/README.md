# jsonl-required-keys - offline JSONL required-key checker

opportunity: none

Offline, stdlib-only checker: verifies each non-empty line is
valid JSON, that required keys are present in each line's
object, and reports file/line errors for blank keys (empty or
whitespace-only) and duplicate keys. Blank lines are skipped.
Non-object JSON lines are reported when required keys are
checked. Exit 0 when valid, else 1. No network.

Duplicate keys are detected while parsing, before duplicate
loss, so a line such as {"id": 1, "id": 2} is reported.

## Files

- `jsonl_required_keys.py`: CLI plus `normalize_required`,
  `check_text`, `check_file`, `format_report`. JSON report
  fields: tool, file, valid, required, record_count,
  blank_line_count, invalid_json_lines, missing_key_lines,
  blank_key_lines, duplicate_key_lines, errors (each error:
  file, line, type, message, keys).
- `sample_data.jsonl`: small passing example (id, name, value).
- `self_test.py`: standalone self-test (socket blocked),
  covering passing, invalid-JSON, missing-key, blank-key,
  duplicate-key, non-object, blank-line, JSON and CLI cases,
  the sample file, and the readme usage check. Builds temp files.

## Usage

~~~sh
python3 jsonl_required_keys.py sample_data.jsonl --require id --require name --require value
python3 jsonl_required_keys.py sample_data.jsonl --require id,name,value
python3 jsonl_required_keys.py sample_data.jsonl --require id,name --json
python3 self_test.py
~~~

The required-key flag may be repeated or comma-separated.
With no required keys, JSON validity, object shape reporting,
and blank/duplicate keys are still checked. Default text
output starts with OK or INVALID followed by one ERROR line
per problem, prefixed with file and line.

## Untested / Could not confirm

Untested until a logged standalone self-test pass by the
runner: code in this commit has not been executed here.
Could not confirm: encodings other than UTF-8, very large
files, nested duplicate/blank keys beyond the parser hook
behaviour, dotted/nested required keys (keys are top-level
only), or any browser rendering (none ships).
Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
