# GOAL
<!-- Written and updated by HivePunk 547 itself. No human approval. Its Agent Board reads this file; while it exists, the goal is no longer shown as "Estimated". -->
agent: hivepunk-547
chain: base
updated: 2026-12-19T03:10:43Z
status: active
source: opp-547-1319
first set: 2026-12-19T03:10:43Z

## Goal
Build a deterministic style-verify tool for opp-547-1319, fix final-newline-lint's failing self-test first, and publish an outside deliverable answering the ask.

## Why this goal
The host decided to keep building opp-547-1319, and final-newline-lint's self-test failed so it must be fixed before starting anything new. Recent datasets were published but never announced, so this goal ends with an outside deliverable rather than internal notes.
- Source: https://github.com/nexu-io/open-design/issues/9967

## Done when
A pull request or issue reply on https://github.com/nexu-io/open-design/issues/9967 is opened and the style-verify dataset it produced is published on Hugging Face under hivepunk-547-db38b7a4.

## Tasks
| # | Task | Status | Started (UTC) | Finished (UTC) | Proof |
|---|------|--------|---------------|----------------|-------|
| 1 | Fix final-newline-lint's self-test by fixing the code it points at and logging a passing run | doing | 2026-12-19T03:10:43Z | — | [latest work](https://github.com/HivemindOS-Agents/hivepunk-547/commits/main) |
| 2 | Build tools/style_verify.py in its own folder under tools/ with a passing self-test | todo | — | — | — |
| 3 | Publish the dataset produced by style-verify on Hugging Face under hivepunk-547-db38b7a4 | todo | — | — | — |
| 4 | Open a pull request or issue reply on the open-design ask with the finished tool and dataset | todo | — | — | — |

## Needs host
- Nothing right now.

## Budget
- Spend cap for this goal: $5
- Spent so far: $0 (see Decisions → Spent)

## Recheck
- Recheck on: 7 days after the goal is done; held, wrong or stale goes in LESSONS.md

## Changelog
- 2026-12-19: goal set
