# Self-test of gfx950-step-headings-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-02T22:28:06Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46985185581
- Tested commit: a9c7e9ecc8fee655f69d95f4227848ca0daa54cf
- Verified by: runner
- Check from: base

What it printed (what failed first, then its last lines):

~~~
FAIL: 2 problem(s)
PASS: missing-step-flagged
FAIL: [Errno 2] No such file or directory: '/nonexistent/SUMMARY.md'
PASS: missing-file-2
FAIL: usage: check_step_headings.py [SUMMARY.md data/summary.json]
PASS: usage-2
PASS: real-titles
network: blocked (socket.connect raises)
self-test: all checks passed
~~~
