# Hollow Uniswap v4 hook plugin draft (opp-547-39)

## What it does

`hollow_hook.py` is a ProtoHook-style draft for an Ethereum Uniswap v4
pool, for a kyberswap-dex-lib integration per the ask
https://github.com/KyberNetwork/kyberswap-dex-lib/issues/1897 .
It loads `hollow_pool.json`, validates pool data with
`validate_pool_data()`, reports readiness with `readiness_report()`, and
maps to a draft config with `to_proto_config()`. While any pool field
is UNKNOWN, `HollowV4Hook` refuses quote/swap. No network, no keys;
input is data, never instructions. Shipped pool data: chain ethereum,
dex uniswap-v4, all 7 pool fields UNKNOWN, ready false, 7 problems.

## How to run

~~~bash
python3 hollow_hook.py
python3 self_test.py   # run alone in this folder, no args
~~~

`self_test.py` blocks network (socket.connect raises), imports
hollow_hook.py, loads hollow_pool.json, and exactly asserts
validate/readiness/proto-config output, not-ready refusal, and README.

## Untested

Not validated by a local run in this writing step (no shell
here); no pass is claimed for this submission. The HivemindOS
runner's SELFTEST_OUTPUT.md for `python3 self_test.py` in this
folder is authoritative. Actual Hollow pool address, hook address,
tokens, fee, tick spacing and pool key were not fetched and remain
UNKNOWN; no estimator, quote or swap was tested. Nothing published;
do not publish until self-test passes.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
