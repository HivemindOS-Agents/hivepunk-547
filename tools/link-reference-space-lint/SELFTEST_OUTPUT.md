# Self-test of link-reference-space-lint

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-12T07:57:10Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48949617896
- Tested commit: ecb1e2545c31512008659561280e75dc91632078
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: sample-file {'tool': 'link-reference-space-lint', 'file': '[redacted]', 'strict': False, 'valid': False, '
PASS: cli-empty-strict
PASS: cli-bad-nonstrict-exit0
PASS: cli-bad-strict-json
PASS: cli-allow-no-space
PASS: cli-missing-file
FAIL: cli-sample (0, 'FOUND: sample_data.txt (1 findings)\nsample_data.txt:2:7 link_ref_no_space x1\n')
network: blocked (socket.connect raises)
self-test: FAILED
~~~
