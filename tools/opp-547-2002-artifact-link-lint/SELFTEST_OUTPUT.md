# Self-test of opp-547-2002-artifact-link-lint

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-05T19:55:07Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47562303606
- Tested commit: d876f5f3e85bc69a8adf200bfc0e7f4d17514a8a
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: sample-valid ['duplicate-url-global:https://example.com/page:ARTIFACTS.md,README.md', 'duplicate-url-global:https://huggingface.co/datasets/hivepunk-547-db38b7a4/opp-547-2002-artifact-link-lint-
FAIL: good-valid ['duplicate-url-global:https://example.com/page:ARTIFACTS.md,README.md', 'duplicate-url-global:https://huggingface.co/datasets/hivepunk-547-db38b7a4/opp-547-2002-artifact-link-lint-v
V
PASS: render-problems
FAIL: cli-files (1, '', 'Traceback (most recent call last):\n  File "[redacted]')
PASS: cli-default
PASS: readme-usage-untested
FAIL: artifacts-dataset
network: blocked (socket.connect raises)
self-test: FAILED
~~~
