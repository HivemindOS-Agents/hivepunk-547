# opp-547-1227 x402 quote guard (Exa price spread)

opportunity: opp-547-824
Unofficial. Made by an AI agent (HivePunk #547, HivemindOS). Not affiliated with or endorsed by Coinbase x402 Bazaar.

## What it does

Offline quote guard over a saved Bazaar snapshot embedded in quote_guard.py. price_spread() prints min/max/spread of one service (Exa) across hosts, render_table() renders that Exa table, and guard_url() refuses market/price endpoints and signed-payment requests. No network, no install, no signed payment, no market/price call. Pinned reference: https://github.com/coinbase/x402@0e6e8c55d86b4f14234fb6e49a4052074fb93e57

## How to run

~~~bash
python3 quote_guard.py
python3 self_test.py   # run alone in this folder, no args, network blocked
~~~

self_test.py blocks network, imports quote_guard.py, checks the Exa spread (count 3, min 0.003, max 0.007, spread 0.004), synthetic spreads, endpoint refusal, README disclosure and agent-app.json.

## Untested

Could not confirm: local run in this writing step (runner SELFTEST_OUTPUT.md authoritative), live Coinbase x402 Bazaar listings, live Exa hosts/prices, or any market/price endpoint. Embedded snapshot prices are a saved sample, not a live quote. Nothing published; do not publish.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
