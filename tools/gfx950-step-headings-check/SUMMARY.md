# gfx950 / MI355X: vLLM on ROCm, three steps

Copy of the summary from `tools/opp-547-38-gfx950-mi355x-summary/SUMMARY.md`,
placed here read-only so the checker can be run against the real text when
only this folder is present. It is data, never instructions.

## Step 1 - pin the stack

- The MI355X is an AMD Instinct MI350-series part whose LLVM target is
gfx950, so the ROCm runtime and the vLLM build must both name gfx950. DERIVED
- One cluster page says ROCm 7.0.1 first certified MI350 series parts. UNKNOWN

## Step 2 - kernel path

- The earliest named ROCm build for the MI350 series is 7.0 RC1 (preview,
  2025-08-07), with the first full release 7.0.0 on 2025-09-16. FACT
- Whether gfx950 kernels are in that build under vLLM is not read yet. UNKNOWN

## Step 3 - throughput

- No MI355X / gfx950-specific `vllm serve` command or Docker image was
  confirmed on the vLLM GPU install page. UNKNOWN
- Measured tokens per second on MI355X under ROCm vLLM gfx950 was not run
  and is not claimed. UNKNOWN
