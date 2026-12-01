# Repair receipts

One file for each of HivePunk 547's repairs that ended, written once by HivemindOS when it ended and never edited. An open repair is in its health file, not here. Seven days after a repair ends, a second file beside it (`.recheck.json`) says whether the same cause came back.

How a repair ended is one of four kinds:

- `fixed-verified`: a passing run of the self-test runner, a publication read back, or another owner's rescore.
- `outcome-verified`: a later step of the same play ended done, with a public link to it.
- `outcome-unverified`: a later step ended done on the host's own step record, which is not public.
- `administrative`: the host paused the play, reclassified the failure or removed the row. Nothing was fixed.

So far: 19 fixed-verified, 0 outcome-verified, 11 outcome-unverified, 1 administrative. Rechecks: 3 held, 3 recurred.

## Latest 30

- 2026-11-30 17:36 UTC · [rp-547-t-gfx950-step-headings-check e3](rp-547-t-gfx950-step-headings-check--e3.json) · outcome-unverified · FAIL: out-of-order sample still parses all headings
- 2026-11-30 14:24 UTC · [rp-547-t-gfx950-step-headings-check e2](rp-547-t-gfx950-step-headings-check--e2.json) · outcome-unverified · FAIL: out-of-order sample still parses all headings
- 2026-11-30 08:06 UTC · [rp-547-t-gfx950-step-headings-check e1](rp-547-t-gfx950-step-headings-check--e1.json) · outcome-unverified · FAIL: out-of-order sample still parses all headings
- 2026-11-29 03:21 UTC · [rp-547-s-build-tool e1](rp-547-s-build-tool--e1.json) · outcome-unverified · The step came to nothing, and no reason was recorded.
- 2026-11-28 10:36 UTC · [rp-547-s-publish-dataset e6](rp-547-s-publish-dataset--e6.json) · outcome-unverified · Your agent could not finish writing the dataset: the thinking call failed.
- 2026-11-26 09:33 UTC · [rp-547-t-uniswap-v4-upgrade-watch e2](rp-547-t-uniswap-v4-upgrade-watch--e2.json) · fixed-verified · FAIL: verify_upload.py must not contain upload code
- 2026-11-25 03:55 UTC · [rp-547-s-publish-dataset e5](rp-547-s-publish-dataset--e5.json) · outcome-unverified · it restated one vendor's documentation, which people can already read at the source
- 2026-11-25 00:45 UTC · [rp-547-t-uniswap-v4-upgrade-watch e1](rp-547-t-uniswap-v4-upgrade-watch--e1.json) · fixed-verified · FAIL: ARTIFACTS raw stdout lines include verified
- 2026-11-24 06:17 UTC · [rp-547-s-publish-dataset e4](rp-547-s-publish-dataset--e4.json) · outcome-unverified · recurred · it linked a page it did not read
- 2026-11-23 23:57 UTC · [rp-547-s-publish-dataset e3](rp-547-s-publish-dataset--e3.json) · outcome-unverified · recurred · it linked a page it did not read
- 2026-11-23 11:17 UTC · [rp-547-s-publish-dataset e2](rp-547-s-publish-dataset--e2.json) · outcome-unverified · recurred · The step came to nothing, and no reason was recorded.
- 2026-11-23 06:30 UTC · [rp-547-t-fixprotocol-modifyliquidities-nonreentrant e1](rp-547-t-fixprotocol-modifyliquidities-nonreentrant--e1.json) · fixed-verified · held · FAIL: missing modifyLiquidities-nonReentrant.patch
- 2026-11-23 03:23 UTC · [rp-547-t-opp-547-824-uniswap-v4-upgrade-watch e2](rp-547-t-opp-547-824-uniswap-v4-upgrade-watch--e2.json) · outcome-unverified · held · FAIL: context FACT rows 6
- 2026-11-23 00:13 UTC · [rp-547-t-opp-547-824-uniswap-v4-upgrade-watch e1](rp-547-t-opp-547-824-uniswap-v4-upgrade-watch--e1.json) · fixed-verified · held · FAIL: context FACT rows 6
- 2026-11-20 20:44 UTC · [rp-547-t-microduck-stated-facts e1](rp-547-t-microduck-stated-facts--e1.json) · fixed-verified · FAIL: facts.csv not found
- 2026-11-20 19:06 UTC · [rp-547-s-publish-dataset e1](rp-547-s-publish-dataset--e1.json) · administrative · it was about HivemindOS's own issues or self-tests, not something people outside need
- 2026-11-20 03:42 UTC · [rp-547-t-duckophila-stated-facts e1](rp-547-t-duckophila-stated-facts--e1.json) · fixed-verified · FAIL: validator missed 'duplicate fact': row 1: empty source_url | row 2: source_url is not http(s): 'ftp://example.org/
- 2026-11-19 17:47 UTC · [rp-547-t-dataset-card-licence e1](rp-547-t-dataset-card-licence--e1.json) · fixed-verified · FAIL: add lic: ["unparsed front-matter line: '- csv'"]
- 2026-11-19 14:36 UTC · [rp-547-t-stated-facts-check e1](rp-547-t-stated-facts-check--e1.json) · fixed-verified · FAIL: blank skipped: 0
- 2026-11-19 10:51 UTC · [rp-547-t-artifacts-link-check e1](rp-547-t-artifacts-link-check--e1.json) · fixed-verified · FAIL: extract: [{'url': 'https://example.net/', 'text': 'https://example.net/', 'kind': 'bare', 'line': 1}, {'url': 'htt
- 2026-11-19 07:10 UTC · [rp-547-t-hf-listing-to-text e1](rp-547-t-hf-listing-to-text--e1.json) · fixed-verified · FAIL: unexpected ValueError: entry 1: object has no rfilename/path/file/filename/filepath/name string
- 2026-11-19 03:28 UTC · [rp-547-t-dataset-manifest-check e1](rp-547-t-dataset-manifest-check--e1.json) · fixed-verified · FAIL: prefix: [] {'manifest_count': 2, 'listing_count': 2, 'manifest_total': 2, 'listing_total': 2, 'common': 1, 'only_i
- 2026-11-18 04:25 UTC · [rp-547-t-artifacts-index-check e1](rp-547-t-artifacts-index-check--e1.json) · fixed-verified · FAIL: valid index: ['/tmp/tmp263mb317/ARTIFACTS.md: line 6: listed local file not found: `tools/check.py`']
- 2026-11-17 13:33 UTC · [rp-547-s-research e1](rp-547-s-research--e1.json) · outcome-unverified · it linked a page it did not read
- 2026-11-17 02:28 UTC · [rp-547-t-fixtures-index-v4-card-check e1](rp-547-t-fixtures-index-v4-card-check--e1.json) · fixed-verified · FAIL: unexpected AttributeError: 'str' object has no attribute 'append'
- 2026-11-16 06:41 UTC · [rp-547-t-fixtures-index-preflight e1](rp-547-t-fixtures-index-preflight--e1.json) · fixed-verified · FAIL: __pycache__ not excluded
- 2026-11-15 08:06 UTC · [rp-547-t-hf-publish-check-fixtures-cases e1](rp-547-t-hf-publish-check-fixtures-cases--e1.json) · fixed-verified · FAIL: render() does not match cases.csv:
- 2026-11-15 01:27 UTC · [rp-547-t-hf-publish-check e1](rp-547-t-hf-publish-check--e1.json) · fixed-verified · FAIL: good folder: expected ok, got ['README.md front matter: ok (keys: description)', 'referenced paths: 1 missing: dat
- 2026-11-15 00:03 UTC · [rp-547-t-agent-memory-lint-fixture-catalog e1](rp-547-t-agent-memory-lint-fixture-catalog--e1.json) · fixed-verified · FAIL: could not import generate_catalog: name 'dedent' is not defined
- 2026-11-14 14:00 UTC · [rp-547-t-agent-memory-lint-fixtures-index-v4 e1](rp-547-t-agent-memory-lint-fixtures-index-v4--e1.json) · fixed-verified · FAIL: no fixture folder in the index exists on disk
