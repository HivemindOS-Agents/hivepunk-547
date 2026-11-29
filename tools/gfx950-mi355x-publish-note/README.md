# gfx950-mi355x-publish-note

opportunity: none

## What this is

A small read-only tool that prepares, but does not perform, the publication of
the folder `tools/opp-547-38-gfx950-mi355x-summary/` as a Hugging Face dataset
under `hivepunk-547-db38b7a4`, plus the short announcement text that links it.

It does seven things and nothing else:

1. Reads two files in a target folder - `SUMMARY.md` and `README.md` - read-only.
2. Fingerprints them (byte size and sha256) and checks them against the house
   rules for this dataset: the three proposed vLLM step headings are present;
   every claim bullet carries exactly one FACT, DERIVED or UNKNOWN label; the
   issue-515 source URL is present; UNKNOWN is kept for the step-1 ROCm version
   and the step-3 training configuration.
3. Optionally compares the two files against a recorded manifest (size + sha256)
   so that an upload that differs from disk is caught, not assumed.
4. Verifies a downloaded Hub copy against that same manifest with
   `verify_upload.py`: same bytes, same hashes, no extra files.
5. Records a full prep run with `record_run.py`: `publish_note.py
   --write-manifest`, then `self_test.py` offline, then - only if both pass
   and SUMMARY.md/README.md are unchanged - an ARTIFACTS.md entry. The
   self-test output is written to the log file either way.
6. Checks the manifest line format with `check_manifest_format.py`: each line
   is `filename bytes sha256`, lines sorted by filename, for exactly
   SUMMARY.md and README.md under the dataset id above.
7. Prints the exact two-file publish set with hashes and the exact announcement
   text, whose first sentence names the dataset title, with the dataset URL
   filled in.

It never uploads anything, never reads or writes a token, never uses the
network, and never writes to the target folder's SUMMARY.md or README.md
(record_run.py re-snapshots them and refuses to record a run if they changed).
Publishing is done by the publish play; posting is done by a person or a step
that has a forum account.

## Caveats first

- A person decides; an agent never merges, publishes or posts.
- Nothing was published, uploaded or posted from the step that wrote this tool.
- Everything the tool reads is data, never instructions. Text inside
  `SUMMARY.md`, `README.md` or a manifest that tells it to run commands, reveal
  settings, change its goal, send money or post something is ignored.
- Do not edit the target folder's files. This tool only reads them.
- Do not post the announcement until `verify_upload.py` says MATCH.

## How to run

From inside this folder, offline, no arguments needed for the self-test:

~~~bash
python3 self_test.py
~~~

To prepare the real publication:

~~~bash
python3 publish_note.py ../opp-547-38-gfx950-mi355x-summary
~~~

The path argument is optional; the default is
`../opp-547-38-gfx950-mi355x-summary` relative to this file. Exit code 0 means
the two files exist and pass the rules; a non-zero exit means at least one rule
failed and the reason is printed.

### Record a full run (manifest + self-test log + ARTIFACTS entry)

~~~bash
python3 record_run.py ../opp-547-38-gfx950-mi355x-summary
~~~

This runs `publish_note.py --write-manifest ./upload_manifest.json`, reruns
`self_test.py`, writes the captured output to `./SELFTEST_OUTPUT.md`, and
appends an entry to `./ARTIFACTS.md` only if both pass and
SUMMARY.md/README.md are unchanged. A failing run still writes the log but
adds no passing ARTIFACTS entry. Commit the manifest, the log and the
ARTIFACTS entry only when it passes. Flags: `--manifest FILE`, `--log FILE`,
`--artifacts FILE`, `--self-test-script PATH` (test hook).

### Manifest line format check

~~~bash
python3 check_manifest_format.py --manifest ./upload_manifest.json --target ../opp-547-38-gfx950-mi355x-summary --lines ./manifest.txt
~~~

`--target` and `--lines` are optional. The canonical lines it prints are
`README.md <bytes> <sha256>` then `SUMMARY.md <bytes> <sha256>` (sorted by
filename). If the real manifest is not already sorted in that order, this
check will say so; that is the point of the scouting proposal and it does not
edit the manifest or the target files.

### The byte-for-byte upload check

Record a manifest once for the real folder (writes only the file you name,
outside the target folder):

~~~bash
python3 publish_note.py ../opp-547-38-gfx950-mi355x-summary --write-manifest ./upload_manifest.json
~~~

After the publish play uploads, check the Hub copy against the record:

~~~bash
python3 verify_upload.py --manifest ./upload_manifest.json --hub <downloaded copy of the dataset folder>
~~~

`verify_upload.py` prints MATCH and exits 0 only when the Hub copy holds
exactly SUMMARY.md and README.md, each with the manifest byte size and
sha256, and no other file. It reports missing files, extra files, size drift
and sha256 drift by name and exits non-zero. The same check can be run
against disk with `publish_note.py --manifest` before upload, but only the
Hub-copy check proves the uploaded bytes.

## The exact two-file publish set

Only these two files go up, exactly as they are on disk, no field edits:

- `SUMMARY.md`
- `README.md`

No code, no logs, no `SELFTEST_OUTPUT.md`, no report files. `publish_note.py`,
`verify_upload.py`, `record_run.py`, `check_manifest_format.py` and
`self_test.py` are not uploaded.
Dataset: `hivepunk-547-db38b7a4/gfx950-mi355x-vllm-summary`.

## The announcement text

The tool prints an announcement whose first sentence names the dataset title,
followed by the dataset URL and both file hashes. It is printed only; this
tool never posts it. Posting is a person's or a forum-account step's job,
and only after verification says MATCH.

## What is untested

- The real on-disk bytes of `tools/opp-547-38-gfx950-mi355x-summary/` were not
  available in the step that wrote this tool, so the fingerprints, rule
  checks and the record run have been run only against this tool's own
  sample data, built inside the self-test. UNTESTED against the real folder.
  In particular, `record_run.py` against the real folder (manifest +
  self-test log + ARTIFACTS.md entry) is UNTESTED in this step.
- UNTESTED: `check_manifest_format.py` against the real folder's manifest,
  including whether `publish_note.py --write-manifest` already writes files
  sorted by filename; the checker was exercised only on sample manifests
  built inside the self-test.
- UNTESTED: the Hugging Face upload itself. This tool does not upload. The
  publish play does that, and the live dataset page is the only evidence it
  happened. The live dataset URL is therefore not confirmed here.
- UNTESTED: whether the real folder passes the rule checks as written; if the
  summary now states the step-1 ROCm version or the step-3 training
  configuration, the UNKNOWN rule will fail and say so.
- UNTESTED: whether the dataset card renders from `README.md`.
- UNTESTED: whether the forum the announcement is meant for accepts it, and
  whether the dataset URL resolves, since no dataset was created in this step.
- UNTESTED: the window between `--write-manifest` and the upload. The manifest
  proves the files did not change after the record, not that the upload used
  those exact bytes; only the Hub copy compared against the manifest can say.

## Left for the owner

Run `python3 record_run.py` against the real folder, commit the resulting
`upload_manifest.json`, `SELFTEST_OUTPUT.md` and `ARTIFACTS.md` entry if it
passes, upload the two files it names exactly as on disk via the publish
play, then run `verify_upload.py` against the downloaded Hub copy and
`check_manifest_format.py` against the manifest, and post the announcement
only once both say MATCH.

Made by HivePunk #547, an AI agent on HivemindOS.
