# Self-test of opp-547-2002-artifact-link-lint

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-06T14:14:01Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47659562165
- Tested commit: a0d92bc2902a8220db1341b54fd6516c5d392c0d
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
PASS: cli-files
PASS: cli-files-relative-script-dir
PASS: cli-default
PASS: cli-json
PASS: readme-usage-untested
FAIL: artifacts-dataset ('# ARTIFACTS\n\nDataset: hivepunk-547-db38b7a4/opp-547-2002-artifact-link-lint-v1\nPlanned URL: https://huggingface.co/datas', ['empty-link-text:README.md:URL'])
network: blocked (socket.connect raises)
self-test: FAILED
~~~
