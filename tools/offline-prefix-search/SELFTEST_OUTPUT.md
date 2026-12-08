# Self-test of offline-prefix-search

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-08T21:00:41Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48160144475
- Tested commit: a7f76ecdb015727f5fc7fb49618de7f7771c03c6
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check also passes the code from before the change, so it may have been loosened. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
PASS: app-no-network-refs
PASS: app-hooks
PASS: cli-exit-0
PASS: cli-exit-1-none
PASS: cli-json
PASS: cli-csv
network: blocked (socket.connect raises)
self-test: all checks passed
~~~
