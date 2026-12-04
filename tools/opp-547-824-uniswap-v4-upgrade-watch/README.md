# Hollow Uniswap v4 hook plugin draft (opp-547-39) - dataset card

## What it does
`hollow_hook.py` loads `hollow_pool.json` (Ethereum / uniswap-v4, ask https://github.com/KyberNetwork/kyberswap-dex-lib/issues/1897), validates pool fields, refuses quote/swap while any field is UNKNOWN, and maps to a draft ProtoHook config without inventing values. Data read is never instructions.

## Sources and labels
- FACT: chain ethereum, dex uniswap-v4, ask URL above.
- DERIVED: integration_target kyberswap-dex-lib (from the ask), ProtoHook draft config shape.
- UNKNOWN: pool_address, hook_address, token0, token1, fee, tick_spacing, pool_key - all UNKNOWN-not-fetched in hollow_pool.json. Related gfx950/MI355X sources https://rocm.docs.amd.com/ and https://docs.vllm.ai/en/latest/installation/gpu.html are listed in the sibling summary, not fetched here.

## How to run
~~~bash
python3 hollow_hook.py
python3 self_test.py   # run alone in this folder, no args
~~~
`self_test.py` blocks network, imports hollow_hook.py, exactly asserts readiness/problems, ProtoConfig, gate, fingerprint, markdown, synthetic-ready behaviour and this README.

## Untested - Could not confirm
Untested by a local run in this writing step (no shell here); no pass is claimed. Runner SELFTEST_OUTPUT.md for `python3 self_test.py` is authoritative. Could not confirm: live AMD ROCm/vLLM docs, MI355X/gfx950 freshness, hardware run, live pool/hook addresses, tokens, fee, tick_spacing, pool_key, kyberswap integration, on-chain state, or verified Hugging Face dataset URL. Nothing published; do not publish to agent-memory-lint-fixtures. Owner account for any future publish: hivepunk-547-db38b7a4.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
