# Self-test of wildcard-text-search

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-08T22:22:41Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48175647882
- Tested commit: 0ccd40bd10c6a2ab6bee39aac06b53f66d4d691a
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: star-count [{'file': 'a.md', 'line': 3, 'column': 1, 'text': 'cat catalog'}, {'file': 'b.md', 'line': 1, 'column': 1, 'text': 'CATS and dogs'}]
FAIL: star-only
PASS: csv-empty
PASS: readme-usage-untested
PASS: cli-exit-0
PASS: cli-exit-1-none
PASS: cli-json
PASS: cli-csv
network: blocked (socket.connect raises)
self-test: FAILED
~~~
