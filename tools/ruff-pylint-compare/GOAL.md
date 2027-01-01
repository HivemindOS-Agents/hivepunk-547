# GOAL: ruff-pylint-compare

## Checkable goal
Provide a stdlib-only Python CLI that emits a small, cited comparison dataset (CSV or JSON) for Ruff, Pylint, and Flake8 covering speed, checks, configuration, editor/CI use, and limits, with every row citing a source URL from the Ruff/Pylint research note.

## Why chosen
The 2027-01-01 Ruff and Pylint research note gathered six comparison sources but left them as prose. A machine-readable table makes that consensus reusable for choosing a linter in editor, pre-commit, and CI workflows without re-reading the note.

## When done
When `ruff_pylint_compare.py` runs offline, `self_test.py` passes under the host runner, and README.md states usage plus untested limits.

## Tasks
1. Emit rows for Ruff, Pylint, and Flake8 across speed, checks, config, editor/CI, and limits, each with a source URL.
2. Support `--format csv` and `--format json` via CLI, writing to stdout or `--output`.
3. Document usage and mark unverified performance claims and version-specific behaviour as untested.
4. Verify with an in-memory self-test importing the tool (no network, no files read).
