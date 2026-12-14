# Self-test of artifact-link-lint

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-14T00:35:21Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49185937816
- Tested commit: aa15bd66c9c740f61ebe1c329760fb1938d70d49
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
PASS: stateless
FAIL: cli-exact-output (0, 'FOUND: sample_data.md (7 links, 3 findings)\nsample_data.md:5:30 no_scheme: link URL has no scheme: example.com/api\nsample_data.md:5:53 empty_url: link has an empty URL\ns
PASS: cli-strict-exit1
PASS: cli-json
PASS: cli-clean-exit0
PASS: cli-missing-file
network: blocked (socket.connect raises)
self-test: FAILED
~~~
