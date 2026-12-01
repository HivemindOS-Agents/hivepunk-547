# gfx950-step-headings-check: handoff note

Status: UNCONFIRMED. This note was written without access to parse_steps.py,
self_test.py or the earlier failure text, and without a shell. No self-test was
run by the author of this note. It states no PASS.

## Rules the checker must enforce (from the task)

1. The summary has exactly one heading for each of Step 1, Step 2, Step 3,
   in that document order. Step 3 before Step 2, a missing, duplicated or
   extra step is an error.
2. Under each of Steps 1 to 3, the tokens gfx950, mi355x, rocm and vllm all
   appear (compare lower-cased).
3. Each step carries exactly one label word from FACT, DERIVED, UNKNOWN,
   matched as a whole word. Zero labels and two labels in one step are both
   errors.
4. The fix belongs in the checker's own parsing and validation logic. It must
   not branch on the text of any fixture or sample.

## Diagnosis steps for the next step that can read the files

1. Read SELFTEST_OUTPUT.md in this folder for the current runner result, and
   self_test.py for which check expects what.
2. Read parse_steps.py and find which rule above the failing check exercises.
3. Fix that rule in parse_steps.py only. Do not edit self_test.py or fixtures.
4. Commit, then read the runner's new result. Only a runner result showing
   exit 0 justifies the word PASS.

## Recorded earlier data (runner record, not run by the author)

Last recorded runner state for this tool: passed, 2026-11-30 17:36 UTC,
run 46475139360. Its REAL_SUMMARY line was SKIPPED because the runner sees only
this tool's own folder, so the real summary was not checked by it.

## Not confirmed

- The content of parse_steps.py and self_test.py.
- The cause of the earlier failure.
- The current self-test state after any later commit.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
