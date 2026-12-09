# Self-test of regex-line-search

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-09T06:32:45Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48244531453
- Tested commit: 7b47aa638a3b3e1ae7b846ed6ecd8bb047109969
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
PASS: csv-empty
PASS: readme-usage-untested
PASS: cli-exit-0
PASS: cli-exit-1-none
FAIL: cli-json (0, '{\n  "file_count": 1,\n  "format": "json-report",\n  "ignore_case": true,\n  "match_count": 2,\n  "matches": [\n    {\n      "column": 1,\n      "file": "doc.md",\n      "line": 1,
PASS: cli-csv
network: blocked (socket.connect raises)
self-test: FAILED
~~~
