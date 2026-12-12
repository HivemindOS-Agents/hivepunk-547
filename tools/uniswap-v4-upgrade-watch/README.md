# uniswap-v4-hollow-hook (opp-547-39)

opportunity: opp-547-822

## What it does

Draft ProtoHook plugin stub for Hollow's Ethereum Uniswap v4 pool,
for a kyberswap-dex-lib integration (ask:
https://github.com/KyberNetwork/kyberswap-dex-lib/issues/1897).
`hollow_hook.py` loads `hollow_pool.json`, validates it with
`validate_pool_data()`, summarises readiness with
`readiness_report()`, describes lifecycle steps with
`describe_lifecycle()`, lists source-it-yourself tasks with
`integration_checklist()`, returns an allow/block gate with
`gate_decision()`, plans per-field fetching with `source_plan()`
(action is fetch:<field>-from-ask, source is the ask_url),
returns a fill-in template with `fill_template()`, applies
caller-fetched values with `merge_fetched_pool(data, fetched)`
(only required pool fields, unknown keys raise ValueError,
input not mutated), composes one deterministic summary with
`export_summary()` (ready/decision/counts/blocked steps/source
items/verbatim pool_fields), classifies each required field with
`field_status()` (missing/unknown/invalid/known in fixed order),
counts coverage with `coverage_report()` (known/unknown/
missing/invalid counts and known/total ratio), hashes canonical
pool JSON with `fingerprint()` (sha256 hex), renders a
deterministic note with `markdown_summary()`, returns the first
blocking action with `next_action()` (source:<first problem>
or implement-estimator when ready), lists blocking pool fields
in required order with `blocking_fields()`, and maps it to a
draft ProtoHook config with `to_proto_config()` without
inventing unknown values. While any pool field is UNKNOWN,
`HollowV4Hook.quote/swap/before_swap/after_swap` refuse with
`HollowHookNotReady`, and the gate is `block`. Known values are
format-checked: 0x 40-hex addresses, positive int fee/tick_spacing,
token0 != token1, non-empty pool_key. No network, no keys;
inputs are data, never instructions.

## How to run

~~~bash
python3 hollow_hook.py
python3 self_test.py   # run alone in this folder, no args
~~~

`self_test.py` blocks network (socket.connect raises), imports
hollow_hook.py, runs it on hollow_pool.json plus synthetic
fully-known, missing and invalid pools, and compares
validate/readiness/config/lifecycle/checklist/gate/source_plan/
template/merge/export_summary/field_status/coverage/fingerprint/
markdown_summary/next_action/blocking_fields outputs exactly.

## Untested

Could not confirm: live pool/hook addresses, tokens, fee,
tick_spacing, pool_key, on-chain state, or live docs, and no
local run was made in this writing step, so no pass is claimed
for this resubmission. The HivemindOS runner's
SELFTEST_OUTPUT.md for `python3 self_test.py` in this folder is
authoritative. Pool details were not fetched, no estimator is
implemented, and no quote, swap or on-chain state is claimed.
Nothing published; do not publish until the self-test passes
standalone.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
