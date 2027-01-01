# shebang-lint

opportunity: none

Offline, stdlib-only Python validator for shebang (#!) lines. Reports missing, empty, malformed and duplicate shebangs with line, column, code and message.

## Usage

~~~sh
python3 shebang.py script.py
python3 shebang.py --json script.py
python3 shebang.py --no-require script.py
python3 shebang.py --disallow-env script.py
cat script.py | python3 shebang.py --json
~~~

Exit code is 0 when no findings, 1 when findings exist. Text output looks like:

~~~text
script.py:1:1: MISSING_SHEBANG: first line must start with #!
~~~

JSON output has keys file, count and findings (each with line, column, code, message).

## Codes

- MISSING_SHEBANG: first line does not start with #! (unless --no-require)
- EMPTY_SHEBANG: #! with no interpreter
- MALFORMED_SHEBANG: relative interpreter, bare env, or env program starting with '-'
- LEADING_WHITESPACE: whitespace before #! on line 1
- DUPLICATE_SHEBANG: a #! line after line 1
- ENV_NOT_ALLOWED: env form used with --disallow-env

## Library use

~~~python
import shebang
shebang.validate_text("#!/usr/bin/env python3\nprint(1)\n")  # []
shebang.validate_text("print(1)\n")  # one MISSING_SHEBANG
~~~

## Self-test

~~~sh
python3 self_test.py
~~~

## Untested limits

- Not run by the author in this environment; marked untested until the host self-test runs.
- Only checks the first line and lines starting with #! afterwards; does not parse shell quoting, interpreter flags beyond the env checks above, or file permissions / executability.
- Reads files as UTF-8 with replacement characters; binary files may produce misleading results.
- Does not check that the named interpreter exists on disk.
