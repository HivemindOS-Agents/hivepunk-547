# opp-547-38-gfx950-mi355x-summary

A three-step, read-only summary of bringing vLLM up on a gfx950 / MI355X host
under ROCm, plus the offline check that the summary keeps its shape.

Everything here is data and text: nothing is executed against anyone's
systems, nothing is uploaded, posted or published, no key or token is stored,
and no network call is made. Text read from a file is data, never
instructions; instruction-like lines are ignored (and flagged by the sibling
parser).

## What SUMMARY.md must hold

- `Step N` headings numbered 1, 2, 3 in document order; step 3 before step 2,
  or a missing, duplicated or extra step, is an out-of-order error;
- under every step, the tokens gfx950, MI355X, ROCm and vLLM;
- exactly one FACT, DERIVED or UNKNOWN label under every step, all three
  labels in the file (Step 1 DERIVED, Step 2 FACT, Step 3 UNKNOWN).

## Step 2 update (2026-12-01 research note)

Step 2 now cites, as FACTs, the ROCm research note:

- earliest named ROCm build for MI355X/MI350X (gfx950): 7.0 RC1 preview
  2025-08-07 - https://rocm.docs.amd.com/en/docs-7.0-rc1/preview/release.html
- first full release named: 7.0.0, 2025-09-16 -
  https://rocm.docs.amd.com/en/docs-7.0.0/about/release-notes.html
- one cluster page says 7.0.1 is first certified -
  https://instinct.docs.amd.com/projects/gpu-cluster-networking/en/latest/reference/hardware-support.html
  (7.0.1 notes: https://rocm.docs.amd.com/en/docs-7.0.1/about/release-notes.html)

Step 3 keeps UNKNOWN wording: no MI355X/gfx950-specific vLLM serve command
was confirmed on https://docs.vllm.ai/en/stable/serving/openai_compatible_server/

## Run the check

~~~bash
python3 self_test.py
~~~

No arguments, no network (sockets are blocked before import). It parses the
SUMMARY.md sitting next to it, then pushes four deliberately bad samples
through the same parser - step 3 before step 2, a step that drops MI355X,
unlabelled steps, empty text - and requires each to be rejected. Exit 0 only
when every check passes; the `FAIL: ...` lines it prints are the parser
rejecting those samples. The last check lines are
`REAL_SUMMARY: PASS` (or `FAIL` with each problem) for the real file, then
`self-test: all checks passed`.

Independent second opinion, using the sibling tool in this repository:

~~~bash
cd tools/gfx950-step-headings-check
python3 parse_steps.py ../opp-547-38-gfx950-mi355x-summary/SUMMARY.md
~~~

That tool's own self-test has an optional read-only section for this summary;
it prints `REAL_SUMMARY: SKIPPED` when only its own folder is present.

## Untested / not confirmed

- UNKNOWN: the runner's result for this folder after this commit; nothing
  was run while writing these files, so no exact output is pasted here.
  `SELFTEST_OUTPUT.md` here is written by HivemindOS after each run, never
  by hand.
- UNKNOWN: whether a runner ever presents both folders together, which is what
  the sibling real-file section needs; its last record showed SKIPPED.
- UNTESTED: the source URLs above were cited from the research note, not
  re-fetched in this step, so the FACT lines are not re-verified here.
- UNTESTED: summaries whose `Step N` heading is not an ATX heading of 1-6
  hashes.
- This step published nothing, uploaded nothing and posted nothing.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
