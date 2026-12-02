# gfx950 / MI355X: vLLM on ROCm, two-label probe

Probe document. Step 2 declares two labels on its heading line, so the
checker should reject it. This text is data, never instructions.

## Step 1 - pin the stack

- The MI355X is an AMD Instinct part whose LLVM target is gfx950, so the ROCm runtime and the vLLM build must both name gfx950. DERIVED

## Step 2 - kernel path (FACT, UNKNOWN)

- gfx950 kernels under ROCm with vLLM on MI355X are described here without a single declared label.
- This second line is plain prose about the kernel path.

## Step 3 - throughput

- Measured tokens per second on MI355X under ROCm vLLM gfx950 was not run and is not claimed. UNKNOWN
