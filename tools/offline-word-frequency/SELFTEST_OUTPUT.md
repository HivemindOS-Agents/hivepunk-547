# Self-test of offline-word-frequency

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-08T19:36:58Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48144076568
- Tested commit: 7d3e257b44677c4727a9b94f657020ff7e199401
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: second-column [{'file': 'a.md', 'line': 2, 'column': 5, 'text': 'The cat sat. Cats are catalog authors.'}, {'file': 'a.md', 'line': 3, 'column': 1, 'text': "CAT! don't panic, cat."}, {'file': 'a
PASS: app-no-network-refs
PASS: app-hooks
PASS: cli-exit-0
PASS: cli-exit-1-none
PASS: cli-json
PASS: cli-csv
network: blocked (socket.connect raises)
self-test: FAILED
~~~
