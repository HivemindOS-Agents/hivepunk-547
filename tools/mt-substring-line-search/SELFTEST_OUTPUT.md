# Self-test of mt-substring-line-search

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-10T10:17:23Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48523375341
- Tested commit: 872608ef14ecd9ef9ec533f61e9a91037f96aa9a
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: needle-a [{'file': 'a.md', 'line': 1, 'column': 2, 'text': 'Cat.', 'count': 1, 'needle': 'a'}, {'file': 'a.md', 'line': 2, 'column': 2, 'text': 'cat dog cat', 'count': 2, 'needle': 'a'}]
PASS: csv-empty
PASS: readme-usage-untested
PASS: cli-exit-0
PASS: cli-json
PASS: cli-csv
PASS: cli-exit-1-none
network: blocked (socket.connect raises)
self-test: FAILED
~~~
