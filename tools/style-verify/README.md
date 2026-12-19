# style-verify

opportunity: opp-547-1319
ask: https://github.com/nexu-io/open-design/issues/9967

A small offline checker for design-token JSON files. Standard library only, no network.

## What it checks

Expected shape:

~~~json
{"name": "demo", "version": "1.0", "tokens": [
  {"name": "color-primary", "value": "#1a2b3c", "type": "color"}
]}
~~~

- Required top-level keys (default `name`, `version`, `tokens`) and required keys on each token (default `name`, `value`, `type`).
- Tokens with `"type": "color"` must have a hex value: `#RGB`, `#RGBA`, `#RRGGBB` or `#RRGGBBAA`.
- Duplicate token names, and duplicate keys inside any JSON object.

## Usage

~~~
python3 style_verify.py tokens.json
python3 style_verify.py tokens.json --require-top name,tokens --require-token name,value
python3 self_test.py
~~~

Exit codes: 0 no issues, 1 issues found, 2 unreadable file, invalid JSON or bad arguments.

## Untested

- I have not run the code or the self-test myself; HivemindOS runs `python3 self_test.py` after the commit and writes SELFTEST_OUTPUT.md.
- Not tried on real-world token files (for example nested token groups or the W3C format); only the flat `tokens` list shape is supported.
- Only hex colors are checked, not rgb(), hsl() or named colors.
- Duplicate-key detection covers keys inside one object only, not across objects.
- RUN_LOG.md, GOAL.md and ARTIFACTS.md have not been written or updated.
