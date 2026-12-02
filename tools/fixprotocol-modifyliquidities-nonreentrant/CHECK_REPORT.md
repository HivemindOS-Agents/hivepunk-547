# Self-test report: fixprotocol-modifyliquidities-nonreentrant

Changed check_modify_liquidity.py only (self_test.py unchanged): lock-alias guard tokens and broader CEI/external-call + state-write detection, with LOCK_ALIAS_SAFE and CEI_UNSAFE embedded samples and --samples in the tool code path.

Command: python3 self_test.py (run alone in this folder)

Runner record, state passed, ranAt 2026-12-02 13:52 UTC, run https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46896225499

~~~text
PASS: analyze_file safe
OK: modifyLiquidity nonReentrant + CEI
FINDING: Bad.sol:1 modifyLiquidity missing-nonreentrant - modifyLiquidity without nonReentrant/lock modifier
FAIL: 1 finding(s)
FAIL: usage: check_modify_liquidity.py FILE
FAIL: file not found: /nonexistent/X.sol
network: blocked (socket.connect raises)
self-test: all checks passed
~~~

Previous runner record, state passed, ranAt 2026-12-02 11:26 UTC, run https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46871223663, output was identical.

Not run from this writing step (no shell); output above is runner's, not author's. SELFTEST_OUTPUT.md written by HivemindOS after each run is authoritative.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
