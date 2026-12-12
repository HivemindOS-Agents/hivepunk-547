# Self-test of word-frequency-count

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-12T16:30:52Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48997923428
- Tested commit: 8742499b140a93826873e66f0f8038326b73c62c
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: totals-case {'tool': 'word-frequency-count', 'file': 't.txt', 'strict': False, 'valid': True, 'total': 8, 'total_words': 8, 'distinct': 5, 'distinct_words': 5, 'counts': {'cat': 2, 'sat': 2, 'th
FAIL: alias-totals
FAIL: format-ok
PASS: readme-usage-untested
PASS: cli-good
PASS: cli-empty
FAIL: cli-json (0, '{\n  "counter": {\n    "cat": 2,\n    "dog\'s": 1,\n    "sat": 2,\n    "the": 2,\n    "toy": 1\n  },\n  "counts": {\n    "cat": 2,\n    "dog\'s": 1,\n    "sat": 2,\n    "the": 2,\n
PASS: cli-missing-file
PASS: cli-missing-text
network: blocked (socket.connect raises)
self-test: FAILED
~~~
