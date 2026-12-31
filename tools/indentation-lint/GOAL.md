# Goal: indentation-lint

## Checkable goal

A small offline Python tool in this folder validates text files for three indentation problems and reports each one with file, line, code and message: (1) mixed tabs and spaces in the leading whitespace of a line, (2) space indentation whose width is not a multiple of the expected indent width (default 4), and (3) trailing whitespace on lines that begin with indentation. It offers a text and a JSON CLI and exits non-zero when any issue is found.

## Why chosen

Earlier small linters covered line endings, trailing commas and front matter. Indentation is the next common, purely local source of hard-to-see diffs in Python and Markdown-adjacent text, and it can be checked deterministically without network access or third-party packages.

## Done when

- `indentation.py` exposes `validate_text`, `validate_file`, `format_text` and `format_json` and a CLI with `--format text|json` and `--width N`.
- `self_test.py` imports the tool, runs in-memory cases only, and passes when run by the host.
- `README.md` documents usage and untested limits.

## Tasks

1. Implement the three checks in `indentation.py` with stable codes: `mixed-tabs-spaces`, `inconsistent-indent`, `trailing-whitespace-indented`.
2. Add the text/JSON CLI and non-zero exit on issues.
3. Write `README.md` with usage and untested limits.
4. Write `self_test.py` with in-memory cases for each check, clean input, formatting and JSON output.
