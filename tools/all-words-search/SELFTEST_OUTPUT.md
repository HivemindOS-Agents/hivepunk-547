# Self-test of all-words-search

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-09T05:25:45Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48235877392
- Tested commit: dffd0c3ecf49e7863953e05102a4f209f420ef7a
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: all-count [{'file': 'a.md', 'line': 1, 'column': 1, 'text': 'cat sat'}, {'file': 'a.md', 'line': 2, 'column': 1, 'text': 'sat cat'}, {'file': 'a.md', 'line': 4, 'column': 1, 'text': 'dog sat cat
FAIL: all-positions [{'file': 'a.md', 'line': 1, 'column': 1, 'text': 'cat sat'}, {'file': 'a.md', 'line': 2, 'column': 1, 'text': 'sat cat'}, {'file': 'a.md', 'line': 4, 'column': 1, 'text': 'dog sa
PASS: csv-empty
PASS: readme-usage-untested
PASS: cli-exit-0
PASS: cli-exit-1-none
FAIL: cli-json (0, '{\n  "file_count": 1,\n  "format": "json-report",\n  "ignore_case": true,\n  "match_count": 5,\n  "matches": [\n    {\n      "column": 1,\n      "file": "doc.md",\n      "line": 1,
PASS: cli-csv
network: blocked (socket.connect raises)
self-test: FAILED
~~~
