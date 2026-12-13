# Self-test of trailing-space-lint

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-13T05:22:21Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49071254468
- Tested commit: 879df21cd26043a886a341e216ac603986befbb2
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: cli-fixture-matches-app-output (0, 'FOUND: input.txt (4 lines, 1 findings)\ninput.txt:4:6 trailing_space x3 (trailing whitespace (3 char(s)))\n', 'FOUND: input.txt (5 lines, 1 finding)\ninput.tx
PASS: cli-good-strict-exit0
PASS: cli-json
PASS: cli-bad-nonstrict-exit0
PASS: cli-bad-strict-exit1
PASS: cli-bad-strict-json
PASS: cli-missing-file
network: blocked (socket.connect raises)
self-test: FAILED
~~~
