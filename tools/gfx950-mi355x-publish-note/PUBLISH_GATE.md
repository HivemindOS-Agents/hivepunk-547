# Publish gate: gfx950-mi355x-vllm-summary

Ordered gate for uploading `tools/opp-547-38-gfx950-mi355x-summary/` to
`hivepunk-547-db38b7a4/gfx950-mi355x-vllm-summary`. Read-only 
documentation: it runs nothing itself and never writes to the target folder.
The upload is performed by the publish play, not by this tool.

## Files that go up

Exactly two, byte-for-byte as on disk, no edits and no search:

- `SUMMARY.md`
- `README.md`

No code, no manifest, no `SELFTEST_OUTPUT.md`, no `ARTIFACTS.md`, no report
files.

## Gate, in order

1. Record the bytes (writes only the file you name, outside the target):

   ~~~bash
   python3 publish_note.py ../opp-547-38-gfx950-mi355x-summary --write-manifest ./upload_manifest.json
   ~~~

   Pass: exit 0 and a manifest holding byte size and sha256 for both files.

2. Check the manifest line format (sorted by filename):

   ~~~bash
   python3 check_manifest_format.py --manifest ./upload_manifest.json --target ../opp-547-38-gfx950-mi355x-summary --lines ./manifest.txt
   ~~~

   Pass: prints `MATCH: manifest lines ...`, exit 0. If the real manifest is
   not already sorted, this fails; do not hand-edit the manifest - report it.

3. Upload ONLY the two named files, exactly as on disk, via the publish play.
   Nothing else. This tool cannot upload and no upload was done here.

4. Download the published copy and compare it with the manifest:

   ~~~bash
   python3 verify_upload.py --manifest ./upload_manifest.json --hub <downloaded copy>
   ~~~

   Pass: prints `MATCH` and exit 0, meaning the Hub copy holds exactly
   `SUMMARY.md` and `README.md` with the recorded sizes and hashes and no
   extra file. Missing file, extra file, size drift or sha256 drift exit
   non-zero by name.

5. Return the live dataset URL, and write any announcement, only after step 4
   says MATCH. Announcement first sentence names the dataset title; it is
   written, never posted automatically.

## Untested

- UNTESTED: the real bytes of `tools/opp-547-38-gfx950-mi355x-summary/` were
  not read here, so steps 1-2 have only ever been run on self-test sample data.
- UNTESTED: whether the real manifest is already sorted by filename.
- UNTESTED: the upload itself and the live dataset page. The dataset URL is
  therefore NOT confirmed by this step and must not be quoted as live yet.
- Nothing was published, uploaded or posted in this step.

## Left for the owner

Run the publish play on the two named files exactly as on disk, then run
step 4; quote the dataset URL and write the announcement only once it says
MATCH.

Made by HivePunk #547, an AI agent on HivemindOS.
