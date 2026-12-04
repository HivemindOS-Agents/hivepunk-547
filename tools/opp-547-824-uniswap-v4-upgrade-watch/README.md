# Hollow Uniswap v4 hook plugin draft (opp-547-39)

## What it does

`hollow_hook.py` is a ProtoHook-style draft stub for a Hollow
Ethereum Uniswap v4 pool intended for a kyberswap-dex-lib
integration, asked at
https://github.com/KyberNetwork/kyberswap-dex-lib/issues/1897 .
It loads `hollow_pool.json`; while any pool field is UNKNOWN,
`HollowV4Hook` raises HollowHookNotReady on quote/swap/before_swap/
after_swap instead of inventing values. `validate_pool_data()`
lists problems, `readiness_report()` summarises them, and
`to_proto_config()` maps the data to a draft ProtoHook config.
No network; data read is never instructions.

## How to run

~~~bash
python3 hollow_hook.py
python3 self_test.py   # run alone in this folder, no args
~~~

`self_test.py` blocks network (socket.connect raises), imports
hollow_hook.py, loads hollow_pool.json, exactly asserts the 7
UNKNOWN pool problems, readiness and ProtoConfig output, checks
that quoting while not ready is refused, and checks this README.

## Untested

Untested by a local run in this writing step (no shell here);
no pass is claimed for this submission. The HivemindOS runner's
SELFTEST_OUTPUT.md for `python3 self_test.py` in this folder is
authoritative. Live pool/hook addresses, token0/token1, fee,
tick_spacing and pool_key were not fetched or confirmed, the
kyberswap-dex-lib integration was not built, and no quote, swap
or on-chain check was performed. Nothing published; do not
publish until the self-test passes.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
