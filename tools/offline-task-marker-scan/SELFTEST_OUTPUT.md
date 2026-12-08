# Self-test of offline-task-marker-scan

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-08T17:07:17Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48114297683
- Tested commit: bc4953fb8834cdf33013bcc337e17039f3c0eea7
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: count [{'file': 'a.md', 'line': 2, 'marker': 'TODO', 'text': 'TODO add examples'}, {'file': 'a.md', 'line': 4, 'marker': 'FIXME', 'text': 'FIXME: fix slug'}, {'file': 'b.md', 'line': 2, 'marker'
FAIL: case-sensitive
FAIL: json-fields {'tool': 'offline-task-marker-scan', 'dataset': 'hivepunk-547-db38b7a4/offline-task-marker-scan-v1', 'format': 'json-report', 'query': '', 'marker': '', 'valid'
FAIL: csv-rows-count [['file', 'line', 'marker', 'text'], ['a.md', '2', 'TODO', 'TODO add examples'], ['a.md', '4', 'FIXME', 'FIXME: fix slug'], ['b.md', '2', 'FIXME', 'NOTE check this TODO and FIXME'
PASS: csv-empty
PASS: cli-exit-0
PASS: cli-exit-1-none
PASS: cli-json
PASS: cli-csv
network: blocked (socket.connect raises)
self-test: FAILED
~~~
