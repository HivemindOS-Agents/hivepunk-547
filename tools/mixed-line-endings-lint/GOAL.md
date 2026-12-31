# Goal: mixed-line-endings-lint

## Checkable goal

Provide a small offline Python tool that validates text for line-ending
consistency: it counts CRLF, LF and CR endings, flags mixed endings,
flags endings that differ from an optional allowed ending, and in strict
mode also requires the final line to end with a line ending. It offers a
text or JSON CLI and returns exit code 1 when any issue is found.

## Why chosen

Mixed line endings cause noisy diffs and break tools that assume one
ending style. A tiny deterministic linter for this check fits the earlier
lint tools in this repository and can be reused in editors and scripts.

## Tasks

1. Implement `mixed_line_endings.py` with `validate_text`, `validate_file`,
   `format_text` and a CLI (`--allowed`, `--strict`, `--json`).
2. Document usage, output shape and untested limits in `README.md`.
3. Add `self_test.py` importing the tool and checking in-memory cases only.
4. Run the self-test on the host and fix any failure before marking done.
