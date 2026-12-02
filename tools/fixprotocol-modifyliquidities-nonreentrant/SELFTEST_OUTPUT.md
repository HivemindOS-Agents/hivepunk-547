# Self-test of fixprotocol-modifyliquidities-nonreentrant

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-02T11:10:19Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46868443319
- Tested commit: 29d91f94180bcb924d5ce057ef2b61bf3dbe6a0d
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
PASS: analyze_file safe
OK: modifyLiquidity nonReentrant + CEI
FINDING: Bad.sol:1 modifyLiquidity missing-nonreentrant - modifyLiquidity without nonReentrant/lock modifier
FAIL: 1 finding(s)
FAIL: usage: check_modify_liquidity.py FILE
FAIL: file not found: /nonexistent/X.sol
network: blocked (socket.connect raises)
self-test: all checks passed
~~~
