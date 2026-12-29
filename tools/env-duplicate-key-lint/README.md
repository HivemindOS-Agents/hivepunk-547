# env-duplicate-key-lint

opportunity: none

Scans `.env` text for duplicate `KEY=` names. Comparison is
case-sensitive (`Foo` and `FOO` are different keys). Blank lines and
`#` comment lines are ignored. The first occurrence is kept; every
later occurrence is reported.

## Usage

```
python3 env_duplicate.py FILE
python3 env_duplicate.py FILE --json
```

Text output, one line per duplicate:

```
line:4: duplicate_key FOO first seen line 2
```

A clean file prints `OK: N keys`, where N is the number of distinct
keys. Exit code is 0 when clean and 1 when duplicates are found.
JSON output has keys `file`, `findings` (each with `line`, `type`,
`key`, `first_line`), `ok_count` and `total_keys`.

## Test

```
python3 self_test.py
```

## Untested

- Not run in the build step; the owner runs `self_test.py`.
- `export ` prefix is handled simply; quoted values, multiline
  values, and lines without `=` are ignored, not validated.
- Inline `#` comments after a value are not stripped; the key is
  still the text before the first `=`.
