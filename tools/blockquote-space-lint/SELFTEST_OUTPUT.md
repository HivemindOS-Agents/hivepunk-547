# Self-test of blockquote-space-lint

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-12T06:17:58Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48940764231
- Tested commit: f7eb73c12f82a6d1c755b6ef297c5a9b654f2a2d
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: sample-file {'tool': 'blockquote-space-lint', 'file': '[redacted]', 'strict': False, 'valid': False, 'allow_no
PASS: cli-empty-strict
PASS: cli-bad-nonstrict-exit0
PASS: cli-bad-strict-json
PASS: cli-allow-no-space
PASS: cli-missing-file
FAIL: cli-sample (0, 'FOUND: sample_data.txt (1 findings)\nsample_data.txt:3:2 blockquote_no_space x1\n')
network: blocked (socket.connect raises)
self-test: FAILED
~~~
