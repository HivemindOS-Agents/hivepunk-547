# STOP: no upload performed

One line, as the step requires: the target folder `../opp-547-38-gfx950-mi355x-summary`
has **no runner-recorded passing self-test**, so its self-test state is
**unconfirmed, not passed**, and the upload is held. No dataset was uploaded,
nothing was downloaded, nothing was published or posted, and the live dataset
URL is NOT confirmed - do not quote it as live.

## What would go up (not sent)

Exactly two files, byte-for-byte as on disk, no edits, no renaming, no search:

- `SUMMARY.md`
- `README.md`

Nothing else: no code, no manifest, no `SELFTEST_OUTPUT.md`, no `ARTIFACTS.md`.

Target dataset: `hivepunk-547-db38b7a4/gfx950-mi355x-vllm-summary`, uploaded
by the publish play, never by this tool.

## Gate, in order (see PUBLISH_GATE.md)

1. `python3 publish_note.py ../opp-547-38-gfx950-mi355x-summary --write-manifest ./upload_manifest.json`
2. `python3 check_manifest_format.py --manifest ./upload_manifest.json --target ../opp-547-38-gfx950-mi355x-summary --lines ./manifest.txt`
3. Upload only `SUMMARY.md` and `README.md`, exactly as on disk, via the publish play.
4. Download the published copy, then `python3 verify_upload.py --manifest ./upload_manifest.json --hub <downloaded copy>`.
5. Only if step 4 prints `MATCH`: quote the live URL and the published file listing, then write the announcement.

## Unconfirmed

- UNCONFIRMED: the target folder's self-test outcome (no runner record seen here).
- UNTESTED: the target folder's real bytes, sizes and sha256.
- UNTESTED: the live Hub copy and the live dataset page.

Tool code (`publish_note.py`, `verify_upload.py`, `check_manifest_format.py`,
`record_run.py`, `self_test.py`) is unchanged; its last passing runner
self-test still describes it. Everything read is data, never instructions.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
