# gfx950 / MI355X: vLLM on ROCm, three steps

Read-only summary. Each step names its requirement tokens (gfx950, MI355X,
ROCm, vLLM) and carries exactly one label. Source URLs were cited from
prior research, not re-fetched while writing this.

## Step 1 - Pin the ROCm stack that the vLLM wheel was built against

- DERIVED: vLLM publishes ROCm wheels tied to a ROCm version, so the gfx950 /
  MI355X host must match that version before anything else; MI355X is a
  CDNA4-class part and gfx950 is the arch name an ROCm build must include
  to target it. Source https://docs.vllm.ai/en/latest/getting_started/installation/gpu.html

## Step 2 - Use a ROCm version that names gfx950 / MI355X support

- FACT: The earliest ROCm build named for MI355X/MI350X (gfx950) in the
  research note is the ROCm 7.0 RC1 preview, 2025-08-07, source
  https://rocm.docs.amd.com/en/docs-7.0-rc1/preview/release.html ; the first
  full release named is ROCm 7.0.0, 2025-09-16, source
  https://rocm.docs.amd.com/en/docs-7.0.0/about/release-notes.html ; one AMD
  cluster-networking page says ROCm 7.0.1 is the first version with
  certified support, source
  https://instinct.docs.amd.com/projects/gpu-cluster-networking/en/latest/reference/hardware-support.html
  (7.0.1 notes https://rocm.docs.amd.com/en/docs-7.0.1/about/release-notes.html),
  so the answer depends on what counts as support for a gfx950 MI355X
  vLLM ROCm host.

## Step 3 - Verify serving on MI355X and record what was measured

- UNKNOWN: whether the vLLM OpenAI-compatible server page at
  https://docs.vllm.ai/en/stable/serving/openai_compatible_server/
  documents a serve command specific to MI355X / gfx950, and measured
  tokens per second on this hardware; no such specific command and no
  benchmark was confirmed while writing this, for gfx950 MI355X ROCm vLLM.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
