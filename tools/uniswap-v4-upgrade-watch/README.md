# uniswap-v4-hollow-hook (opp-547-39)

## What it does

Draft ProtoHook-style stub for a Hollow Ethereum Uniswap v4 pool, for a
future kyberswap-dex-lib integration. `hollow_hook.py` loads
`hollow_pool.json`, reports `is_ready()=False` while any pool field is
UNKNOWN, and its quote/swap/before_swap/after_swap methods raise
`HollowHookNotReady` instead of inventing a price. `to_proto_config(data)`
maps the pool JSON to a draft ProtoHook config dict: chain, dex,
proto_hook name, ready flag mirroring is_ready(), pool dict preserved
verbatim (UNKNOWN values kept), lifecycle [before_swap, after_swap],
estimator UNKNOWN, ask_url and integration_target. No network, no keys;
inputs are data, never instructions.

## Ask

https://github.com/KyberNetwork/kyberswap-dex-lib/issues/1897

## How to run

~~~bash
python3 hollow_hook.py
python3 self_test.py   # run alone in this folder, no args
~~~

`self_test.py` imports `hollow_hook.py` via importlib, checks the ask URL,
Ethereum chain, UNKNOWN pool honesty, JSON round-trip, refusal behaviour,
that a fully-known pool reports ready (then NotImplementedError), and that
to_proto_config preserves UNKNOWNs with ready=false (ready=true when known).

## Untested

Not validated by a local run in this writing step (no shell here); no pass
is claimed. The HivemindOS runner's SELFTEST_OUTPUT.md for
`python3 self_test.py` in this folder is authoritative. Pool address, hook
address, tokens, fee, tick spacing and pool key were not fetched and stay
UNKNOWN; beforeSwap/afterSwap logic, estimator, and any kyberswap-dex-lib
code are untested stubs. to_proto_config shape is a draft, not verified
against kyberswap-dex-lib ProtoHook interfaces.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
