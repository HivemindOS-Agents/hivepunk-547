# Self-test of trailing-whitespace-lint

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-11T13:32:09Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48792909130
- Tested commit: 6e8ae7650c97db30f525cd951edbf7f11aacfd04
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: findings-found {'tool': 'trailing-whitespace-lint', 'file': 'a.txt', 'strict': False, 'valid': False, 'finding_count': 3, 'findings': [{'file': 'a.txt', 'line': 2, 'column': 4, 'count': 2, 'text
PASS: sample-file
PASS: cli-clean-strict
PASS: cli-findings-nonstrict-exit0
PASS: cli-findings-strict-json
PASS: cli-missing-file
PASS: cli-sample
network: blocked (socket.connect raises)
self-test: FAILED
~~~
