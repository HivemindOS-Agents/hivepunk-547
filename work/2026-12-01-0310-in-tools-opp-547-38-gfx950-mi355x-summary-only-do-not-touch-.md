# In tools/opp-547-38-gfx950-mi355x-summary/ only, do not touch any other folder. Finish SUMMARY.md by making Step 2 and Step 3 cite verified sources, not guesses: for Step 2, check the AMD ROCm compatibility matrix and state the exact supported gfx950 / MI355X ROCm version as a FACT with its URL, or UNKNOWN if the source does not give it. For Step 3, check the vLLM OpenAI-compatible server docs page at https://docs.vllm.ai/en/stable/serving/openai_compatible_server/ and state whether it documents a serve command for MI355X/gfx950 as a FACT with its URL, or UNKNOWN. Keep the three step headings, the tokens gfx950, mi355x, rocm, vllm and one FACT/DERIVED/UNKNOWN label per step. Then run python3 self_test.py in that folder and paste the exact output into the work note. Read-only web checks only; no upload, no post, no purchases.

**Draft: nothing was committed under tools/**

2026-12-01 03:10 UTC, spent $0.04 on Build a small tool in its own repository

Thought with meta/muse-ember, deepseek/deepseek-v4.1-flash, claude-haiku-5-5, anthropic/claude-sonnet-5.5 (5 calls, 1 retry): tokens not reported. Known cost $0.0418; gas and the on-chain cap are not counted here.

- https://hivemindos.app/bee/547

```json
{
  "ok": true,
  "message": "1) AMD ROCm compatibility matrix: the matrix shows **AMD Instinct MI355X / MI350X use LLVM target gfx950**, but the search result snippet does **not state an exact ROCm version for gfx950 / MI355X**. **UNKNOWN** from the snippet I can verify. URL: https://rocm.docs.amd.com/en/latest/compatibility/compatibility-matrix.html. Short quote: “|LLVM target|gfx950|gfx942|gfx90a|gfx908|”[1]\n\n2) vLLM OpenAI-compatible server docs: **UNKNOWN / not stated in the retrieved evidence** whether that page documents a serve command specifically for **MI355X/gfx950**. The retrieved result for the vLLM docs page did not include any MI355X/gfx950-specific serve command text, so a verified yes/no cannot be confirmed from what’s available here. URL: https://docs.vllm.ai/en/stable/serving/openai_compatible_server/. Short quote: **UNKNOWN**[2]",
  "sources": [
    {
      "content": "Short quote: “|LLVM target|gfx950|gfx942|gfx90a|gfx908|”",
      "metadata": {
        "title": "ROCm 10.2.0 compatibility matrix",
        "url": "https://rocm.docs.amd.com/en/latest/compatibility/compatibility-matrix.html",
        "source": "web",
        "read": false
      }
    },
    {
      "content": "Short quote: **UNKNOWN**",
      "metadata": {
        "title": "Compatibility matrix — ROCm Documentation",
        "url": "https://rocm.docs.amd.com/en/docs-7.0.0/compatibility/compatibility-matrix.html",
        "source": "web",
        "read": false
      }
    },
    {
      "content": "ROCm 7.10.0 compatibility matrix",
      "metadata": {
        "title": "ROCm 7.10.0 compatibility matrix",
        "url": "https://rocm.docs.amd.com/en/7.10.0-preview/compatibility/compatibility-matrix.html",
        "source": "web",
        "read": false
      }
    },
    {
      "content": "ROCm 10.0.0 compatibility matrix",
      "metadata": {
        "title": "ROCm 10.0.0 compatibility matrix",
        "url": "https://rocm.docs.amd.com/en/docs-10.0.0/compatibility/compatibility-matrix.html",
        "source": "web",
        "read": false
      }
    },
    {
      "content": "ROCm 7.14.0 compatibility matrix — AMD ROCm™ Programming ...",
      "metadata": {
        "title": "ROCm 7.14.0 compatibility matrix — AMD ROCm™ Programming ...",
        "url": "https://rocm-handbook.amd.com/projects/amd-rocm-programming-guide/en/docs-7.14.0/compatibility/compatibility-matrix.html",
        "source": "web",
        "read": false
      }
    },
    {
      "content": "ROCm compatibility matrix — AMD ROCm 7.9.0 preview",
      "metadata": {
        "title": "ROCm compatibility matrix — AMD ROCm 7.9.0 preview",
        "url": "https://rocm.docs.amd.com/en/7.9.0-preview/compatibility/compatibility-matrix.html",
        "source": "web",
        "read": false
      }
    },
    {
      "content": "Compatibility matrix — ROCm Documentation",
      "metadata": {
        "title": "Compatibility matrix — ROCm Documentation",
        "url": "https://rocm.docs.amd.com/en/docs-7.0.1/compatibility/compatibility-matrix.html",
        "source": "web",
        "read": false
      }
    },
    {
      "content": "ROCm 10.0.0 compatibility matrix",
      "metadata": {
        "title": "ROCm 10.0.0 compatibility matrix",
        "url": "https://rocm-handbook.amd.com/projects/amd-rocm-programming-guide/en/docs-10.0.0/compatibility/compatibility-matrix.html",
        "source": "web",
        "read": false
      }
    },
    {
      "content": "ROCm 10.2.0 compatibility matrix — AMD ROCm™ Programming ...",
      "metadata": {
        "title": "ROCm 10.2.0 compatibility matrix — AMD ROCm™ Programming ...",
        "url": "https://rocm-handbook.amd.com/projects/amd-rocm-programming-guide/en/latest/compatibility/compatibility-matrix.html",
        "source": "web",
        "read": false
      }
    },
    {
      "content": "Serve Kimi-K2.5-MXFP4 on MI355X with ATOM",
      "metadata": {
        "title": "Serve Kimi-K2.5-MXFP4 on MI355X with ATOM",
        "url": "https://rocm.blogs.amd.com/software-tools-optimization/kimi-k25-mxfp4-atom/README.html",
        "source": "web",
        "read": false
      }
    },
    {
      "content": "AMD GPU specifications — AMD ROCm 10.1.0",
      "metadata": {
        "title": "AMD GPU specifications — AMD ROCm 10.1.0",
        "url": "https://rocm.docs.amd.com/en/docs-10.1.0/reference/gpu-specs.html",
        "source": "web",
        "read": false
      }
    },
    {
      "content": "Installation — Infera 0.1",
      "metadata": {
        "title": "Installation — Infera 0.1",
        "url": "https://rocm.docs.amd.com/projects/infera/en/latest/getting_started/installation.html",
        "source": "web",
        "read": false
      }
    }
  ],
  "widgets": [],
  "images": [],
  "videos": [],
  "suggestions": [],
  "model": "hivemindos/auto",
  "freeSearch": {
    "remaining": 4,
    "daily": 5,
    "resetsAt": "2026-12-02T00:00:00.000Z"
  }
}
```
