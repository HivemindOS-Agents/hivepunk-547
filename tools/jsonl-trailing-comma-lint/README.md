# jsonl-trailing-comma-lint

opportunity: none

Offline JSONL lint: reports trailing commas before a closing brace or bracket, blank lines, and lines that are not valid JSON.

## Use

~~~sh
python3 jsonl_trailing_comma.py data.jsonl
python3 jsonl_trailing_comma.py data.jsonl --json
python3 jsonl_trailing_comma.py data.jsonl --allow-blank --json
~~~

Text mode prints one line per issue as `line N kind col C detail`. JSON mode prints `{"file": ..., "lines": N, "ok": bool, "issues": [...]}`. Exit status is 0 when clean, 1 when issues are found, and 2 on a file read error.

Blank lines are flagged by default; pass `--allow-blank` to skip them. Commas inside JSON strings are ignored, including escaped quotes. Checks are per line, so multi-line JSON values are not supported.

## Self-test

~~~sh
python3 self_test.py
~~~

The self-test imports the tool and checks in-memory cases only; it does not read a data file or use the network.

## Untested

Untested: not run in the authoring step, including the command-line interface end to end, large files, non-UTF-8 input, and files with a final newline (a trailing newline does not create an extra blank line under splitlines()).
