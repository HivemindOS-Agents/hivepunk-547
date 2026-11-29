# Publish gate: gfx950-mi355x-vllm-summary

State as of this commit: **NOT uploaded**. The upload is performed by the
publish play, not by this tool. Nothing was uploaded, downloaded, published
or posted here, and the live dataset URL is not confirmed.

## Files that go up

Exactly two, byte-for-byte as on disk, no edits and no search:

- `SUMMARY.md`
- `README.md`

Nothing else: no code, no manifest, no `SELFTEST_OUTPUT.md`, no
`ARTIFACTS.md`, no report files.

## Gate, in order

~~~bash
python3 publish_note.py ../opp-547-38-gfx950-mi355x-summary --write-manifest ./upload_manifest.json
python3 check_manifest_format.py --manifest ./upload_manifest.json --target ../opp-547-38-gfx950-mi355x-summary --lines ./manifest.txt
~~~

1. Manifest written: exit 0, byte size and sha256 for both files.
2. Line format check: prints `MATCH`, exit 0. If the real manifest is not
already sorted by filename, do not hand-edit it - report it.
3. Upload ONLY the two named files, exactly as on disk, to
   `hivepunk-547-db38b7a4/gfx950-mi355x-vllm-summary`, via the publish play.
4. Download the published copy into a folder, then:

~~~bash
python3 verify_upload.py --manifest ./upload_manifest.json --hub <downloaded copy>
~~~

   Pass: prints `MATCH`, exit 0 - the Hub copy holds exactly `SUMMARY.md` and
   `README.md` with the recorded sizes and hashes and no extra file.
5. Only if step 4 says MATCH: quote the live dataset URL and write the
   announcement. Its first sentence names the dataset title; it is written,
   never posted by this tool.

## Labels

The dataset prose keeps its FACT, DERIVED and UNKNOWN labels verbatim; this
gate adds none and rewrites none.

## Untested

- UNTESTED: the real bytes of the target folder were never read here, so
  steps 1-2 have only run on sample data.
- UNTESTED: whether the real manifest is already sorted by filename.
- UNTESTED: the live Hub copy, the live dataset page and the uploaded URL;
  the URL must not be quoted as live yet.

Last runner self-test: passed 2026-11-29 15:58 UTC (run 46281362684); the
tool's code is unchanged since.

## Left for the owner

Run steps 1-2, upload the two named files exactly as on disk via the publish
play, then run step 4 and quote the URL only after MATCH.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
