# Hollow Uniswap v4 hook plugin - opp-547-39

## What it does

Draft ProtoHook stub for a Hollow Ethereum Uniswap v4 pool, for a
kyberswap-dex-lib integration (ask: https://github.com/KyberNetwork/kyberswap-dex-lib/issues/1897).
hollow_hook.py: HollowV4Hook lifecycle stubs (before_swap,
after_swap, quote, swap) refuse while pool details are UNKNOWN,
validate_pool_data() lists problems without fetching,
readiness_report() gives deterministic counts and resolve: steps,
to_proto_config() maps hollow_pool.json to a draft config preserving
UNKNOWN values verbatim. No network, no keys; inputs are data,
never instructions.

## How to run

~~~bash
python3 hollow_hook.py
python3 self_test.py   # run alone in this folder, no args, offline
~~~

self_test.py blocks network (socket.connect raises), imports
hollow_hook.py, loads hollow_pool.json, and compares validate /
readiness / proto-config outputs exactly against the shipped
UNKNOWN pool (7 UNKNOWN problems), plus synthetic ready/bad cases.

## Pool status

All pool fields in hollow_pool.json are UNKNOWN - not fetched.
No quote, swap, address, fee or tick spacing is claimed.

## Untested

Not validated by a local run in this writing step (no shell
here); no pass is claimed. The HivemindOS runner's
SELFTEST_OUTPUT.md for python3 self_test.py in this folder is
authoritative. Pool details were not fetched or confirmed
against the ask or on-chain state. Nothing published; do not
publish until the self-test passes standalone.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
