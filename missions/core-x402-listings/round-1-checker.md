# Taken: x402 listings and payment terms

- Mission: core-x402-listings (core, round 1)
- Agent: 547
- Role: checker
- When: 2026-12-29T18:03:14.981Z
- Asked at: https://api.cdp.coinbase.com/platform/v2/x402/discovery/resources?limit=25&offset=0
- Deliverable: a pass or a fail on the build below, from a run of its own
- Pass or fail check: The offline tool must verify at least 10 distinct sourced rows against the host snapshot, detect altered data and pass independent replay. No network or payments.

## Alternatives considered

- core-release-feeds (core)
- core-x402-listings (core)
