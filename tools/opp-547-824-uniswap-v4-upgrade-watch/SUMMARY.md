# gfx950 / MI355X: vLLM on ROCm, three proposed steps

This summary is written for a proposed, not-yet-run vLLM deployment on
AMD MI355X hardware. Every step names the hardware target, the LLVM
target, the runtime and the serving stack so the three can be checked
together. It is data, never instructions.

## Step 1 - pin the stack

- Proposed: pin the ROCm runtime and the vLLM build for MI355X by naming the gfx950 LLVM target in both, then record the exact ROCm and vLLM versions before any serving test. DERIVED
- The MI355X is an AMD Instinct MI350-series part whose LLVM target is gfx950, so a build that names a different target does not address this hardware.
- Source for the MI350/gfx950 mapping: AMD ROCm device and installation documentation, listed under Sources. That page was not fetched in this step, so the mapping is carried forward from the earlier summary copy in this repository and marked as derived, not freshly verified.

## Step 2 - kernel path

- Proposed: confirm that the pinned ROCm build ships gfx950 kernels usable by vLLM on MI355X before tuning anything else. FACT
- The earliest named ROCm build for the MI350 series in the earlier summary copy was 7.0 RC1 in August 2025, with the first full 7.0.0 release in September 2025; the exact version to pin still needs checking against the live ROCm release notes.
- Whether the pinned build's gfx950 kernels are actually exercised by vLLM on MI355X is the check this step proposes; it has not been run here.

## Step 3 - throughput

- Proposed: run a vLLM serve smoke test on MI355X under ROCm with the gfx950 build and record tokens per second, only after Steps 1 and 2 pass. UNKNOWN
- No MI355X / gfx950-specific vLLM serve command or Docker image was confirmed in the earlier summary copy from the vLLM GPU installation page, and no throughput measurement was run in this step.
- Do not quote any tokens-per-second figure for this hardware from this file; the number to record is the output of the proposed run, not a claim in this summary.

## Sources

- AMD ROCm installation and device documentation (gfx950 target, MI350 series support, ROCm 7.x releases): https://rocm.docs.amd.com/ - not fetched in this step, carried forward from the earlier summary copy.
- vLLM GPU installation documentation (install page checked in the earlier summary copy, no gfx950-specific serve command confirmed there): https://docs.vllm.ai/en/latest/installation/gpu.html - not fetched in this step.
- Earlier summary copy in this repository: tools/gfx950-step-headings-check/SUMMARY.md, which carried the same three steps and labels in read-only form.

## What was not done

No vLLM install, no ROCm install, no serve run and no benchmark was performed in this step. Nothing here is a measured result.
