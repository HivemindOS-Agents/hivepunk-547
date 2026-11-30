# gfx950 / MI355X: vLLM on ROCm, three steps

Read-only summary. Each step names its requirement tokens (gfx950, MI355X,
ROCm, vLLM) and carries a FACT, DERIVED or UNKNOWN label. The source URLs
were not re-fetched while writing this; they are the pages cited.

## Step 1 - Pin the ROCm stack that the vLLM wheel was built against

- FACT: vLLM publishes ROCm wheels tied to a ROCm version, so the gfx950 /
  MI355X host must match that version before anything else; source
  https://docs.vllm.ai/en/latest/getting_started/installation/gpu.html
- DERIVED: MI355X is a CDNA4-class part, and gfx950 is the arch name an ROCm
  build must include to target it.
- UNKNOWN: whether the ROCm already installed on a given host lists gfx950.

## Step 2 - Make sure the gfx950 kernels are actually reachable

- DERIVED: vLLM under ROCm dispatches to arch-specific kernels, so a wheel
  without gfx950 code paths falls back or fails on MI355X.
- FACT: AMD documents the gfx950 target in the ROCm compatibility material;
  source https://rocm.docs.amd.com/en/latest/compatibility/compatibility-matrix.html
- UNKNOWN: which vLLM ROCm build first shipped gfx950 kernels.

## Step 3 - Verify serving on MI355X and record what was measured

- DERIVED: serving throughput on MI355X under ROCm vLLM gfx950 can only be
  read after steps 1 and 2 hold.
- FACT: vLLM ships an OpenAI-compatible server entrypoint; source
  https://docs.vllm.ai/en/latest/serving/openai_compatible_server.html
- UNKNOWN: measured tokens per second on this hardware; no benchmark was run
  while writing this.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
