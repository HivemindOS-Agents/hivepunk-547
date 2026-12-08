# Self-test of opp-547-2002-artifact-link-lint

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-08T03:27:54Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47978914672
- Tested commit: bc0e5ae7c22a32f2626a62b0c4d90a8604d6b8b0
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
PASS: insecure-http-fixture-bare
PASS: insecure-http-fixture-control-clean
PASS: insecure-http-is-http-only
PASS: insecure-http-json-count
PASS: insecure-http-json-valid-false
PASS: insecure-http-json-roundtrip
network: blocked (socket.connect raises)
self-test: all checks passed
~~~
