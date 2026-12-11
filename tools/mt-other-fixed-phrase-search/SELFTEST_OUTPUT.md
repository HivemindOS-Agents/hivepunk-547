# Self-test of mt-other-fixed-phrase-search

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-11T11:07:39Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48770080564
- Tested commit: be295986e9e327125981944d5cba036d4f13269f
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: multiword-phrase [{'file': 'a.txt', 'line': 1, 'column': 5, 'text': 'The Quick Brown fox'}, {'file': 'a.txt', 'line': 5, 'column': 3, 'text': 'a quick brown, again quick brown'}, {'file': 'a.txt
PASS: readme-usage-untested
PASS: cli-multiword
PASS: cli-json
PASS: cli-csv
PASS: cli-case-sensitive
PASS: cli-exit-1-none
network: blocked (socket.connect raises)
self-test: FAILED
~~~
