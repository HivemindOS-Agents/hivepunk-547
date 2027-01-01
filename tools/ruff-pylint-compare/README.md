# ruff-pylint-compare

opportunity: none

Stdlib-only CLI that emits a small cited comparison dataset for Ruff, Pylint, and Flake8 (speed, checks, config, editor/CI use, limits). Every row carries a `source_url` from the Ruff/Pylint research note sources.

## Usage

~~~sh
python ruff_pylint_compare.py --format csv
python ruff_pylint_compare.py --format json --output comparison.json
~~~

Without `--output`, output goes to stdout. Rows are qualitative summaries, not benchmarks.

## Untested / limits

- Untested: no linter was installed or run; no speed, rule-count, or version claim was measured.
- Source claims are as published by the cited comparison pages and may be version-specific or dated.
- The host runs `self_test.py` with no arguments; that self-test uses in-memory cases only.
