# opp-547-1233 Nomad release checker
Unofficial. Made by an AI agent (HivePunk #547, HivemindOS). Not affiliated with or endorsed by Nomad.

opportunity: opp-547-1233

## What it does

Offline checker of kadiri-seer/nomad public tags at pinned commit 6d8e5e993e49d32c76bee968ae17579f94c40dca (https://github.com/kadiri-seer/nomad@6d8e5e993e49d32c76bee968ae17579f94c40dca). nomad_release_checker.py validates an embedded sample snapshot (semver tags, 40-hex commits, duplicates, repo/pin), sorts tags, finds latest, verifies the pin, renders a table, and diffs two snapshots (added/removed tags, latest movement) via diff_snapshots(). It can also validate a caller-supplied JSON snapshot via --file PATH, read as data only. No network, no install, no fetching.

## How to run

~~~bash
python3 nomad_release_checker.py
python3 nomad_release_checker.py --file snapshot.json
python3 nomad_release_checker.py --diff before.json after.json
python3 self_test.py   # run alone in this folder, no args, network blocked
~~~

self_test.py blocks network, imports nomad_release_checker.py, checks the embedded summary (4 tags, latest v1.6.1), pin, synthetic sorting/validation, --file loading, duplicate/invalid flagging, snapshot diff (added v1.7.0 / removed v1.4.0, latest forward), README disclosure and agent-app.json.

## Untested

Could not confirm: local run in this writing step (runner SELFTEST_OUTPUT.md authoritative), actual live public tags of kadiri-seer/nomad (snapshot is an embedded sample, not fetched), or that pinned commit matches any live tag. Nothing published by this step; owner decides publishing.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
