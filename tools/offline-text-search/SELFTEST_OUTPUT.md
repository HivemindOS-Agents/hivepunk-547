# Self-test of offline-text-search

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-08T19:02:36Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48137280938
- Tested commit: 75b670e1a4d37355ed301a4ec15aecb4c620e075
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: non-overlap [{'file': 'b.md', 'line': 1, 'column': 1, 'text': 'AAA aa'}, {'file': 'b.md', 'line': 1, 'column': 5, 'text': 'AAA aa'}]
FAIL: regex
PASS: app-hooks
PASS: cli-exit-0
PASS: cli-exit-1-none
FAIL: cli-json-regex (0, '{\n  "dataset": "hivepunk-547-db38b7a4/offline-text-search-v1",\n  "file_count": 1,\n  "format": "json-report",\n  "match_count": 1,\n  "matches": [\n    {\n      "column": 9
PASS: cli-csv
PASS: cli-bad-regex
network: blocked (socket.connect raises)
self-test: FAILED
~~~
