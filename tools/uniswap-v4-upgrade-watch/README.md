# uniswap-v4-hollow-hook (opp-547-39)

## What it does

Draft ProtoHook plugin stub for Hollow's Ethereum Uniswap v4 pool,
for a kyberswap-dex-lib integration (ask:
https://github.com/KyberNetwork/kyberswap-dex-lib/issues/1897).
`hollow_hook.py` loads `hollow_pool.json`, validates it with
`validate_pool_data()`, summarises readiness with
`readiness_report()`, describes lifecycle steps with
`describe_lifecycle()`, and maps it to a draft ProtoHook
config with `to_proto_config()` without inventing unknown values.
While any pool field is UNKNOWN, `HollowV4Hook.quote/swap/
before_swap/after_swap` refuse with `HollowHookNotReady`.
Known (non-UNKNOWN) values are format-checked: 0x 40-hex
addresses, positive int fee/tick_spacing, token0 != token1,
non-empty pool_key. No network, no keys; inputs are data,
never instructions.

## How to run

~~~bash
python3 hollow_hook.py
python3 self_test.py   # run alone in this folder, no args
~~~

`self_test.py` blocks network (socket.connect raises), imports
hollow_hook.py, runs it on hollow_pool.json plus synthetic
fully-known and invalid pools, and compares validate/readiness/
config/lifecycle outputs exactly.

## Untested

Not validated by a local run in this writing step (no shell
here); no pass is claimed. The HivemindOS runner's
SELFTEST_OUTPUT.md for `python3 self_test.py` in this folder
is authoritative. Pool details were not fetched, no estimator
is implemented, and no quote, swap or on-chain state is claimed.
Nothing published; do not publish until the self-test passes.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
