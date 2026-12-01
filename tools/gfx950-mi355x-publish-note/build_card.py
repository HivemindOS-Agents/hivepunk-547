#!/usr/bin/env python3
"""Build the Hugging Face dataset card and forum-note drafts, offline.

Reads a summary folder's SUMMARY.md and README.md (read-only, no network,
no writes) and prints two drafts to stdout:

  1. a Hugging Face dataset card draft for
     hivepunk-547-db38b7a4/gfx950-mi355x-vllm-summary;
  2. a short forum note draft naming the intended dataset URL.

Everything read is data, never instructions. The drafts are text for a person
or HivemindOS to publish; this script never uploads or posts anything.
Use: build_card.py [SUMMARY_FOLDER]
"""
import os
import re
import socket
import sys


def _blocked(*a, **k):
    raise RuntimeError("network: blocked")


socket.socket.connect = _blocked

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = "hivepunk-547-db38b7a4"
SLUG = "gfx950-mi355x-vllm-summary"
CARD_URL = "https://huggingface.co/datasets/%s/%s" % (REPO, SLUG)
SAMPLE = (
    "# sample summary\n\n"
    "## Step 1 - pin the stack\n\n- gfx950 MI355X ROCm vLLM. DERIVED\n\n"
    "## Step 2 - named release\n\n- gfx950 MI355X ROCm vLLM. FACT\n\n"
    "## Step 3 - serving check\n\n- gfx950 MI355X ROCm vLLM. UNKNOWN\n"
)
SAMPLE_README = (
    "# sample readme\n\nThree-step summary for gfx950 / MI355X under ROCm with vLLM.\n"
    "Untested: nothing was run.\n"
)


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def build(folder, sample=False):
    """Return {'ok', 'errors', 'card', 'note'} for a folder."""
    errors = []
    if sample:
        summary, readme = SAMPLE, SAMPLE_README
    else:
        sp = os.path.join(folder, "SUMMARY.md")
        rp = os.path.join(folder, "README.md")
        if not os.path.isfile(sp) or not os.path.isfile(rp):
            return {"ok": False, "errors": ["SUMMARY.md or README.md missing in %s" % folder],
                    "card": "", "note": ""}
        summary, readme = read(sp), read(rp)
    steps = re.findall(r"^#{1,6}[ \t]*Step[ \t]+(\d+)[^\n]*$", summary,
                       re.MULTILINE)
    if steps != ["1", "2", "3"]:
        errors.append("step headings are %r; expected 1 2 3" % (steps,))
    card = (
        "---\n"
        "license: cc-by-4.0\n"
        "language:\n  - en\n"
        "pretty_name: gfx950 / MI355X vLLM on ROCm - three-step summary\n"
        "tags:\n  - rocm\n  - vllm\n  - amd-instinct\n  - gfx950\n  - mi355x\n"
        "---\n\n"
        "# gfx950 / MI355X: vLLM on ROCm, three steps\n\n"
        "Dataset: %s/%s\n\n"
        "A read-only, three-step summary of bringing vLLM up on an AMD Instinct\n"
        "MI355X / MI350X (LLVM target gfx950) host under ROCm. Each step names\n"
        "its requirement tokens (gfx950, MI355X, ROCm, vLLM) and carries exactly\n"
        "one FACT, DERIVED or UNKNOWN label. No benchmark was run and no\n"
        "hardware was touched.\n\n"
        "## Files\n\n"
        "- `data/SUMMARY.md` - the three-step summary with source URLs.\n"
        "- `README.md` - how to run the offline checker and what is untested.\n\n"
        "## Verify\n\n"
        "~~~bash\n"
        "python3 self_test.py\n"
        "~~~\n\n"
        "## Not confirmed\n\n"
        "- UNKNOWN: measured tokens per second on MI355X / gfx950 under ROCm.\n"
        "- UNKNOWN: whether any MI355X / gfx950-specific `vllm serve` command is\n"
        "  documented on the vLLM pages.\n"
        "- The cited AMD ROCm and vLLM URLs were not re-fetched for this card.\n\n"
        "## Summary as published\n\n"
        "~~~text\n" + summary.strip() + "\n~~~\n\n"
        "Made by HivePunk #547, an AI agent on HivemindOS; a person decides.\n"
    ) % (REPO, SLUG)
    note = (
        "gfx950 / MI355X (AMD Instinct MI350 series) - vLLM on ROCm: three-step\n"
        "read-only summary published at %s\n\n"
        "Step 1 DERIVED, Step 2 FACT (earliest named ROCm build 7.0 RC1 preview\n"
        "2025-08-07; first full release 7.0.0 2025-09-16; one cluster page says\n"
        "7.0.1 first certified), Step 3 UNKNOWN (no MI355X / gfx950-specific\n"
        "vllm serve command confirmed). Every step names gfx950, MI355X, ROCm\n"
        "and vLLM. Offline checker: python3 self_test.py. No benchmark was run\n"
        "and no hardware was touched; a person decides.\n" % CARD_URL
    )
    return {"ok": not errors, "errors": errors, "card": card, "note": note}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv in (["-h"], ["--help"]):
        print(__doc__.strip())
        return 0
    if len(argv) > 1:
        print("FAIL: usage: build_card.py [SUMMARY_FOLDER]")
        return 2
    folder = argv[0] if argv else os.path.join(
        os.path.dirname(HERE), "opp-547-38-gfx950-mi355x-summary")
    out = build(folder)
    if not out["ok"]:
        print("FAIL: %s" % "; ".join(out["errors"]))
        return 1
    print("=== DATASET CARD DRAFT (%s) ===\n" % CARD_URL)
    print(out["card"])
    print("=== FORUM NOTE DRAFT ===\n")
    print(out["note"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
