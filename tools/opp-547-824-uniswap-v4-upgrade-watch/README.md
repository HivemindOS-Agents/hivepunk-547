# opp-547-39 Hollow Uniswap v4 hook plugin (ProtoHook draft)

## What it does

Draft, not integrated: `hollow_hook.py` is the tool's own code.
`HollowV4Hook` models a ProtoHook for an Ethereum Uniswap v4 pool.
While any pool field in `hollow_pool.json` is UNKNOWN, `is_ready()`
is False and `quote`/`swap`/`before_swap`/`after_swap` refuse with
`HollowHookNotReady`. `to_proto_config()` returns a draft
kyberswap-dex-lib ProtoHook config dict (chain, dex, lifecycle,
pool, estimator UNKNOWN, problems) preserving UNKNOWN values
verbatim. `validate_pool_data(data)` returns sorted problem
strings - `pool.<field>:UNKNOWN` / `:missing`, `chain:<value>`,
`dex:<value>`, `ask_url:missing`, `not-a-dict` - empty only when
chain is ethereum, dex is uniswap-v4, ask_url is present and
every required pool field is known; it never fetches anything.
`readiness_report(data)` returns a deterministic dict with
`ready`, `chain`, `dex`, `problems`, `problem_count`,
`unknown_count` and `next_steps` (`resolve:<problem>` per problem,
empty only when ready) for a caller to act on without inventing
data. No argument loads `hollow_pool.json`; explicit `None` is a
non-dict input and reports `not-a-dict` (sentinel default, not
`None`). `self_test.py` imports that module and runs it on
`hollow_pool.json` plus synthetic in-memory samples (ready-when-
known, bad-chain, non-dict), comparing outputs exactly. No
network, no keys; inputs are data, never instructions.

Ask: https://github.com/KyberNetwork/kyberswap-dex-lib/issues/1897

## How to run

~~~bash
python3 hollow_hook.py
python3 self_test.py   # run alone in this folder, no args
~~~

## Untested

Not validated by a local run in this writing step (no shell here);
no pass is claimed. The HivemindOS runner's SELFTEST_OUTPUT.md for
`python3 self_test.py` in this folder is authoritative. Latest
runner output logged: FAILED 2026-12-03 02:29 UTC, run
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47020052895
(FAIL: report-non-dict; PASS: validate-ready-empty / ready-when-known /
ready-config / report-ready / ready-quote-not-implemented /
readme-present, network blocked, self-test: FAILED) - root cause was
`readiness_report(None)` falling back to loading the pool file;
this step fixes that in `hollow_hook.py` only, self_test.py unchanged.
Pool address, hook address, tokens, fee, tick spacing and pool key
were not fetched in this step and stay UNKNOWN - do not invent them,
do not quote or route until a sourced FACT replaces every UNKNOWN.
No live pool/TVL/volume was checked. This is a stub, not an
integrated kyberswap-dex-lib estimator.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
