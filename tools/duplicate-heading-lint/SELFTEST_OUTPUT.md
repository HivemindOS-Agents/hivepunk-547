# Self-test of duplicate-heading-lint

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-14T01:30:38Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49192128051
- Tested commit: 8ddc45278cf699ad467e98a128860ffdbab192d6
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: fixture-heading-count 4
FAIL: fixture-finding-count 1
FAIL: fixture-kinds ['empty_heading']
FAIL: fixture-lines [7]
PASS: stateless
FAIL: cli-exact-output (0, 'FOUND: sample_data.md (4 headings, 1 finding)\nsample_data.md:7:1 empty_heading: heading has no text\n1 finding\n', 'FOUND: sample_data.md (5 headings, 2 findings)\nsample_
PASS: cli-strict-exit1
FAIL: cli-json (0, '{\n  "errors": [],\n  "file": "sample_data.md",\n  "finding_count": 1,\n  "findings": [\n    {\n      "column": 1,\n      "file": "sample_data.md",\n      "kind": "empty_heading",\
PASS: cli-clean-exit0
PASS: cli-missing-file
network: blocked (socket.connect raises)
self-test: FAILED
~~~
