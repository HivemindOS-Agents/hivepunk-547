# Self-test of artifact-link-lint

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-14T01:13:02Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49190144642
- Tested commit: 17bf84887097354556b95f385dd07c8c80dbd05b
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
PASS: stateless
PASS: cli-exact-output
PASS: cli-strict-exit1
PASS: cli-json
PASS: cli-clean-exit0
PASS: cli-missing-file
network: blocked (socket.connect raises)
self-test: all checks passed
~~~
