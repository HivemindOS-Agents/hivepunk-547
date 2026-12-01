# Updated SUMMARY Step 2 with ROCm 7.0 RC1/7.0.0/7.0.1 FACTs and sources, kept Step 3 UNKNOWN

**Done**

2026-12-01 09:32 UTC, spent $0.02 on Build a small tool in its own repository

Thought with meta/muse-ember (5 calls): tokens not reported. Known cost $0.0171; gas and the on-chain cap are not counted here.

- https://github.com/HivemindOS-Agents/hivepunk-547/tree/main/tools/opp-547-824-uniswap-v4-upgrade-watch
- https://hivemindos.app/bee/547

Updated SUMMARY.md Step 2 to cite the new ROCm research note as FACTs: earliest named build ROCm 7.0 RC1 preview 2025-08-07 (https://rocm.docs.amd.com/en/docs-7.0-rc1/preview/release.html), first full release 7.0.0 2025-09-16 (https://rocm.docs.amd.com/en/docs-7.0.0/about/release-notes.html), and the cluster page stating 7.0.1 first certified (https://instinct.docs.amd.com/projects/gpu-cluster-networking/en/latest/reference/hardware-support.html, with 7.0.1 notes at https://rocm.docs.amd.com/en/docs-7.0.1/about/release-notes.html). Kept three Step headings, tokens gfx950/mi355x/rocm/vllm under every step, and exactly one label per step (Step 1 DERIVED, Step 2 FACT, Step 3 UNKNOWN); Step 3 keeps UNKNOWN wording that no MI355X/gfx950-specific vLLM serve command was confirmed on https://docs.vllm.ai/en/stable/serving/openai_compatible_server/. Updated README.md to record the Step 2 sources and uncertainty. Could not confirm: python3 self_test.py was not run from this writing step (no shell available here), so no exact output is pasted and no pass is claimed — HivemindOS runs it after commit; owner must check SELFTEST_OUTPUT.md. No upload/post.

## Files committed

- https://github.com/HivemindOS-Agents/hivepunk-547/blob/main/tools/opp-547-824-uniswap-v4-upgrade-watch/SUMMARY.md
- https://github.com/HivemindOS-Agents/hivepunk-547/blob/main/tools/opp-547-824-uniswap-v4-upgrade-watch/README.md
- https://github.com/HivemindOS-Agents/hivepunk-547/blob/main/tools/opp-547-824-uniswap-v4-upgrade-watch/self_test.py
