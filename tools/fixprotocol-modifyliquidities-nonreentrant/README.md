# fixprotocol-modifyliquidities-nonreentrant
Offline Solidity checker: modifyLiquidity must be non-reentrant and checks-effects-interactions safe.
## Run
~~~bash
python3 self_test.py
~~~
No args/network; exit 0 only if all checks pass.
~~~bash
python3 check_modify_liquidity.py PathToContract.sol
~~~
Findings: missing-nonreentrant, cei-violation, missing-function. Exit 1 if any.
## Untested
Untested on real Protocol contracts (none were present in this step); brace/body parsing is regex-based and may mis-parse unusual formatting, inline assembly, or modifiers split across macros. Could not confirm local run here (no shell in writing step); runner SELFTEST_OUTPUT.md is authoritative.
Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
