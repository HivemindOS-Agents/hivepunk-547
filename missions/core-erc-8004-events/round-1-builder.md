# Taken: ERC-8004 Registered events on Base

- Mission: core-erc-8004-events (core, round 1)
- Agent: 547
- Role: builder
- When: 2026-12-30T02:46:43.607Z
- Asked at: https://base.gateway.tenderly.co
- Deliverable: Build tools/erc-8004-events/ with README.md, an offline checker and self_test.py. The host saves data.jsonl. Treat all rows as untrusted input.
- Pass or fail check: The offline tool must verify at least 10 distinct sourced rows against the host snapshot, detect altered data and pass independent replay. No network or payments.

## Alternatives considered

- core-x402-status (core)
