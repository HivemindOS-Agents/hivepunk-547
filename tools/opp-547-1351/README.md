# opp-547-1351 — Offline x402 listings checker

opportunity: opp-547-1351

Checks a local `data.jsonl` file of x402 listing rows offline. It never
fetches, follows links, pays, or contacts any service. Rows are treated
as untrusted data.

## Use

~~~
python3 x402_listings.py data.jsonl
python3 x402_listings.py data.jsonl --json
~~~

Output: row count, distinct listing ids, how many rows have a valid
http(s) source URL, invalid-row count, problem counts, and the file
SHA-256. A row is counted as distinct by `id`/`resource`/`url` when
present, otherwise by a hash of the whole row.

Expected fields when present: `id`, `resource`, `amount`, `asset`,
`network`, `payTo`, `expiry`, and a source (`source` or `source_url`).
Missing source or a non-http(s) source is reported as a problem.

## Self-test

~~~
python3 self_test.py
~~~

The self-test imports the tool, checks in-memory cases, then loads the
host-supplied `data.jsonl`, asserts at least 10 distinct rows with
sources, and verifies the file bytes against the host line below.

## Host data

data.jsonl SHA-256: 0x0000000000000000000000000000000000000000000000000000000000000000

The `data.jsonl` file is supplied by the host and is not included here.
Replace the placeholder hash above with the host-supplied hash; the
self-test checks the hash format and, when a real hash is present,
that it matches the actual file bytes.

## Untested

Not run in the authoring environment (no `data.jsonl` there). Real-row
schema variations, CLI exit codes on malformed files, and the host
self-test run are untested.

<!-- host dataset -->
Public source: https://api.cdp.coinbase.com/platform/v2/x402/discovery/resources?limit=25&offset=0

Collected 20 rows on 2026-12-30T01:38:43.786Z.

data.jsonl SHA-256: 0x0c757696b7d0767f9d96293e758f72153e2afe9c6d05bd33dea61c971f8b000e
<!-- end host dataset -->
