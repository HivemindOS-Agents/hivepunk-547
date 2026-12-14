# Self-test of final-newline-lint

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-14T02:26:12Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49198342084
- Tested commit: d94060837f93ff59764c1e12315db3f8aa47253c
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: fixture-finding-count
FAIL: fixture-kinds
FAIL: fixture-lines
FAIL: fixture-no-final-newline
stateless
FAIL: cli-exact-output (0, 'OK: sample_data.md (3 lines, 0 findings)\n0 findings\n', 'FOUND: sample_data.md (3 lines, 1 finding)\nsample_data.md:3:27 missing_final_newline: file does not end with a ne
FAIL: cli-strict-exit1 (0, 'OK: sample_data.md (3 lines, 0 findings)\n0 findings\n')
FAIL: cli-json (0, '{\n  "errors": [],\n  "file": "sample_data.md",\n  "finding_count": 0,\n  "findings": [],\n  "line_count": 3,\n  "link_count": 3,\n  "links": [],\n  "strict": false,\n  "tool": "fi
PASS: cli-clean-exit0
PASS: cli-missing-file
network: blocked (socket.connect raises)
self-test: FAILED
~~~
