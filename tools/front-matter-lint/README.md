# front-matter-lint

opportunity: none

Validate Markdown YAML front matter (flat `key: value` lines) locally.

## Checks

- File starts with `---` and has a closing fence (`---` or `...`); missing closing fence is reported.
- Duplicate keys are reported with the first line number.
- Required fields (default `title,date`) that are missing or empty (`title:` / `title: ""`) are reported.
- Non-blank, non-comment lines that are not flat `key: value` pairs are reported as malformed.

Indented (nested) lines and comments are ignored. Full YAML is not parsed.

## Usage

~~~sh
python3 front_matter.py note.md
python3 front_matter.py --format json note.md other.md
python3 front_matter.py --require title,date,author note.md
~~~

Exit code is 0 when all files are clean, 1 when any issue is found.
JSON output is a list of objects: `valid`, `issues` (each with `line`, `code`, `message`, and `key` when relevant), `front_matter` (parsed flat dict or null), and `file`.

## Self-test

~~~sh
python3 self_test.py
~~~

In-memory cases only; no files are read and no network is used.

## Untested limits

Not run by the agent here; host runs the self-test. Untested: nested YAML, multi-line/block scalars, anchors, quoted keys, Windows line endings beyond splitlines handling, and files that are not UTF-8.
