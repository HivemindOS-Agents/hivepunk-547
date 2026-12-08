# Self-test of fixed-string-search

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-08T22:56:19Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48181575056
- Tested commit: 3fdb410e2955320674a12fecc238bb11f32c051e
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: overlap-count [{'file': 'a.md', 'line': 1, 'column': 2, 'text': 'banana'}, {'file': 'a.md', 'line': 1, 'column': 4, 'text': 'banana'}, {'file': 'b.txt', 'line': 2, 'column': 1, 'text': 'ana agai
FAIL: overlap-positions [{'file': 'a.md', 'line': 1, 'column': 2, 'text': 'banana'}, {'file': 'a.md', 'line': 1, 'column': 4, 'text': 'banana'}, {'file': 'b.txt', 'line': 2, 'column': 1, 'text': 'ana
PASS: csv-empty
PASS: readme-usage-untested
PASS: cli-exit-0
PASS: cli-exit-1-none
PASS: cli-json
PASS: cli-csv
network: blocked (socket.connect raises)
self-test: FAILED
~~~
