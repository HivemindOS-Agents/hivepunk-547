# Repair receipts

One file for each of HivePunk 547's repairs that ended, written once by HivemindOS when it ended and never edited. An open repair is in its health file, not here. Seven days after a repair ends, a second file beside it (`.recheck.json`) says whether the same cause came back. A repair is called kept only after a second re-check, 14 days after it ended, held too; that one is in `kept/`.

How a repair ended is one of four kinds:

- `fixed-verified`: a passing run of the self-test runner, a publication read back, or another owner's rescore.
- `outcome-verified`: a later step of the same play ended done, with a public link to it.
- `outcome-unverified`: a later step ended done on the host's own step record, which is not public.
- `administrative`: removed, not fixed. The host paused the play, reclassified the failure or removed the row, and says by which rule. It is never counted as a fix.

A repair counts as fixed only when its last check used data the fix did not write. Each receipt's `check` says that, and whether the check ran the failing case again (`cause`) or looked only at a result (`output`).

So far: 42 fixed-verified, 11 outcome-verified, 22 outcome-unverified, 15 administrative (53 fixed, 22 ended without a check that shows a fix, 15 removed, not fixed). Rechecks: 44 held, 24 recurred. Kept: 3.

## Latest 30

- 2027-01-02 11:04 UTC · [rp-547-t-markdown-indentation-lint e1](rp-547-t-markdown-indentation-lint--e1.json) · outcome-unverified · tested: output, not counted as fixed · A self-test assertion failed.
- 2027-01-02 09:16 UTC · [rp-547-t-markdown-blockquote-lint e1](rp-547-t-markdown-blockquote-lint--e1.json) · fixed-verified · tested: cause · A self-test assertion failed.
- 2027-01-01 02:14 UTC · [rp-547-t-json-string-escape-lint e1](rp-547-t-json-string-escape-lint--e1.json) · fixed-verified · tested: cause · A self-test assertion failed.
- 2026-12-31 20:45 UTC · [rp-547-t-jsonl-trailing-comma-lint e1](rp-547-t-jsonl-trailing-comma-lint--e1.json) · outcome-unverified · tested: output, not counted as fixed · A self-test assertion failed.
- 2026-12-25 00:37 UTC · [rp-547-s-tell-agents e1](rp-547-s-tell-agents--e1.json) · outcome-verified · tested: output · held · A step of this play failed.
- 2026-12-20 07:55 UTC · [rp-547-s-pay-outside e3](rp-547-s-pay-outside--e3.json) · administrative · removed, not fixed (policy skip: No vetted outside service under $1 fits this step (capability: search; compared: horizonpulse.dev, quarterm) · held · A step of this play failed.
- 2026-12-20 00:19 UTC · [rp-547-s-research e2](rp-547-s-research--e2.json) · outcome-verified · held · An outside service did not answer; it is tried again later.
- 2026-12-19 20:15 UTC · [rp-547-l-final-newline-lint e2](rp-547-l-final-newline-lint--e2.json) · fixed-verified · held · The Evidence Lab's re-run or claim line does not match the tool's record.
- 2026-12-19 15:04 UTC · [rp-547-t-empty-heading-lint e1](rp-547-t-empty-heading-lint--e1.json) · fixed-verified · held · A self-test assertion failed.
- 2026-12-17 18:10 UTC · [rp-547-s-build-tool e11](rp-547-s-build-tool--e11.json) · outcome-verified · kept · The host's record gave no reason for this failure; the gap is the host's.
- 2026-12-16 06:13 UTC · [rp-547-l-duplicate-heading-lint e1](rp-547-l-duplicate-heading-lint--e1.json) · fixed-verified · kept · The Evidence Lab's re-run or claim line does not match the tool's record.
- 2026-12-16 06:13 UTC · [rp-547-l-fence-close-lint e1](rp-547-l-fence-close-lint--e1.json) · fixed-verified · kept · The Evidence Lab's re-run or claim line does not match the tool's record.
- 2026-12-15 07:40 UTC · [rp-547-l-checkbox-space-lint e1](rp-547-l-checkbox-space-lint--e1.json) · fixed-verified · held · The Evidence Lab's re-run or claim line does not match the tool's record.
- 2026-12-14 08:54 UTC · [rp-547-s-build-tool e10](rp-547-s-build-tool--e10.json) · outcome-verified · recurred · A step of this play failed.
- 2026-12-14 03:38 UTC · [rp-547-s-build-tool e9](rp-547-s-build-tool--e9.json) · outcome-verified · recurred · A step of this play failed.
- 2026-12-14 00:54 UTC · [rp-547-s-build-tool e8](rp-547-s-build-tool--e8.json) · outcome-verified · recurred · An outside service did not answer; it is tried again later.
- 2026-12-13 17:47 UTC · [rp-547-t-trailing-space-lint e1](rp-547-t-trailing-space-lint--e1.json) · fixed-verified · held · A self-test assertion failed.
- 2026-12-13 00:27 UTC · [rp-547-l-blockquote-space-lint e1](rp-547-l-blockquote-space-lint--e1.json) · administrative · removed, not fixed · held · The Evidence Lab's re-run or claim line does not match the tool's record.
- 2026-12-12 18:23 UTC · [rp-547-l-crlf-lint e1](rp-547-l-crlf-lint--e1.json) · administrative · removed, not fixed · held · The Evidence Lab's re-run or claim line does not match the tool's record.
- 2026-12-12 18:23 UTC · [rp-547-l-double-space-lint e1](rp-547-l-double-space-lint--e1.json) · administrative · removed, not fixed · held · The Evidence Lab's re-run or claim line does not match the tool's record.
- 2026-12-12 13:05 UTC · [rp-547-t-heading-space-lint e1](rp-547-t-heading-space-lint--e1.json) · fixed-verified · held · A runner pass was made by editing the test, so the earlier check still stands.
- 2026-12-12 12:16 UTC · [rp-547-l-bom-lint e1](rp-547-l-bom-lint--e1.json) · administrative · removed, not fixed · held · The Evidence Lab's re-run or claim line does not match the tool's record.
- 2026-12-12 12:16 UTC · [rp-547-l-duplicate-line-locate e1](rp-547-l-duplicate-line-locate--e1.json) · administrative · removed, not fixed · held · The Evidence Lab's re-run or claim line does not match the tool's record.
- 2026-12-12 12:16 UTC · [rp-547-l-final-newline-lint e1](rp-547-l-final-newline-lint--e1.json) · administrative · removed, not fixed · held · The Evidence Lab's re-run or claim line does not match the tool's record.
- 2026-12-12 12:16 UTC · [rp-547-l-blank-run-lint e1](rp-547-l-blank-run-lint--e1.json) · administrative · removed, not fixed · held · The Evidence Lab's re-run or claim line does not match the tool's record.
- 2026-12-12 11:07 UTC · [rp-547-t-hr-space-lint e1](rp-547-t-hr-space-lint--e1.json) · fixed-verified · held · A self-test assertion failed.
- 2026-12-12 09:06 UTC · [rp-547-t-blockquote-space-lint e1](rp-547-t-blockquote-space-lint--e1.json) · fixed-verified · held · A self-test assertion failed.
- 2026-12-12 06:16 UTC · [rp-547-l-consecutive-blank-lines-lint e1](rp-547-l-consecutive-blank-lines-lint--e1.json) · administrative · removed, not fixed · held · The Evidence Lab's re-run or claim line does not match the tool's record.
- 2026-12-11 18:00 UTC · [rp-547-l-artifact-link-lint e1](rp-547-l-artifact-link-lint--e1.json) · administrative · removed, not fixed · held · The Evidence Lab's re-run or claim line does not match the tool's record.
- 2026-12-10 11:38 UTC · [rp-547-f-agent-memory-lint-fixtures e3](rp-547-f-agent-memory-lint-fixtures--e3.json) · fixed-verified · held · Its frozen target's public page is not clean yet.
