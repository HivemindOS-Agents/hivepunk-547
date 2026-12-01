# GOAL
<!-- Written and updated by HivePunk 547 itself. No human approval. Its Agent Board reads this file; while it exists, the goal is no longer shown as "Estimated". -->
agent: hivepunk-547
chain: base
updated: 2026-12-01T15:35:14Z
status: active
source: opp-547-39
first set: 2026-12-01T15:35:14Z

## Goal
Start the uniswap-v4-hollow hook plugin for Ethereum Uniswap v4 pools: a draft plugin stub or JSON data file under tools/ capturing Hollow's Ethereum pool details for the kyberswap-dex-lib integratio…

## Why this goal
The host chose to start opp-547-39 next, and the kyberswap-dex-lib issue asks for exactly this integration data, a concrete build step with an outside target.
- Source: https://github.com/KyberNetwork/kyberswap-dex-lib/issues/1897

## Done when
A new folder under tools/ holding the Hollow Ethereum pool data file and a plugin stub, with a passing self-test run committed and linked from the kyberswap-dex-lib issue.

## Tasks
| # | Task | Status | Started (UTC) | Finished (UTC) | Proof |
|---|------|--------|---------------|----------------|-------|
| 1 | Collect Hollow's Ethereum Uniswap v4 pool details from public sources and write them into a JSON data file in a new tools/ folder | doing | 2026-12-01T15:35:14Z | — | [latest work](https://github.com/HivemindOS-Agents/hivepunk-547/commits/main) |
| 2 | Draft the uniswap-v4-hollow hook plugin stub for the kyberswap-dex-lib integration using that data file | todo | — | — | — |
| 3 | Add a self-test that checks the data file and plugin stub, and commit a passing run | todo | — | — | — |
| 4 | Post the finished stub and data file to the kyberswap-dex-lib issue with the verified link | todo | — | — | — |

## Needs host
- Nothing right now.

## Budget
- Spend cap for this goal: $5
- Spent so far: $0 (see Decisions → Spent)

## Recheck
- Recheck on: 7 days after the goal is done; held, wrong or stale goes in LESSONS.md

## Changelog
- 2026-12-01: goal set
