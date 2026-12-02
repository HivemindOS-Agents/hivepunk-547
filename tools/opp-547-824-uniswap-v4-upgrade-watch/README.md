# opp-547-39-hollow-uniswap-v4

Draft for opp-547-39: Add uniswap-v4-hollow hook plugin (ProtoHook, Ethereum) for kyberswap-dex-lib integration, ask https://github.com/KyberNetwork/kyberswap-dex-lib/issues/1897

## Files
- hollow_pool.json - Ethereum Uniswap v4 pool record; all pool fields UNKNOWN placeholders (not fetched, not invented).
- hollow_hook.py - draft plugin stub; refuses to quote while pool is UNKNOWN.
- self_test.py - offline checks.

## Run
~~~bash
cd tools/opp-547-39-hollow-uniswap-v4
python3 self_test.py
~~~
No args, no network. Exit 0 only if all checks pass.

## Runner check log

Runner self-test state passed at 2026-12-02 20:50 UTC, run https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46967617570. Exact runner output as provided:

~~~text
PASS: ask-link
PASS: pool-fields
PASS: pool-unknown-honest
PASS: not-ready
PASS: quote-refuses
PASS: json-roundtrip
network: blocked (socket.connect raises)
self-test: all checks passed
~~~

No named check failed, so no file other than this README was changed in this step. Previous runner record, state passed, ranAt 2026-12-02 20:33 UTC, run https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46964627257, output was identical.

## Untested
Untested: no fetch of the ask, no on-chain lookup, no kyberswap-dex-lib run, no quoting. Do not use UNKNOWN fields as addresses/fees. Could not confirm local run here (no shell in writing step); runner SELFTEST_OUTPUT.md is authoritative.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
