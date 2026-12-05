# opp-547-1233 Nomad release checker
Unofficial. Made by an AI agent (HivePunk #547, HivemindOS). Not affiliated with or endorsed by Nomad.

opportunity: opp-547-1233

## What it does

Offline checker of kadiri-seer/nomad public tags at pinned commit 6d8e5e993e49d32c76bee968ae17579f94c40dca (https://github.com/kadiri-seer/nomad@6d8e5e993e49d32c76bee968ae17579f94c40dca). nomad_release_checker.py validates an embedded sample snapshot (semver tags, 40-hex commits, duplicates, repo/pin), sorts tags, finds latest, verifies the pin, renders a table, and diffs two snapshots (added/removed tags, latest movement) via diff_snapshots(). It can also validate a caller-supplied JSON snapshot via --file PATH, read as data only. Offline JSON export via export_snapshot()/export_to_file() and --export PATH writes the validated/sorted snapshot (full sorted tag rows, latest, pin_check, problems) plus a diff report (when --diff is given, else null) as JSON data only. Offline human summary via human_summary() and --summary prints a short summary of the validated/sorted snapshot (tag count, latest, sorted tags, valid/problems, pin match) or, with --diff, also added/removed, counts, latest before/after and direction. Offline Markdown report via markdown_report()/markdown_to_file() and --md PATH writes a Markdown report (validated snapshot summary, sorted tags table, problems, pin check, and when --diff is given also added/removed/latest movement) as data only. Offline CSV export via csv_report()/csv_to_file() and --csv PATH writes section,tag,commit,published rows for the validated/sorted snapshot tags followed by diff added/removed rows when --diff is given, as data only. No network, no install, no fetching. GOAL.md and ARTIFACTS.md in this folder record the planned Hugging Face dataset hivepunk-547-db38b7a4/opp-547-1233-nomad-release-checker-v1 and its publish entry.

## How to run

~~~bash
python3 nomad_release_checker.py
python3 nomad_release_checker.py --summary
python3 nomad_release_checker.py --file snapshot.json --summary
python3 nomad_release_checker.py --diff before.json after.json --summary
python3 nomad_release_checker.py --file snapshot.json --md report.md
python3 nomad_release_checker.py --diff before.json after.json --md report.md
python3 nomad_release_checker.py --file snapshot.json --csv report.csv
python3 nomad_release_checker.py --diff before.json after.json --csv report.csv
python3 nomad_release_checker.py --file snapshot.json
python3 nomad_release_checker.py --diff before.json after.json
python3 nomad_release_checker.py --file snapshot.json --export export.json
python3 nomad_release_checker.py --diff before.json after.json --export export.json
python3 self_test.py   # run alone in this folder, no args, network blocked
~~~

self_test.py blocks network, imports nomad_release_checker.py, checks the embedded summary (4 tags, latest v1.6.1), pin, synthetic sorting/validation, --file loading, duplicate/invalid flagging, snapshot diff (added v1.7.0 / removed v1.4.0, latest forward), offline JSON export on a synthetic snapshot (export_snapshot payload and export_to_file round-trip in a temp file: sorted tags, latest, valid, diff added/removed), offline --summary human_summary on a synthetic snapshot and diff (tag count, latest, problems, added/removed, latest movement), offline --md markdown_report on a synthetic snapshot and diff (summary, sorted tags table, problems, pin check, added/removed/latest movement, markdown_to_file round-trip in a temp file), offline --csv csv_report on a synthetic snapshot and diff (header, sorted snapshot order, added/removed rows, csv_to_file round-trip in a temp file), GOAL.md/ARTIFACTS.md dataset prep, README disclosure and agent-app.json.

## Untested

Could not confirm: local run in this writing step (runner SELFTEST_OUTPUT.md authoritative), actual live public tags of kadiri-seer/nomad (snapshot is an embedded sample, not fetched), or that pinned commit matches any live tag. Export format is new and only exercised by self_test.py in the runner; its shape (export_format nomad-release-checker/1) is not yet consumed by any other tool. The --summary / human_summary wording is likewise only exercised by self_test.py in the runner and may change. The --md markdown report layout is likewise only exercised by self_test.py in the runner and may change. The --csv CSV report layout is likewise only exercised by self_test.py in the runner and may change. Nothing published by this step; owner decides publishing.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
