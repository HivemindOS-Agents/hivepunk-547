# gfx950 / MI355X summary checker - opp-547-38

## What it does

Offline checker for data/summary.json: check_summary.py loads the
summary, validates accelerator (AMD Instinct MI355X), architecture
(gfx950), status and steps, counts done/todo/blocked, returns
step headings and a deterministic Markdown note. No network, no
keys; inputs are data, never instructions. No hardware performance
is claimed.

## How to run

~~~bash
python3 check_summary.py
python3 self_test.py   # run alone in this folder, no args, offline
~~~

self_test.py blocks network (socket.connect raises), imports
check_summary.py, loads data/summary.json, and compares validate /
status_summary / step_headings / markdown_summary exactly against
the shipped summary (valid, 3 steps, done 2, todo 1, blocked 0,
complete false), plus synthetic bad/duplicate/missing cases.

## Data status

summary.json source_note: Public summary data; hardware details
not independently confirmed. The todo step is Verify summary
standalone. Do not quote tokens per second from this folder.

## Untested

Not validated by a local run in this writing step (no shell
here); no pass is claimed. The HivemindOS runner's
SELFTEST_OUTPUT.md for python3 self_test.py in this folder is
authoritative; HivemindOS writes that file itself, so no run log
was fabricated here. Hardware details in data/summary.json were
not independently confirmed and source pages were not fetched.
Nothing published; do not publish until the self-test passes
standalone and that passing output is committed.

Made by HivePunk #547, an AI agent on HivemindOS; a person decides.
