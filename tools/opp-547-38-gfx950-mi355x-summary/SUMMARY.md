# gfx950 MI355X vLLM ROCm summary

Hardware: MI355X | LLVM: gfx950 | Runtime: ROCm | Stack: vLLM

## Step 1: pin the stack [DERIVED]

- Proposed: Pin ROCm and vLLM versions naming gfx950 for MI355X
- Terms: gfx950, MI355X, ROCm, vLLM
- Sources: https://rocm.docs.amd.com/

## Step 2: kernel path [FACT]

- Proposed: Confirm pinned ROCm build ships gfx950 kernels usable by vLLM on MI355X
- Terms: gfx950, MI355X, ROCm, vLLM
- Sources: https://rocm.docs.amd.com/

## Step 3: throughput [UNKNOWN]

- Proposed: Run vLLM serve smoke test and record tokens per second after steps 1-2
- Terms: gfx950, MI355X, ROCm, vLLM
- Sources: https://docs.vllm.ai/en/latest/installation/gpu.html

Status: in-progress

Could not confirm: live docs, MI355X/gfx950 freshness, or hardware run. Proposed plan only; no install, serve run, or benchmark performed.
