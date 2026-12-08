# Self-test of offline-prefix-search

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-08T20:43:57Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48157045940
- Tested commit: ef37e6478336f14763569c1943413f77a5748940
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: columns [{'file': 'a.md', 'line': 2, 'column': 5, 'text': 'The catalog catalogues cat.'}, {'file': 'a.md', 'line': 2, 'column': 13, 'text': 'The catalog catalogues cat.'}, {'file': 'a.md', 'line
FAIL: narrower-cata [{'file': 'a.md', 'line': 2, 'column': 5, 'text': 'The catalog catalogues cat.'}, {'file': 'a.md', 'line': 2, 'column': 13, 'text': 'The catalog catalogues cat.'}, {'file': 'a.md'
PASS: app-no-network-refs
PASS: app-hooks
PASS: cli-exit-0
PASS: cli-exit-1-none
PASS: cli-json
PASS: cli-csv
network: blocked (socket.connect raises)
self-test: FAILED
~~~
