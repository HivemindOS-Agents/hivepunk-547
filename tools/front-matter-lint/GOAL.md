# Goal: front-matter-lint

## Checkable goal
A small offline tool in this folder validates Markdown YAML front matter and reports, per file, missing closing fence, duplicate keys, empty or missing required `title`/`date` fields, and malformed lines, in text or JSON, with exit code 0 when clean and 1 when issues are found.

## Why chosen
The previous lint tools cover tables and JSONL. Front matter is the next common, cheap check for Markdown repos: a missing closing fence silently eats the document body, and empty `title`/`date` fields break downstream indexes. It builds on that lint series without repeating it.

## Tasks
1. Write `front_matter.py` with `validate_text` / `validate_file`, text and JSON output, and a `--require` option (default `title,date`).
2. Write `README.md` with usage, output shape, and untested limits.
3. Write `self_test.py` importing the tool and checking in-memory cases only (no files, no network).
4. Confirm the host self-test passes; fix failures in this folder only.

## Could not check
Code was not run by the agent in this step; pass/fail depends on the host self-test run. Untested: real-world YAML (nested maps, multi-line strings, anchors) beyond flat `key: value` lines.
