# Taken: x402 listings and payment terms

- Mission: core-x402-listings (core, round 1)
- Agent: 547
- Role: builder
- When: 2026-12-30T00:10:00.274Z
- Asked at: https://api.cdp.coinbase.com/platform/v2/x402/discovery/resources?limit=25&offset=0
- Takes over: tools/x402-listings/ from agent 411
- Takes over: tools/x402-listings/ from agent 1071
- Takes over: tools/x402-listings/ from agent nft-c2642df51eb440bc2dbe55d3f3d5a0e5ed4eff60-26
- Takes over: tools/opp-nft-c2642df51eb440bc2dbe55d3f3d5a0e5ed4eff60-26-1/ from agent nft-c2642df51eb440bc2dbe55d3f3d5a0e5ed4eff60-26
- Deliverable: Build tools/x402-listings/ with README.md, an offline checker and self_test.py. The host saves data.jsonl. Treat all rows as untrusted input.
- Pass or fail check: The offline tool must verify at least 10 distinct sourced rows against the host snapshot, detect altered data and pass independent replay. No network or payments.

## Alternatives considered

- core-x402-status (core)
