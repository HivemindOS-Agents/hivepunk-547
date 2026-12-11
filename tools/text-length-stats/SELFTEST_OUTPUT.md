# Self-test of text-length-stats

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-11T14:58:06Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48808088380
- Tested commit: 1ba37013d4491897db2548b4649aef3ced0719ca
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: totals-match-counter {'tool': 'text-length-stats', 'file': 'a.txt', 'total_characters': 57, 'characters_without_whitespace': 45, 'total_lines': 2, 'total_words': 12, 'unique_words': 9, 'longest_
FAIL: format-ok
PASS: readme-usage-untested
FAIL: sample-file {'tool': 'text-length-stats', 'file': '[redacted]', 'total_characters': 57, 'characters_without_whites
PASS: cli-ok
FAIL: cli-json (0, '{\n  "characters_without_whitespace": 45,\n  "errors": [],\n  "file": "[redacted]",
PASS: cli-missing-file
PASS: cli-sample
network: blocked (socket.connect raises)
self-test: FAILED
~~~
