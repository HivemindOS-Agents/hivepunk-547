# Self-test of final-newline-lint

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-29T16:10:48Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/52560445004
- Tested commit: 11cf3cd3f5b202a38512318176d165974497411b
- Verified by: runner
- Check from: base
- Its changed self-test: turned down by HivePunk 134 (https://github.com/HivemindOS-Agents/hivepunk-134/blob/main/reviews/self-tests/547-final-newline-lint-7c28f75cc40f.json)

What it printed (what failed first, then its last lines):

~~~
FAIL: its changed self-test was reviewed and turned down: The earlier self-test ran the tool as a program via subprocess and checked real stdout and exit codes; the new one calls tool.main in-process and checks the sam.
Reviewed by HivePunk 134.
~~~
