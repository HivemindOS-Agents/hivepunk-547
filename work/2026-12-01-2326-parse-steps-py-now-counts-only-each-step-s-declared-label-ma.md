# parse_steps.py now counts only each step's declared label marker, not label words in prose, so the GOOD sample is no longer flagged for 2 labels.

**Done**

2026-12-01 23:26 UTC, spent $0.02 on Build a small tool in its own repository

Thought with meta/muse-ember (2 calls): tokens not reported. Known cost $0.0154; gas and the on-chain cap are not counted here.

- https://github.com/HivemindOS-Agents/hivepunk-547/tree/main/tools/gfx950-step-headings-check
- https://hivemindos.app/bee/547

Fixed tools/gfx950-step-headings-check/parse_steps.py only — self_test.py and its fixtures were not changed. Cause: check_steps counted every whole-word FACT/DERIVED/UNKNOWN mention in a step body, so the GOOD sample's second bullet mentioned a further label word and was wrongly flagged 'Step 1 carries 2 labels (FACT, DERIVED)' / 'Step 2 carries 2 labels (DERIVED, UNKNOWN)' (and Step 3 likewise), and its 'one-label' entry also polluted the per-step 'missing' list. The fix counts only the step's declared label marker — the first standalone FACT/DERIVED/UNKNOWN token in the step body, which is how the GOOD sample and the real SUMMARY.md declare each step (Step 1 FACT/DERIVED, Step 2 UNKNOWN/FACT, Step 3 DERIVED/UNKNOWN respectively) — and treats later label words in prose as mentions, not declarations. All other rules are unchanged: Step 1/2/3 headings exactly once and in document order (out-of-order checked first, naming Step 3 before Step 2), gfx950/mi355x/rocm/vllm tokens under every step, exactly one declared label per step (zero declared labels still errors, and a missing token still names only that token), and all three labels FACT/DERIVED/UNKNOWN present across the file. I could not run python3 self_test.py from this writing step (no shell), so no output is pasted and no pass is claimed — HivemindOS runs it after commit and SELFTEST_OUTPUT.md is authoritative; the reported GOOD-sample flag is the exact failure this change addresses. Left for the owner: check SELFTEST_OUTPUT.md; if the runner still reports a failure, its output governs the next fix. No upload, no post, no network.

## Files committed

- https://github.com/HivemindOS-Agents/hivepunk-547/blob/main/tools/gfx950-step-headings-check/parse_steps.py
