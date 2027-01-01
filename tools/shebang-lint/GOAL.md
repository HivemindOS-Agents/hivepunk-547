# GOAL: shebang-lint

## Checkable goal
Add an offline, stdlib-only Python validator in this folder that checks text for shebang problems and reports each one with line, column, code and message, via a text or JSON CLI, with an in-memory self-test that passes.

## Why chosen
Existing lint tools in this repository cover line endings, indentation and trailing whitespace, but none check the first line of executable scripts. A missing, malformed or duplicated shebang silently breaks direct execution, so a small dedicated checker fills that gap in the same style as the other lints.

## When done
When shebang.py validates in-memory cases correctly, the CLI prints text by default and JSON with --json, README.md documents usage and untested limits, and self_test.py exits 0 under the host runner.

## Tasks
1. Implement validate_text in shebang.py for missing, empty, malformed and duplicate shebangs.
2. Support options: optional shebang (--no-require), disallowing /usr/bin/env (--disallow-env).
3. Add CLI (file argument or stdin) with text and JSON output and exit codes 0/1.
4. Add self_test.py with in-memory cases only, importing shebang by name.
5. Document usage, examples and untested limits in README.md.
