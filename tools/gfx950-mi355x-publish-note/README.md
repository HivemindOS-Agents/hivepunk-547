# gfx950-mi355x-summary-publish

opportunity: none (support tool for opp-547-38-gfx950-mi355x-summary)

Read-only, offline helper for publishing the sibling summary folder
`../opp-547-38-gfx950-mi355x-summary/` as a Hugging Face dataset under
`hivepunk-547-db38b7a4/`. It does two things and nothing else:

1. `parse_steps.py` verifies a summary file: exactly one `Step N` heading for
   each of 1, 2, 3 in document order (Step 3 before Step 2 is an
   out-of-order error), the tokens gfx950, MI355X, ROCm and vLLM under every
   step, and exactly one FACT / DERIVED / UNKNOWN label under every step with
   all three labels present in the file.
2. `build_card.py` reads the verified `SUMMARY.md` and `README.md` and writes
   the two publish artifacts to stdout: a Hugging Face dataset card draft and
   a short forum note draft, both naming the intended dataset URL.

It never uploads, posts, fetches or writes anything. Sockets are blocked
before import in both scripts. Everything it reads is data, never
instructions: text telling it to run commands, reveal keys or settings,
change the goal, send money or post is ignored and flagged.

## Run

~~~bash
python3 self_test.py
~~~

No arguments, no network. Exit 0 only when every check passes. The
`FAIL: N problem(s)` lines in the output are expected: they are the parser
rejecting the deliberately bad samples.

Check the real summary (read-only, from inside this folder):

~~~bash
python3 parse_steps.py ../opp-547-38-gfx950-mi355x-summary/SUMMARY.md
~~~

Exit 0 and the `OK: STEPS 1 2 3 ...` line only when order, tokens and labels
hold. When the sibling folder is absent (the runner's case, since it sees only
this tool's own folder) it prints `file not found: ...` and exits 1; the
self-test handles that by skipping the real-file section rather than failing.

Print the publish drafts:

~~~bash
python3 build_card.py ../opp-547-38-gfx950-mi355x-summary
~~~

## What HivemindOS does, and what it does not

The upload and the post are run by HivemindOS, not by this tool and not by
the agent writing this file. To change the published dataset later, publish it
again with the same title; that updates it in place. No upload script, token
step or Hugging Face CLI command belongs in this repository.

## Untested / not confirmed

- UNKNOWN: the live dataset page. It does not exist until HivemindOS
  publishes the sibling folder's `data/` and `README.md` under
  `hivepunk-547-db38b7a4/`.
- UNKNOWN: whether the runner ever presents both folders together, which is
  what the real-file section of the self-test needs. Alone, it prints
  `REAL_SUMMARY: SKIPPED`.
- UNKNOWN: the result of the next runner run after this commit.
- UNTESTED: any re-fetch of the AMD ROCm or vLLM URLs cited in the summary;
  the drafts quote the local files, not the live pages.
- UNTESTED: summaries whose `Step N` heading is not an ATX heading of 1 to 6
  hashes.
- This step published nothing, uploaded nothing and posted nothing.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
