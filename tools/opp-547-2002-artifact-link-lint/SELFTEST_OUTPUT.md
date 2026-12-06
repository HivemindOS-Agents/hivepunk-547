# Self-test of opp-547-2002-artifact-link-lint

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-06T00:37:15Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47588683060
- Tested commit: bda08797de025e95ddbf05569a20920cacf202f3
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
PASS: resolve-input-script-dir
PASS: cli-files
PASS: cli-files-relative-script-dir
PASS: cli-default
PASS: readme-usage-untested
PASS: artifacts-dataset
network: blocked (socket.connect raises)
self-test: all checks passed
~~~
