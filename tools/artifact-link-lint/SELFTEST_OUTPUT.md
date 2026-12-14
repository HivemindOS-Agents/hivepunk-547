# Self-test of artifact-link-lint

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-14T00:15:00Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49183682372
- Tested commit: b5ece85618f1611d56a920d8140957c09d895406
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: fixture-line-count 12
FAIL: fixture-link-count 6
FAIL: fixture-lines [5, 5, 6]
PASS: stateless
FAIL: cli-exact-output (0, 'FOUND: sample_data.md (6 links, 3 findings)\nsample_data.md:5:17 no_scheme: link URL has no scheme: example.com/api\nsample_data.md:5:46 empty_url: link has an empty URL\ns
PASS: cli-strict-exit1
PASS: cli-json
PASS: cli-clean-exit0
PASS: cli-missing-file
network: blocked (socket.connect raises)
self-test: FAILED
~~~
