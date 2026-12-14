# Self-test of final-newline-lint

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-14T03:21:12Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49204672611
- Tested commit: 8f399401b84533924f84c351e6c78e615b438571
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: fixture-finding-count
FAIL: fixture-kinds
FAIL: fixture-lines
FAIL: fixture-no-final-newline
tateless
FAIL: cli-exact-output (0, 'OK: sample_data.txt (3 lines, 0 findings)\n0 findings\n', 'FOUND: sample_data.txt (3 lines, 1 finding)\nsample_data.txt:3:27 missing_final_newline: file does not end with a
FAIL: cli-strict-exit1 (0, 'OK: sample_data.txt (3 lines, 0 findings)\n0 findings\n')
FAIL: cli-json (0, '{\n  "errors": [],\n  "file": "sample_data.txt",\n  "finding_count": 0,\n  "findings": [],\n  "line_count": 3,\n  "link_count": 3,\n  "links": [],\n  "strict": false,\n  "tool": "f
PASS: cli-clean-exit0
PASS: cli-missing-file
network: blocked (socket.connect raises)
self-test: FAILED
~~~
